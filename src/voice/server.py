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

from .apertus_v2 import V2_DIALEKTE, ApertusV2, V2Fehler, label_zu_code, lies_token
from .asr import WhisperASR, zu_wav
from .run import ist_port_belegt, port_meldung
from .tts import PiperTTS
from .zahlwoerter import TABELLEN as ZAHLWOERTER

MAX_AUDIO = 15_000_000
MAX_WORK = 2
SLOT_WAIT = 60
# Total time one turn may wait for free model slots; well below the client's 120 s.
TURN_WAIT_BUDGET = 45
# Apertus hört höchstens so lange mit; danach gilt das Whisper-Transkript (Ziel: Antwort inkl. Dialekt in 10 s).
HEAR_BUDGET = 5
# Apertus CSS V2 (Clariden): Dialekt plus Hörfassung zusammen, danach gilt Whisper.
V2_AUDIO_BUDGET = 12
# Dialektfassung durch V2, danach bleibt die hochdeutsche Antwort.
V2_TRANSLATE_BUDGET = 15
# Obergrenze für einen ganzen Zug mit V2, unter dem 120-s-Zeitlimit des Clients.
V2_TURN_LIMIT = 100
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
    # "auto": the dialect detected by Apertus CSS V2, if it is one V2 was trained on.
    dialect = data.get("dialect")
    if dialect is not None and (not isinstance(dialect, str) or (dialect not in DIALECT_CODES and dialect != "auto")):
        raise ValueError()
    return dialect


# Nur diese Dialekte wurden von Muttersprachlern geprüft und dürfen mit Dialektstimme gesprochen werden.
SPOKEN_DIALECTS = frozenset({"bs", "zh"})
DIALECT_MIN_REMAINING = 6.0  # Restzeit (s), unter der die Dialektstimme gar nicht erst startet
DIALECT_MAX_SYNTH = 10.0  # Höchstdauer (s) für eine Dialektsynthese
FALLBACK_RESERVE = 3.0  # Zeit (s), die für den Rückfall auf die Standardstimme bleibt

log = logging.getLogger("voice.server")

LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def netz_warnung(host):
    # Warnung, wenn der Server nicht nur auf Loopback lauscht. --allow-host ist keine Zugriffskontrolle.
    if str(host).strip().lower() in LOOPBACK_HOSTS:
        return None
    return (f"WARNUNG: Sprachserver lauscht auf {host}. Jedes Gerät, das diese Adresse erreicht, kann "
            "/voice/ws nutzen (Aufnahmen, Apertus-Aufrufe); --allow-host ist keine Zugriffskontrolle. "
            "Nur für lokale Tests im eigenen WLAN, nicht für die Demo.")


# Wie bei gesprochenem Englisch (asr.py): der Bot kann nur Deutsch, Französisch und Italienisch.
ENGLISCH_GETIPPT = "Diese Sprache wird nicht unterstützt. Bitte auf Deutsch, Französisch oder Italienisch schreiben."


def englisch_erkennung():
    """Englisch-Erkennung des Core für getippte Fragen, oder None, wenn der Core sie nicht anbietet.

    Fehlt sie, läuft alles wie bisher (der Core antwortet auf Deutsch), statt jede Frage abzubrechen.
    """
    try:
        from core.router import _englisch
    except ImportError:
        return None
    return _englisch if callable(_englisch) else None


def create_app(asr=None, tts=None, answer=None, source_loader=lade_quellen, web_dist=None,
               understand=None, to_wav=zu_wav, dialect_tts=None, load_monitor=None, language_tts=None,
               v2=None, lexicon=None, hear_with_v2=False, allowed_hosts=None):
    # v2: optional apertus_v2.ApertusV2 (Clariden). Schreibt bs/ag/be/zh um; der Core bleibt die
    # fachliche Antwort. Ohne V2 läuft alles wie bisher. Dabei geht nur die Antwort des Bots an
    # Clariden, nie die Frage. hear_with_v2 (Opt-in): zusätzlich geht die Aufnahme an Clariden
    # (Dialekterkennung, Hörfassung) und ersetzt «understand».
    # lexicon: optional lexikon.Lexikon, nur Belege für die Technikansicht, nie in der Antwort.
    pipe = None
    if v2 is not None:
        from . import v2_pipeline as pipe
    # dialect_tts: {Dialektcode: PiperTTS}; spricht die Dialektfassung, wenn der Client «dialectVoice» wünscht.
    # Ohne Core (Demo) wird nie im Dialekt gesprochen: dann auch keine Stimme melden.
    dialect_tts = (dialect_tts or {}) if answer else {}
    # language_tts: {Sprache: Stimme}, z.B. OmniVoice für de/fr/it; hat Vorrang vor tts.
    # Eine Stimme mit saetze() wird Satz für Satz gesprochen.
    language_tts = language_tts or {}
    # Getipptes Englisch wird wie gesprochenes abgelehnt (nur mit Core; die Demo antwortet ohnehin fest).
    is_english = englisch_erkennung() if answer else None
    # Eng begrenzte Entwicklungsoption: zusätzlich erlaubte Hostnamen (ohne Port),
    # z. B. 10.0.2.2 (Android-Emulator) oder die LAN-IP für ein physisches Gerät.
    # Standard bleibt Loopback-only; die Browser-Origin-Prüfung bleibt unverändert.
    # Das ist KEINE Zugriffskontrolle: wer den Server erreicht, kann den Host-Header setzen.
    extra_hosts = {str(host).strip().lower().split(":", 1)[0] for host in (allowed_hosts or ())}
    allowed_host_names = {"127.0.0.1", "localhost"} | {host for host in extra_hosts if host}
    # understand: optional core.hoeren.verstehen(wav, whisper_text, sprache=...); Whisper bleibt das Sicherheitsnetz.
    # Locks inside ASR/TTS also bound work when cancelled threads finish late.
    sessions = set()
    work = set()
    slots = asyncio.Semaphore(MAX_WORK)

    @web.middleware
    async def origin_check(request, handler):
        if request.host.split(":", 1)[0].lower() not in allowed_host_names:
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

        async def v2_hear(audio, transcript, remaining):
            # Apertus CSS V2 hört mit: Dialekt und Hörfassung. Whisper bleibt das Sicherheitsnetz;
            # die V2-Fassung gilt nur, wenn Zahlen und heikle Absichten gleich bleiben.
            info = {"status": "ok", "used": "whisper", "detectedDialect": None, "normalized": None,
                    "reason": None, "latency": {}}
            if not hear_with_v2:
                info.update(status="skipped", reason="Hören mit V2 ist ausgeschaltet; es gilt Whisper.")
                return transcript, info
            if transcript.get("sprache") not in {"de", None}:
                info.update(status="skipped", reason="V2 ist nur auf Deutsch und Schweizerdeutsch trainiert.")
                return transcript, info
            if pipe.audio_bleibt_lokal(transcript["text"]):
                info.update(status="skipped", reason="Geschützte Angabe: Die Aufnahme bleibt lokal.")
                return transcript, info
            if v2.pausiert:
                info.update(status="unavailable", reason=pause_reason())
                return transcript, info
            normalized = None
            budget = max(min(V2_AUDIO_BUDGET, remaining()), 0)
            try:
                async with asyncio.timeout(budget):
                    wav = await offload(to_wav, audio, _wait=remaining())
                    detected = await v2.dialect(wav)
                    info["latency"]["dialect"] = detected.roundtrip_seconds
                    code, known = label_zu_code(detected.text)
                    info["detectedDialect"] = code or ("de" if known else None)
                    normalized = await v2.normalize(wav)
                    info["latency"]["normalize"] = normalized.roundtrip_seconds
            except V2Fehler as error:
                info.update(status="unavailable" if error.art in {"nicht_erreichbar", "timeout"} else "error",
                            reason=str(error))
            except TimeoutError:
                if budget >= V2_AUDIO_BUDGET:
                    v2.ausfall(True, "Zeitlimit beim Hören überschritten.")
                info.update(status="timeout", reason="Apertus CSS V2 war zu langsam; es gilt das Whisper-Transkript.")
            except ValueError as error:
                info.update(status="error", reason=str(error))
            log.info("v2 hören: %s", info["status"])  # keine Inhalte loggen
            if normalized is None:
                return transcript, info
            info["normalized"] = normalized.text
            if normalized.hit_token_limit:
                info["reason"] = "Hörfassung abgeschnitten (Tokenlimit); es gilt Whisper."
                return transcript, info
            try:
                conflict = pipe.betragskonflikt(transcript["text"], normalized.text)
                reason = pipe.normalisierung_pruefen(transcript["text"], normalized.text)
            except Exception:  # noqa: BLE001  Prüfung nicht möglich: Whisper gilt
                log.exception("v2 hören: Prüfung fehlgeschlagen")
                info["reason"] = "Prüfung der Hörfassung nicht möglich; es gilt Whisper."
                return transcript, info
            if conflict:
                # Im Live-Test erfand V2 Beträge; bei Abweichung gilt still Whisper (keine Rückfrage).
                info["reason"] = "Beträge weichen ab ({} statt {}); es gilt Whisper.".format(
                    ", ".join(conflict[1]) or "–", ", ".join(conflict[0]) or "–")
                return transcript, info
            if reason:
                info["reason"] = f"Whisper gilt ({reason})."
                return transcript, info
            info["used"] = "v2"
            return {**transcript, "text": normalized.text}, info

        async def v2_dialect(text, code, started):
            # Dialektfassung: zuerst feste, geprüfte Sätze des Core, dann V2 /translate mit Prüfung.
            # Rückgabe (Fassung oder None, Quelle, Grund, Latenz).
            reviewed = pipe.gepruefter_satz(text, code)
            if reviewed:
                return reviewed, "reviewed", None, None
            # Eigenes Budget, nicht der Rest des Zuges: Ein langsamer Core darf V2 nicht die Zeit
            # nehmen und dann den Schutzschalter auslösen (Messlauf 5.12.2026).
            budget = min(V2_TRANSLATE_BUDGET, started + V2_TURN_LIMIT - time.monotonic())
            if budget < min(2, V2_TRANSLATE_BUDGET):
                return None, None, "Keine Zeit mehr für die Dialektfassung; Hochdeutsch bleibt.", None
            try:
                async with asyncio.timeout(budget):
                    out = await v2.translate(text, code)
            except V2Fehler as error:
                return None, None, str(error), None
            except TimeoutError:
                if budget >= V2_TRANSLATE_BUDGET:
                    v2.ausfall(True, "Zeitlimit bei der Dialektfassung überschritten.")
                return None, None, "Apertus CSS V2 war für die Dialektfassung zu langsam.", None
            if out.hit_token_limit:
                return None, None, "Dialektfassung abgeschnitten (Tokenlimit).", out.roundtrip_seconds
            try:
                reason = pipe.dialektfassung_pruefen(text, out.text)
            except Exception:  # noqa: BLE001  ohne Prüfung keine Dialektfassung
                log.exception("v2 dialekt: Prüfung fehlgeschlagen")
                reason = "Prüfung nicht möglich"
            if reason:
                log.info("v2 dialekt verworfen: %s", reason)  # Grund ohne Inhalt
                return None, None, f"Dialektfassung verworfen ({reason}); Hochdeutsch bleibt.", out.roundtrip_seconds
            return out.text.strip().strip("«»\"").strip(), "v2", None, out.roundtrip_seconds

        def pause_reason():
            return "Apertus CSS V2 pausiert nach einem Ausfall und wird im Hintergrund geprüft."

        async def process(audio, current_turn, speak=False, dialect=None, typed=None, dialect_voice=False):
            started = time.monotonic()
            deadline = started + TURN_WAIT_BUDGET
            dialect_text = dialect_source = None

            def remaining():
                return deadline - time.monotonic()

            requested_dialect = dialect
            v2_info = None
            try:
                await emit({"type": "assistant.status", "status": "thinking"}, current_turn)
                if typed is not None:
                    if is_english and is_english(typed):
                        # Gleich wie gesprochenes Englisch: freundlich ablehnen statt auf Deutsch antworten.
                        raise ValueError(ENGLISCH_GETIPPT)
                    # Typed input uses the same core and sources path without ASR.
                    # Bei «auto» erkennt der Core die Sprache selbst («Où trouver …?» → fr); sonst kam Französisch auf Deutsch zurück.
                    language = None if preferred_language == "auto" else "de" if preferred_language == "de-CH" else preferred_language
                    transcript = {"text": typed, "sprache": language}
                    await emit({"type": "transcript.final", "text": typed}, current_turn)
                elif asr:
                    transcript = await offload(asr.transcribe_bytes, audio, _wait=remaining())
                    whisper_text = transcript["text"]
                    if v2 is not None and hear_with_v2:
                        transcript, v2_info = await v2_hear(audio, transcript, remaining)
                    elif understand:
                        transcript = await hear_along(audio, transcript, remaining)
                    audio = b""
                    final = {"type": "transcript.final", "text": transcript["text"], "language": transcript["sprache"]}
                    if v2_info is not None:
                        # Rohtranskript (Whisper) und geprüfte Frage getrennt anzeigen.
                        final.update({"whisperText": whisper_text, "normalizedText": v2_info["normalized"],
                                      "questionSource": v2_info["used"]})
                        if hear_with_v2:
                            final["detectedDialect"] = v2_info["detectedDialect"]
                    await emit(final, current_turn)
                elif answer:
                    raise ValueError("ASR fehlt. Der Core-Modus benötigt --asr-model.")
                else:
                    transcript = {"text": "Audio empfangen. Keine Spracherkennung konfiguriert.", "sprache": "de"}
                    await emit({"type": "transcript.final", "text": transcript["text"]}, current_turn)
                audio = b""
                if current_turn != turn:
                    return
                v2_event = None
                if v2 is not None:
                    v2_event = {"status": v2_info["status"] if v2_info else "skipped",
                                "reason": v2_info["reason"] if v2_info else None,
                                "latency": dict(v2_info["latency"]) if v2_info else {}}
                if v2 is not None and v2.pause_vorbei:
                    await refresh_v2()  # im Hintergrund; dieser Zug nutzt V2 noch nicht
                # Dialektwahl: die manuelle Auswahl gilt; «auto» übernimmt nur einen von V2 erkannten,
                # trainierten Dialekt (bs, ag, be, zh), sonst Hochdeutsch.
                if dialect == "auto":
                    detected = v2_info["detectedDialect"] if v2_info else None
                    dialect = detected if v2 is not None and detected in V2_DIALEKTE else None
                dialect_text = None
                if answer:
                    response_language = transcript["sprache"] if preferred_language == "auto" else "de" if preferred_language == "de-CH" else preferred_language
                    # Dialect versions exist only for German answers.
                    dialect = dialect if response_language in {"de", None} else None
                    # Mit V2 schreibt V2 die trainierten Dialekte um, der Core liefert nur Hochdeutsch.
                    # Pausiert V2 (Schutzschalter), liefert der Core die Dialektfassung wie ohne V2.
                    use_v2_dialect = v2 is not None and dialect in V2_DIALEKTE and not v2.pausiert
                    if v2_event is not None and v2 is not None and v2.pausiert and dialect in V2_DIALEKTE:
                        v2_event.update(status="unavailable", reason=pause_reason())
                    result = await offload(answer, transcript["text"], list(history), _wait=remaining(),
                                           sprache=response_language,
                                           dialekt=None if use_v2_dialect else dialect)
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
                    dialect_source = None
                    if use_v2_dialect and response_language == "de" and text and result["typ"] != "medizin":
                        # Notfall und Medizin bleiben Hochdeutsch (wie im Core).
                        dialect_text, dialect_source, fallback, translate_latency = await v2_dialect(text, dialect, started)
                        if translate_latency is not None:
                            v2_event["latency"]["translate"] = translate_latency
                        if fallback:
                            event["dialectFallback"] = fallback
                        if current_turn != turn:
                            return
                    elif not use_v2_dialect:
                        dialect_text = result.get("text_dialekt")
                        if result.get("dialekt_quelle") in {"geprueft", "apertus"}:
                            dialect_source = "reviewed" if result["dialekt_quelle"] == "geprueft" else "apertus"
                    if dialect and isinstance(dialect_text, str) and dialect_text:
                        event.update({"dialectText": dialect_text, "dialect": dialect})
                        if dialect_source:
                            event["dialectSource"] = dialect_source
                    if requested_dialect == "auto":
                        event["dialectRequested"] = "auto"
                    if v2_event is not None:
                        event["v2"] = v2_event
                        # Aktueller Modellstatus bei jeder Antwort, damit die Anzeige einen Ausfall
                        # mitten im Gespräch zeigt (capabilities kommen nur beim Start).
                        event["apertusV2"] = v2_capabilities()["apertusV2"]
                    if lexicon is not None and dialect and dialect_text:
                        # Nur Belege für die Technikansicht; nie Teil der Antwort.
                        try:
                            event["lexicon"] = await offload(lexicon.belege, text, dialect, _wait=min(remaining(), 2))
                        except Exception:  # noqa: BLE001  Lexikon ist optional
                            pass
                    event["latencySeconds"] = round(time.monotonic() - started, 2)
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
                        and dialect_source == "reviewed" and dialect_text:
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
                            await refresh_v2()
                            await emit({"type": "conversation.ready", "capabilities": {"mock": answer is None, "asr": asr is not None, "tts": tts is not None, "streaming": False, "text": True, "dialectVoices": sorted(dialect_tts), **v2_capabilities()}})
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
                            # Vorlesen und Dialektstimme wie bei audio.start, nur auf Wunsch.
                            speak = data.get("speak") is True
                            dialect_voice = data.get("dialectVoice") is True
                            task = asyncio.create_task(process(None, turn, speak, dialect, typed=text.strip(),
                                                               dialect_voice=dialect_voice))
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
        if v2 is not None:
            await v2.close()

    def v2_capabilities():
        # Modellstatus für die Oberfläche; ohne V2 keine Felder (ältere Clients bleiben gleich).
        if v2 is None:
            return {}
        return {"apertusV2": {**v2.status.als_dict(), "hearing": hear_with_v2}, "v2Dialects": sorted(V2_DIALEKTE)}

    async def check_v2(_app=None):
        # Beim Start und bei /voice/health: erreichbar? Ein Fehler hält den Server nicht an.
        if v2 is None or v2.beschaeftigt:
            return
        try:
            await v2.health()
            if v2.status.modell is None:
                await v2.model()
        except V2Fehler as error:
            log.warning("Apertus CSS V2: %s", error)

    v2_check = None

    async def refresh_v2():
        # Höchstens alle 15 s und im Hintergrund: Health und Gesprächsstart antworten sofort mit
        # dem letzten Stand (die Oberfläche bricht /voice/health nach 4 s ab). Nach Ablauf der
        # Pause des Schutzschalters sofort, damit V2 nach Erfolg wieder benutzt wird.
        nonlocal v2_check
        if v2 is None or (v2_check is not None and not v2_check.done()):
            return
        if v2.pause_vorbei or v2.status.geprueft_um is None or time.time() - v2.status.geprueft_um > 15:
            v2_check = asyncio.create_task(check_v2())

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
        await refresh_v2()
        return web.json_response({"mock": answer is None, "asr": asr is not None, "tts": tts is not None, "dialectVoices": sorted(dialect_tts), **v2_capabilities()})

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
    app.on_startup.append(check_v2)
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
    parser.add_argument("--host", default="127.0.0.1",
                        help="Bindungsadresse (Entwicklung: 0.0.0.0 nur zusammen mit --allow-host für Emulator/Gerät)")
    parser.add_argument("--allow-host", action="append", default=[], metavar="HOST",
                        help="Zusätzlich erlaubter Hostname ohne Port, z. B. 10.0.2.2 oder die LAN-IP des Rechners")
    parser.add_argument("--dialekt-stimme", action="append", default=[], metavar="CODE=PFAD",
                        help="Lokale Piper-Stimme für eine Dialektfassung, z.B. bs=build/piper-swissdial/bs_de_CH-swissdial_bs-medium.onnx")
    parser.add_argument("--verstehen", help="Apertus hört mit, z.B. core.hoeren:verstehen (Whisper bleibt Sicherheitsnetz)")
    parser.add_argument("--apertus-v2", metavar="URL",
                        help="Apertus CSS V2 über SSH-Tunnel, z.B. http://127.0.0.1:18800 (scripts/clariden_tunnel.sh). "
                             "Ersetzt --verstehen und schreibt Basel, Aargau, Bern und Zürich um.")
    parser.add_argument("--apertus-v2-token-datei", type=Path, metavar="PFAD",
                        help="Optional: Datei mit Bearer-Token, falls der V2-Server einen verlangt (nie ins Repo).")
    parser.add_argument("--apertus-v2-timeout", type=float, default=60.0, metavar="SEK",
                        help="Zeitlimit pro V2-Aufruf in Sekunden (Standard 60)")
    parser.add_argument("--apertus-v2-hoeren", action="store_true",
                        help="Opt-in: die Aufnahme geht zusätzlich an Clariden (Dialekterkennung, Hörfassung). "
                             "Im Live-Test ohne Nutzen und 1.5–4.5 s langsamer; Standard aus.")
    parser.add_argument("--lexikon", type=Path, metavar="PFAD",
                        help="Optional: lexicon.sqlite aus scripts/dialect_retriever.py; Belege nur in der Technikansicht.")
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
    v2 = None
    if args.apertus_v2:
        if not args.core:
            parser.error("--apertus-v2 benötigt --core (V2 hört und übersetzt, der Core antwortet)")
        try:
            v2 = ApertusV2(args.apertus_v2, token=lies_token(args.apertus_v2_token_datei),
                           timeout=args.apertus_v2_timeout)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        if args.verstehen and args.apertus_v2_hoeren:
            print("Hinweis: --verstehen wird ignoriert, Apertus CSS V2 hört mit.", flush=True)
        if args.apertus_v2_hoeren:
            print("Achtung: Mit --apertus-v2-hoeren gehen Aufnahmen an den Modellserver auf Clariden. "
                  "Was dort protokolliert wird, legt das Serverskript auf Clariden fest.", flush=True)
        print(f"Apertus CSS V2: {v2.base_url} (Tunnel muss offen sein, sonst gilt Whisper und Hochdeutsch).", flush=True)
    lexicon = None
    if args.lexikon:
        from .lexikon import Lexikon
        try:
            lexicon = Lexikon(args.lexikon)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    app = create_app(asr, tts, load_callable(args.core) if args.core else None,
                     load_callable(args.sources) if args.sources else lade_quellen, args.web_dist,
                     understand=None if v2 and args.apertus_v2_hoeren else load_callable(args.verstehen) if args.verstehen else None,
                     dialect_tts=dialect_voices(args.dialekt_stimme), load_monitor=monitor,
                     language_tts=language_voices(args.omnivoice_python, args.omnivoice_schritte),
                     v2=v2, lexicon=lexicon, hear_with_v2=args.apertus_v2_hoeren,
                     allowed_hosts=args.allow_host)
    warnung = netz_warnung(args.host)
    if warnung:
        log.warning(warnung)
    try:
        web.run_app(app, host=args.host, port=args.port, access_log=None)
    except OSError as error:
        # run.py prüft den Port schon vor der Installation; das hier fängt direkte Starts und Wettläufe ab.
        if ist_port_belegt(error):
            raise SystemExit(port_meldung(args.port)) from None
        raise


if __name__ == "__main__":
    main()
