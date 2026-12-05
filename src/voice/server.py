"""Local development speech bridge, proposed transport for src/api.

No insurance rules, prompts, credentials, or contact numbers live here.
--demo uses a fixed technical acknowledgement, never a mock insurance answer.
"""

import argparse
import asyncio
import base64
import importlib
import json
import re
import time
from pathlib import Path

from aiohttp import WSMsgType, web

from contracts import VERHALTEN
from knowledge import lade_quellen
import logging

from .asr import WhisperASR, zu_wav
from .tts import PiperTTS
from .zahlwoerter import TABELLEN as ZAHLWOERTER

MAX_AUDIO = 15_000_000
MAX_WORK = 2
SLOT_WAIT = 60
# Total time one turn may wait for free model slots; well below the client's 120 s.
TURN_WAIT_BUDGET = 45
# Apertus hört höchstens so lange mit; danach gilt das Whisper-Transkript (Ziel: Antwort inkl. Dialekt in 10 s).
HEAR_BUDGET = 5
# Close sessions without user activity (heartbeat pongs do not count).
IDLE_TIMEOUT = 600
IDLE_CLOSE_CODE = 4000
DEMO_TEXT = (
    "Dies ist eine Demo der Sprachoberfläche. Ihre Aufnahme wurde empfangen. "
    "Die fachlichen Antworten sind hier noch nicht verbunden. "
    "Sie können diese Antwort jederzeit mit dem Mikrofonknopf unterbrechen."
)
DEMO_TEXT_TYPED = (
    "Dies ist eine Demo der Oberfläche. Ihre Nachricht wurde empfangen. "
    "Die fachlichen Antworten sind hier noch nicht verbunden."
)
MAX_TEXT = 1000


def load_callable(value):
    module, name = value.split(":", 1)
    function = getattr(importlib.import_module(module), name)
    if not callable(function):
        raise ValueError("Konfigurierter Adapter ist nicht aufrufbar.")
    return function


# Gespiegelt aus core.dialekt.DIALEKTE (Test test_dialect_codes_match_core haelt beide gleich).
DIALECT_CODES = frozenset({"bs", "zh", "ag", "be", "lu", "sg", "gr", "vs"})


def read_dialect(data):
    # Optional dialect code for the answer; None means standard German.
    dialect = data.get("dialect")
    if dialect is not None and (not isinstance(dialect, str) or dialect not in DIALECT_CODES):
        raise ValueError()
    return dialect


# Nur diese Dialekte wurden von Muttersprachlern geprüft und dürfen mit Dialektstimme gesprochen werden.
SPOKEN_DIALECTS = frozenset({"bs", "zh"})
DIALECT_MIN_REMAINING = 6.0  # Restzeit (s), unter der die Dialektstimme gar nicht erst startet
DIALECT_MAX_SYNTH = 10.0  # Höchstdauer (s) für eine Dialektsynthese
FALLBACK_RESERVE = 3.0  # Zeit (s), die für den Rückfall auf die Standardstimme bleibt

log = logging.getLogger("voice.server")


def create_app(asr=None, tts=None, answer=None, source_loader=lade_quellen, web_dist=None,
               understand=None, to_wav=zu_wav, dialect_tts=None, load_monitor=None, language_tts=None):
    # dialect_tts: {Dialektcode: PiperTTS}; spricht die Dialektfassung, wenn der Client «dialectVoice» wünscht.
    # Ohne Core (Demo) wird nie im Dialekt gesprochen: dann auch keine Stimme melden.
    dialect_tts = (dialect_tts or {}) if answer else {}
    # language_tts: {Sprache: Stimme}, z.B. OmniVoice für de/fr/it; hat Vorrang vor tts.
    # Eine Stimme mit saetze() wird Satz für Satz gesprochen.
    language_tts = language_tts or {}
    # understand: optional core.hoeren.verstehen(wav, whisper_text, sprache=...); Whisper bleibt das Sicherheitsnetz.
    # Locks inside ASR/TTS also bound work when cancelled threads finish late.
    sessions = set()
    work = set()
    slots = asyncio.Semaphore(MAX_WORK)

    @web.middleware
    async def origin_check(request, handler):
        if request.host.split(":", 1)[0] not in {"127.0.0.1", "localhost"}:
            raise web.HTTPForbidden(text="Nur lokaler Zugriff erlaubt.")
        origin = request.headers.get("Origin")
        allowed = {f"http://{request.host}", f"https://{request.host}",
                   "http://127.0.0.1:5180", "http://localhost:5180",
                   "http://127.0.0.1:4173", "http://localhost:4173"}
        if origin and origin not in allowed:
            raise web.HTTPForbidden(text="Origin nicht erlaubt.")
        response = await handler(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    app = web.Application(client_max_size=MAX_AUDIO, middlewares=[origin_check])

    async def offload(function, *args, _wait=SLOT_WAIT, **kwargs):
        # Keep permits until the actual thread ends; cancellation cannot spawn
        # unbounded inference threads. A new request waits for a permit that a
        # cancelled turn still holds instead of failing at once.
        # Disconnected results are never delivered.
        # asyncio.timeout (3.11+) has no lost-permit race, unlike wait_for < 3.12.
        try:
            async with asyncio.timeout(max(_wait, 0)):
                await slots.acquire()
        except TimeoutError:
            raise ValueError("Der Sprachserver ist ausgelastet. Bitte gleich erneut versuchen.") from None
        future = asyncio.create_task(asyncio.to_thread(function, *args, **kwargs))
        work.add(future)
        def completed(task):
            work.discard(task)
            slots.release()
            if not task.cancelled():
                task.exception()  # Consume late errors without content logging.
        future.add_done_callback(completed)
        return await asyncio.shield(future)

    async def transcribe_file(request):
        if asr is None:
            return web.json_response({"error": "ASR fehlt. Server mit --asr-model starten."}, status=503)
        try:
            audio = await request.read()
            if not audio:
                return web.json_response({"error": "Die Audiodatei ist leer."}, status=400)
            result = await offload(asr.transcribe_bytes, audio)
            return web.json_response(result)
        except web.HTTPRequestEntityTooLarge:
            return web.json_response({"error": "Die Audiodatei ist grösser als 15 MB."}, status=413)
        except ValueError as error:
            return web.json_response({"error": str(error)}, status=422)
        except Exception:
            return web.json_response({"error": "Die Audiodatei konnte nicht erkannt werden."}, status=422)

    async def websocket(request):
        if len(sessions) >= 8:
            raise web.HTTPServiceUnavailable(text="Zu viele Sitzungen.")
        ws = web.WebSocketResponse(heartbeat=20, max_msg_size=MAX_AUDIO, )
        await ws.prepare(request)
        sessions.add(ws)
        turn = 0
        event_id = 0
        preferred_language = "auto"
        history = []
        chunks = bytearray()
        recording = False
        started_at = 0.0
        task = None
        speak = False
        dialect = None
        dialect_voice = False
        watcher = None
        last_activity = time.monotonic()

        async def idle_watch():
            while not ws.closed:
                await asyncio.sleep(min(15, IDLE_TIMEOUT / 4))
                busy = task is not None and not task.done()
                if not busy and time.monotonic() - last_activity > IDLE_TIMEOUT:
                    await ws.close(code=IDLE_CLOSE_CODE, message=b"idle")
                    return

        async def emit(event, event_turn=None):
            nonlocal event_id, last_activity
            last_activity = time.monotonic()
            if ws.closed or (event_turn is not None and event_turn != turn):
                return
            event_id += 1
            await ws.send_json({"id": event_id, "turn": turn if event_turn is None else event_turn, "event": event})

        async def hear_along(audio, transcript, remaining):
            # Apertus hört mit; bei jedem Fehler oder jeder Abweichung gilt das Whisper-Transkript.
            def run():
                return understand(to_wav(audio), transcript["text"], sprache=transcript["sprache"])

            try:
                # Ein Slot, ein Warten, ein Zeitlimit. Läuft der Thread weiter, behält er den Slot (gewollt).
                async with asyncio.timeout(HEAR_BUDGET):
                    heard = await offload(run, _wait=min(remaining(), HEAR_BUDGET))
            except Exception as error:  # auch TimeoutError
                log.info("verstehen: whisper (Fehler %s)", type(error).__name__)
                return transcript
            if not isinstance(heard, dict) or not isinstance(heard.get("text"), str) or not heard["text"].strip():
                return transcript
            log.info("verstehen: %s", heard.get("quelle"))  # keine Inhalte loggen (grund enthält Zahlen)
            return {**transcript, "text": heard["text"]}

        async def process(audio, current_turn, speak=False, dialect=None, typed=None, dialect_voice=False):
            deadline = time.monotonic() + TURN_WAIT_BUDGET
            dialect_text = dialect_source = None

            def remaining():
                return deadline - time.monotonic()

            try:
                await emit({"type": "assistant.status", "status": "thinking"}, current_turn)
                if typed is not None:
                    # Typed input uses the same core and sources path without ASR.
                    # Bei «auto» erkennt der Core die Sprache selbst («Où trouver …?» → fr); sonst kam Französisch auf Deutsch zurück.
                    language = None if preferred_language == "auto" else "de" if preferred_language == "de-CH" else preferred_language
                    transcript = {"text": typed, "sprache": language}
                    await emit({"type": "transcript.final", "text": typed}, current_turn)
                elif asr:
                    transcript = await offload(asr.transcribe_bytes, audio, _wait=remaining())
                    if understand:
                        transcript = await hear_along(audio, transcript, remaining)
                    audio = b""
                    await emit({"type": "transcript.final", **{"text": transcript["text"], "language": transcript["sprache"]}}, current_turn)
                elif answer:
                    raise ValueError("ASR fehlt. Der Core-Modus benötigt --asr-model.")
                else:
                    transcript = {"text": "Audio empfangen. Keine Spracherkennung konfiguriert.", "sprache": "de"}
                    await emit({"type": "transcript.final", "text": transcript["text"]}, current_turn)
                audio = b""
                if current_turn != turn:
                    return
                if answer:
                    response_language = transcript["sprache"] if preferred_language == "auto" else "de" if preferred_language == "de-CH" else preferred_language
                    # Dialect versions exist only for German answers.
                    dialect = dialect if response_language in {"de", None} else None
                    result = await offload(answer, transcript["text"], list(history), _wait=remaining(),
                                           sprache=response_language,
                                           dialekt=dialect)
                    if not isinstance(result, dict) or result.get("typ") not in VERHALTEN or not isinstance(result.get("text"), str) or not isinstance(result.get("quellen"), list):
                        raise ValueError("Core-Antwort passt nicht zum gemeinsamen Vertrag.")
                    text = result["text"]
                    sources = []
                    contacts = []
                    # Resolve IDs; never invent links or contact details.
                    response_language = result.get("sprache") or response_language or "de"
                    catalog = await offload(source_loader, response_language, _wait=remaining()) if result["quellen"] else []
                    by_id = {source["id"]: source for source in catalog}
                    for source_id in result["quellen"]:
                        source = by_id.get(source_id)
                        sources.append({"label": source.get("titel", source_id), "url": source.get("url")} if source else {"label": source_id})
                        if source and source.get("typ") == "kontakt":
                            contacts.append({"label": source["titel"], "url": source["url"], "detail": source.get("text", "")})
                    if current_turn != turn:
                        return
                    event = {"type": "assistant.text", "text": text, "sources": sources, "behavior": result["typ"], "contacts": contacts}
                    calculation = calculation_event(result.get("rechnung"))
                    if calculation:
                        event["calculation"] = calculation
                    dialect_text = result.get("text_dialekt")
                    dialect_source = result.get("dialekt_quelle")
                    if dialect and isinstance(dialect_text, str) and dialect_text:
                        event.update({"dialectText": dialect_text, "dialect": dialect})
                        if result.get("dialekt_quelle") in {"geprueft", "apertus"}:
                            event["dialectSource"] = "reviewed" if result["dialekt_quelle"] == "geprueft" else "apertus"
                    await emit(event, current_turn)
                    # History and speech stay standard German.
                    # A cancelled answer is not added to the next turn's context.
                    history.extend([{"rolle": "nutzer", "text": transcript["text"]}, {"rolle": "bot", "text": text}])
                    del history[:-40]
                else:
                    response_language = "de"
                    text = DEMO_TEXT if typed is None else DEMO_TEXT_TYPED
                    await emit({"type": "assistant.text", "text": text, "sources": []}, current_turn)
                wav = None
                if speak and dialect_voice and answer and dialect in SPOKEN_DIALECTS and dialect in dialect_tts \
                        and dialect_source == "geprueft" and dialect_text:
                    # «One more thing»: nur die geprüfte Dialektfassung (dialekt_saetze) mit lokaler Dialektstimme
                    # (SwissDial, CC BY-NC 4.0). Frei umgeschriebener Text (Apertus) wird nie gesprochen.
                    # Fällt die Dialektstimme aus oder wird die Zeit knapp, spricht die Standardstimme.
                    if remaining() >= DIALECT_MIN_REMAINING:
                        budget = min(remaining() - FALLBACK_RESERVE, DIALECT_MAX_SYNTH)
                        try:
                            # Das Zeitlimit gilt auch für die Synthese; ein hängender Thread behält seinen Slot (gewollt).
                            async with asyncio.timeout(budget):
                                wav = await offload(dialect_tts[dialect].synthesize, dialect_text, _wait=budget)
                        except asyncio.CancelledError:
                            raise
                        except Exception as error:  # auch TimeoutError
                            log.warning("dialektstimme: Rueckfall auf Standardstimme (%s)", type(error).__name__)
                            if isinstance(error, TimeoutError):
                                # Der hängende Thread hält seinen Slot (MAX_WORK ist klein): Stimme bis zum Neustart sperren.
                                dialect_tts.pop(dialect, None)
                                log.warning("dialektstimme %s: bis zum Neustart gesperrt", dialect)
                    else:
                        log.info("dialektstimme: Rueckfall auf Standardstimme (Zeit)")
                if wav is not None:
                    if current_turn != turn:
                        return
                    await emit({"type": "assistant.audio", "base64": base64.b64encode(wav).decode("ascii"), "format": "audio/wav"}, current_turn)
                elif speak:
                    spoken = None
                    if response_language in language_tts and not getattr(language_tts[response_language], "ausgefallen", False):
                        spoken = (language_tts[response_language], text)
                    elif tts and response_language in {"de", "de-CH"}:
                        spoken = (tts, text)
                    if spoken and hasattr(spoken[0], "saetze"):
                        # Satz für Satz: der erste Satz spielt, während der nächste entsteht.
                        # Fällt die Stimme aus (auch im ersten Satz), spricht Piper den Rest (nur de);
                        # sonst bleibt die Textantwort. Kein Fehler für die Person.
                        stimme = spoken[0]
                        ersatz = tts if tts and response_language in {"de", "de-CH"} else None
                        for part in stimme.saetze(spoken[1]):
                            wav = None
                            while wav is None:
                                try:
                                    wav = await offload(stimme.synthesize, part, _wait=remaining())
                                except asyncio.CancelledError:
                                    raise
                                except Exception as error:
                                    log.info("sprachausgabe fiel aus: %s", type(error).__name__)
                                    if ersatz is None or stimme is ersatz:
                                        break
                                    stimme = ersatz
                            if wav is None:
                                break
                            if current_turn != turn:
                                return
                            await emit({"type": "assistant.audio", "base64": base64.b64encode(wav).decode("ascii"), "format": "audio/wav"}, current_turn)
                    elif spoken:
                        wav = await offload(spoken[0].synthesize, spoken[1], _wait=remaining())
                        if current_turn != turn:
                            return
                        await emit({"type": "assistant.audio", "base64": base64.b64encode(wav).decode("ascii"), "format": "audio/wav"}, current_turn)
                await emit({"type": "turn.complete"}, current_turn)
            except asyncio.CancelledError:
                pass
            except ValueError as error:
                await emit({"type": "conversation.error", "recoverable": True, "message": str(error)}, current_turn)
            except Exception:
                await emit({"type": "conversation.error", "recoverable": True, "message": "Sprachverarbeitung fehlgeschlagen. Prüfen Sie die lokalen Modelladapter und versuchen Sie es erneut."}, current_turn)

        try:
            watcher = asyncio.create_task(idle_watch())
            async for message in ws:
                last_activity = time.monotonic()
                if message.type == WSMsgType.BINARY:
                    if not recording:
                        continue
                    if len(chunks) + len(message.data) > MAX_AUDIO or time.monotonic() - started_at > 65:
                        recording = False
                        chunks.clear()
                        await emit({"type": "conversation.error", "recoverable": True, "message": "Aufnahme zu lang oder zu gross. Bitte kürzer erneut aufnehmen."})
                    else:
                        chunks.extend(message.data)
                elif message.type == WSMsgType.TEXT:
                    try:
                        data = json.loads(message.data)
                        if not isinstance(data, dict):
                            raise ValueError()
                        kind = data.get("type")
                        if kind == "conversation.start":
                            language = data.get("language", "auto")
                            if language not in {"de", "de-CH", "fr", "it", "auto"}:
                                raise ValueError()
                            preferred_language = language
                            await emit({"type": "conversation.ready", "capabilities": {"mock": answer is None, "asr": asr is not None, "tts": tts is not None, "streaming": False, "text": True, "dialectVoices": sorted(dialect_tts)}})
                        elif kind in {"audio.start", "assistant.interrupt"}:
                            next_turn = data.get("turn")
                            if type(next_turn) is not int or next_turn <= turn:
                                continue  # Ignore duplicate/stale events.
                            # An invalid dialect rejects the event before the turn changes.
                            dialect = read_dialect(data) if kind == "audio.start" else None
                            if task:
                                task.cancel()
                            turn = next_turn
                            chunks.clear()
                            recording = kind == "audio.start"
                            # Read aloud only on request (stretch goal, off by default).
                            speak = recording and data.get("speak") is True
                            dialect_voice = recording and data.get("dialectVoice") is True
                            started_at = time.monotonic()
                            if not recording:
                                await emit({"type": "assistant.interrupted"})
                        elif kind == "text.query":
                            next_turn = data.get("turn")
                            text = data.get("text")
                            if type(next_turn) is not int or next_turn <= turn:
                                continue  # Ignore duplicate/stale events.
                            if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT:
                                raise ValueError()
                            dialect = read_dialect(data)
                            if task:
                                task.cancel()
                            turn = next_turn
                            recording = False
                            chunks.clear()
                            task = asyncio.create_task(process(None, turn, dialect=dialect, typed=text.strip()))
                        elif kind not in {"audio.end"}:
                            # Unknown events must not leave the client waiting.
                            await emit({"type": "conversation.error", "message": "Dieses Ereignis kennt der Sprachserver nicht. Bitte Seite und Server aktualisieren."})
                        elif kind == "audio.end" and data.get("turn") == turn and recording:
                            recording = False
                            audio = bytes(chunks)
                            chunks.clear()
                            if not audio:
                                await emit({"type": "conversation.error", "recoverable": True, "message": "Die Aufnahme ist leer. Bitte erneut sprechen."})
                            else:
                                task = asyncio.create_task(process(audio, turn, speak, dialect, dialect_voice=dialect_voice))
                    except (ValueError, TypeError):
                        await emit({"type": "conversation.error", "recoverable": True, "message": "Ungültiges Sprachereignis."})
                elif message.type == WSMsgType.ERROR:
                    break
        except (TimeoutError, ConnectionError):
            pass
        finally:
            # Release the session before any await: aiohttp may cancel this
            # handler when the client disconnects, which would skip the rest.
            sessions.discard(ws)
            chunks.clear()
            history.clear()
            if watcher:
                watcher.cancel()
            if task:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            await ws.close()
        return ws

    async def shutdown(_app):
        await asyncio.gather(*(ws.close(code=1001) for ws in list(sessions)), return_exceptions=True)
        if work:
            await asyncio.gather(*list(work), return_exceptions=True)

    # load_monitor: core.llm (auslastung, messprobe, router_modell, modellname); Grundlage der Auslastungsanzeige.
    probes = {}  # Modell -> Zeitpunkt der letzten Messprobe
    probe_tasks = set()

    async def apertus_load(request):
        if load_monitor is None:
            return web.json_response({"available": False})
        data = load_monitor.auslastung()
        probe_wanted = request.query.get("probe") == "1"
        now = time.monotonic()
        loop = asyncio.get_running_loop()
        for name, short in ((load_monitor.router_modell(), "8B"), (load_monitor.modellname(), "70B")):
            fresh = any(e["ok"] and e["alter_s"] < 60 for e in data["modelle"].get(short, {}).get("letzte", []))
            if probe_wanted and not work and name and not fresh and now - probes.get(name, -1e9) > 60:
                # Höchstens eine kleine Messanfrage pro Modell und Minute; nur auf ausdrücklichen Wunsch (?probe=1:
                # Anzeige offen, Tab sichtbar) und nie, solange ein Gespräch verarbeitet wird.
                probes[name] = now
                future = loop.run_in_executor(None, load_monitor.messprobe, name)
                probe_tasks.add(future)
                future.add_done_callback(probe_tasks.discard)
        return web.json_response({"available": True, **data})

    async def health(_request):
        # Lets the UI start in server mode when the real core is connected.
        return web.json_response({"mock": answer is None, "asr": asr is not None, "tts": tts is not None, "dialectVoices": sorted(dialect_tts)})

    app.router.add_get("/voice/health", health)
    app.router.add_get("/voice/apertus", apertus_load)
    app.router.add_get("/voice/ws", websocket)
    app.router.add_post("/voice/transcribe", transcribe_file)
    if web_dist:
        dist = Path(web_dist).resolve()
        async def index(_request):
            return web.FileResponse(dist / "index.html")
        app.router.add_get("/", index)
        app.router.add_static("/", dist, show_index=False, follow_symlinks=False)
    app.on_shutdown.append(shutdown)
    return app


def calculation_event(rechnung) -> dict | None:
    """Rechenweg aus dem Core für die Karte in der Oberfläche; nur vollständige, plausible Zahlen."""
    if not isinstance(rechnung, dict):
        return None
    felder = {
        "bill": "rechnung", "deductible": "franchise", "deductibleBefore": "franchise_bereits",
        "fromDeductible": "anteil_franchise", "coPay": "anteil_selbstbehalt", "youPay": "anteil_person",
        "insurerPays": "anteil_versicherung", "deductibleLeft": "franchise_offen_danach",
        "coPayLeft": "selbstbehalt_offen_danach",
    }
    werte = {}
    for name, quelle in felder.items():
        wert = rechnung.get(quelle)
        if isinstance(wert, bool) or not isinstance(wert, (int, float)) or wert < 0:
            return None
        werte[name] = float(wert)
    if abs(werte["youPay"] + werte["insurerPays"] - werte["bill"]) > 0.01:
        return None
    werte["coPayCap"] = 350.0 if rechnung.get("kind") else 700.0
    werte["capReached"] = bool(rechnung.get("selbstbehalt_gedeckelt"))
    return werte


def dialect_voices(angaben):
    stimmen = {}
    for angabe in angaben:
        code, _, pfad = angabe.partition("=")
        if code not in DIALECT_CODES or not pfad:
            raise SystemExit(f"--dialekt-stimme erwartet CODE=PFAD mit CODE aus {sorted(DIALECT_CODES)}")
        try:
            stimmen[code] = PiperTTS(pfad, zahlwoerter=ZAHLWOERTER.get(code))
        except Exception as error:
            raise SystemExit(f"--dialekt-stimme {code}: Modelldatei {pfad} nicht ladbar ({type(error).__name__}). "
                             "Datei vorhanden und vollständig? Mit --basel-stimme erneut herunterladen.") from None
    return stimmen


def language_voices(python, schritte):
    if not python:
        return {}
    from .omni_tts import omnivoice_stimmen
    print("Lade OmniVoice (Stimmen für de, fr, it) …", flush=True)
    try:
        stimmen = omnivoice_stimmen(python, schritte)
    except Exception as error:
        print(f"OmniVoice startet nicht ({type(error).__name__}); es spricht Piper, fr/it nur als Text.", flush=True)
        return {}
    print(f"OmniVoice bereit: {', '.join(sorted(stimmen))}", flush=True)
    return stimmen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true", help="Nur technische Demo-Antwort")
    mode.add_argument("--core", help="Vorhandene Core-Funktion, z.B. core:answer")
    parser.add_argument("--sources", help="Vorhandener Quellenloader, z.B. knowledge:lade_quellen")
    parser.add_argument("--asr-model", help="Whisper-Modellname oder lokaler CTranslate2-Pfad")
    parser.add_argument("--local-only", action="store_true", help="Keine Modelldownloads zur Laufzeit")
    parser.add_argument("--tts-model", help="Pfad zur lokalen Piper-ONNX-Datei")
    parser.add_argument("--web-dist", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--dialekt-stimme", action="append", default=[], metavar="CODE=PFAD",
                        help="Lokale Piper-Stimme für eine Dialektfassung, z.B. bs=build/piper-swissdial/bs_de_CH-swissdial_bs-medium.onnx")
    parser.add_argument("--verstehen", help="Apertus hört mit, z.B. core.hoeren:verstehen (Whisper bleibt Sicherheitsnetz)")
    parser.add_argument("--omnivoice-python", help="Python der OmniVoice-Umgebung: liest de/fr/it Satz für Satz mit OmniVoice vor (CC-BY-NC)")
    parser.add_argument("--omnivoice-schritte", type=int, default=8, help="OmniVoice-Diffusionsschritte (8 schnell, 16 genauer)")
    args = parser.parse_args()
    if args.core and not args.asr_model:
        parser.error("--core benötigt --asr-model")
    asr = WhisperASR(args.asr_model, local_only=args.local_only) if args.asr_model else None
    tts = PiperTTS(args.tts_model) if args.tts_model else None
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    monitor = None
    if args.core:
        try:
            from core import llm
            monitor = llm
            if not llm.konfiguriert():
                print("Hinweis: LLM_NAME, LLM_BASE_URL oder LLM_API_KEY fehlt (.env im Repo-Root, Vorlage .env.example). "
                      "Ohne Apertus antwortet der Bot nur mit festen Texten und Rechnungen.", flush=True)
        except ImportError:
            pass
    app = create_app(asr, tts, load_callable(args.core) if args.core else None,
                     load_callable(args.sources) if args.sources else lade_quellen, args.web_dist,
                     understand=load_callable(args.verstehen) if args.verstehen else None,
                     dialect_tts=dialect_voices(args.dialekt_stimme), load_monitor=monitor,
                     language_tts=language_voices(args.omnivoice_python, args.omnivoice_schritte))
    web.run_app(app, host="127.0.0.1", port=args.port, access_log=None)


if __name__ == "__main__":
    main()
