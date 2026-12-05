import threading
import time
import unittest
from unittest import mock

from aiohttp.test_utils import TestClient, TestServer

from voice import server as server_module
from voice.server import create_app


class FakeASR:
    def __init__(self):
        self.sprache = "de"

    def transcribe_bytes(self, audio):
        return {"text": "Frage", "sprache": self.sprache}


class DialectTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.calls = []

        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            self.calls.append({"text": text, "verlauf": verlauf, "sprache": sprache, "dialekt": dialekt})
            result = {"typ": "antwort", "text": "Hochdeutsch", "quellen": []}
            if dialekt:
                result.update({"text_dialekt": "Dialäkt", "dialekt": dialekt})
            return result

        self.fake_answer = fake_answer
        self.asr = FakeASR()
        app = create_app(asr=self.asr, answer=fake_answer, source_loader=lambda s: [])
        self.client = TestClient(TestServer(app))
        await self.client.start_server()
        self.ws = await self.client.ws_connect("/voice/ws")

    async def asyncTearDown(self):
        await self.ws.close()
        await self.client.close()

    async def read_turn(self, ws):
        events = []
        while True:
            event = (await ws.receive_json(timeout=5))["event"]
            events.append(event)
            if event["type"] in {"turn.complete", "conversation.error"}:
                return events

    async def turn(self, ws, n, **extra):
        await ws.send_json({"type": "audio.start", "turn": n, "mimeType": "audio/webm", "speak": False, **extra})
        await ws.send_bytes(b"\x00")
        await ws.send_json({"type": "audio.end", "turn": n})
        return await self.read_turn(ws)

    async def query(self, ws, n, **extra):
        await ws.send_json({"type": "text.query", "turn": n, "text": "Frage", **extra})
        return await self.read_turn(ws)

    async def test_dialect_reaches_answer(self):
        events = await self.turn(self.ws, 1, dialect="vs")
        self.assertEqual(self.calls[-1]["dialekt"], "vs")
        text = next(e for e in events if e["type"] == "assistant.text")
        self.assertEqual((text["text"], text["dialectText"], text["dialect"]), ("Hochdeutsch", "Dialäkt", "vs"))

    async def test_no_dialect_by_default(self):
        events = await self.turn(self.ws, 1)
        self.assertIsNone(self.calls[-1]["dialekt"])
        self.assertNotIn("dialectText", next(e for e in events if e["type"] == "assistant.text"))

    async def test_dialect_ignored_for_french(self):
        self.asr.sprache = "fr"
        await self.turn(self.ws, 1, dialect="vs")
        self.assertIsNone(self.calls[-1]["dialekt"])

    async def test_invalid_dialect_rejected(self):
        events = await self.turn(self.ws, 1, dialect="../x")
        self.assertEqual(events[-1]["type"], "conversation.error")
        self.assertEqual(self.calls, [])
        await self.turn(self.ws, 2)  # Session stays usable.
        self.assertEqual(len(self.calls), 1)

    async def test_history_keeps_standard_german(self):
        await self.turn(self.ws, 1, dialect="vs")
        await self.turn(self.ws, 2, dialect="vs")
        self.assertEqual(self.calls[-1]["verlauf"][-1], {"rolle": "bot", "text": "Hochdeutsch"})

    async def test_explicit_null_dialect_means_none(self):
        events = await self.turn(self.ws, 1, dialect=None)
        self.assertEqual(events[-1]["type"], "turn.complete")
        self.assertIsNone(self.calls[-1]["dialekt"])

    async def test_unknown_dialect_code_rejected(self):
        events = await self.turn(self.ws, 1, dialect="xx")
        self.assertEqual(events[-1]["type"], "conversation.error")
        self.assertEqual(self.calls, [])

    def test_dialect_codes_match_core(self):
        from core.dialekt import DIALEKTE
        from voice.server import DIALECT_CODES

        self.assertEqual(DIALECT_CODES, set(DIALEKTE))

    async def test_non_string_dialect_rejected(self):
        events = await self.turn(self.ws, 1, dialect=5)
        self.assertEqual(events[-1]["type"], "conversation.error")
        self.assertEqual(self.calls, [])

    async def test_dialect_passed_for_swiss_german_setting(self):
        await self.ws.send_json({"type": "conversation.start", "language": "de-CH"})
        self.assertEqual((await self.ws.receive_json(timeout=5))["event"]["type"], "conversation.ready")
        await self.turn(self.ws, 1, dialect="vs")
        self.assertEqual(self.calls[-1]["dialekt"], "vs")

    async def test_speech_stays_standard_german(self):
        spoken = []

        class FakeTTS:
            def synthesize(self, text):
                spoken.append(text)
                return b"RIFF"

        app = create_app(asr=self.asr, tts=FakeTTS(), answer=self.fake_answer, source_loader=lambda s: [])
        async with TestClient(TestServer(app)) as client:
            ws = await client.ws_connect("/voice/ws")
            events = await self.turn(ws, 1, speak=True, dialect="vs")
            await ws.close()
        self.assertIn("assistant.audio", [e["type"] for e in events])
        self.assertEqual(spoken, ["Hochdeutsch"])

    async def test_dialect_reaches_answer_for_typed_question(self):
        events = await self.query(self.ws, 1, dialect="be")
        self.assertEqual(self.calls[-1]["dialekt"], "be")
        text = next(e for e in events if e["type"] == "assistant.text")
        self.assertEqual((text["dialectText"], text["dialect"]), ("Dialäkt", "be"))

    async def test_typed_question_lets_core_detect_language(self):
        # «auto»: getippte Fragen kommen ohne feste Sprache zum Core («Où trouver …?» kam sonst auf Deutsch).
        await self.query(self.ws, 1)
        self.assertIsNone(self.calls[-1]["sprache"])

    async def test_invalid_dialect_rejected_for_typed_question(self):
        events = await self.query(self.ws, 1, dialect="../x")
        self.assertEqual(events[-1]["type"], "conversation.error")
        self.assertEqual(self.calls, [])


class VerstehenTest(unittest.IsolatedAsyncioTestCase):
    """Apertus hört mit: das Ergebnis von verstehen() geht an answer(), Whisper bleibt Rückfall."""

    async def start(self, understand):
        self.calls = []

        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            self.calls.append(text)
            return {"typ": "antwort", "text": "ok", "quellen": []}

        app = create_app(asr=FakeASR(), answer=fake_answer, source_loader=lambda s: [],
                         understand=understand, to_wav=lambda a: b"RIFF" + a)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()
        self.ws = await self.client.ws_connect("/voice/ws")

    async def asyncTearDown(self):
        await self.ws.close()
        await self.client.close()

    async def turn(self):
        await self.ws.send_json({"type": "audio.start", "turn": 1, "mimeType": "audio/webm", "speak": False})
        await self.ws.send_bytes(b"\x00")
        await self.ws.send_json({"type": "audio.end", "turn": 1})
        events = []
        while True:
            event = (await self.ws.receive_json(timeout=5))["event"]
            events.append(event)
            if event["type"] in {"turn.complete", "conversation.error"}:
                return events

    async def test_apertus_fassung_geht_an_answer(self):
        seen = {}

        def understand(wav, whisper, sprache=None):
            seen.update(wav=wav, whisper=whisper, sprache=sprache)
            return {"text": "Korrigierte Frage", "quelle": "apertus", "grund": None}

        await self.start(understand)
        events = await self.turn()
        self.assertEqual(self.calls, ["Korrigierte Frage"])
        self.assertEqual(seen, {"wav": b"RIFF\x00", "whisper": "Frage", "sprache": "de"})
        self.assertEqual(next(e for e in events if e["type"] == "transcript.final")["text"], "Korrigierte Frage")

    async def test_whisper_bei_fehler(self):
        def understand(wav, whisper, sprache=None):
            raise RuntimeError("Gateway weg")

        await self.start(understand)
        events = await self.turn()
        self.assertEqual(self.calls, ["Frage"])
        self.assertEqual(events[-1]["type"], "turn.complete")

    async def test_whisper_bei_langsamem_apertus(self):
        def understand(wav, whisper, sprache=None):
            time.sleep(0.6)
            return {"text": "Zu spät", "quelle": "apertus"}

        with mock.patch.object(server_module, "HEAR_BUDGET", 0.1):
            await self.start(understand)
            started = time.monotonic()
            events = await self.turn()
        self.assertLess(time.monotonic() - started, 0.5)
        self.assertEqual(self.calls, ["Frage"])
        self.assertEqual(events[-1]["type"], "turn.complete")

    async def test_whisper_bei_leerem_ergebnis(self):
        await self.start(lambda wav, whisper, sprache=None: {"text": "  ", "quelle": "apertus"})
        await self.turn()
        self.assertEqual(self.calls, ["Frage"])


class DialektStimmeTest(unittest.IsolatedAsyncioTestCase):
    """«One more thing»: mit dialectVoice spricht die Dialektstimme die geprüfte Dialektfassung."""

    class Stimme:
        def __init__(self, name, fehler=False):
            self.name, self.texte, self.fehler = name, [], fehler

        def synthesize(self, text):
            self.texte.append(text)
            if self.fehler:
                raise RuntimeError("Phonemisierung kaputt")
            return b"RIFF" + self.name.encode()

    async def starten(self, quelle="geprueft", dialekttext="Baseldytsch", stimmen=None):
        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            r = {"typ": "antwort", "text": "Hochdeutsch", "quellen": []}
            if dialekt and dialekttext:
                r.update({"text_dialekt": dialekttext, "dialekt": dialekt})
                if quelle:
                    r["dialekt_quelle"] = quelle
            return r

        self.hd = self.Stimme("hd")
        self.bs = self.Stimme("bs")
        app = create_app(asr=FakeASR(), tts=self.hd, answer=fake_answer, source_loader=lambda s: [],
                         dialect_tts=stimmen if stimmen is not None else {"bs": self.bs, "zh": self.bs, "be": self.bs})
        self.client = TestClient(TestServer(app))
        await self.client.start_server()
        self.ws = await self.client.ws_connect("/voice/ws")

    async def asyncTearDown(self):
        if hasattr(self, "ws"):
            await self.ws.close()
            await self.client.close()

    async def turn(self, speak=True, nr=1, **extra):
        start = {"type": "audio.start", "turn": nr, "mimeType": "audio/webm", **extra}
        if speak:
            start["speak"] = True
        await self.ws.send_json(start)
        await self.ws.send_bytes(b"\x00")
        await self.ws.send_json({"type": "audio.end", "turn": nr})
        gesehen = []
        while True:
            event = (await self.ws.receive_json(timeout=5))["event"]
            gesehen.append(event["type"])
            if event["type"] in {"turn.complete", "conversation.error"}:
                return event, gesehen

    async def frage(self, nr=1, **extra):
        # Getippte Frage (text.query) mit denselben Schaltern wie audio.start.
        await self.ws.send_json({"type": "text.query", "turn": nr, "text": "Frage", **extra})
        gesehen = []
        while True:
            event = (await self.ws.receive_json(timeout=5))["event"]
            gesehen.append(event["type"])
            if event["type"] in {"turn.complete", "conversation.error"}:
                return event, gesehen

    def gesprochen(self):
        return self.bs.texte, self.hd.texte

    async def test_getippt_mit_vorlesen_und_dialektstimme(self):
        await self.starten()
        event, gesehen = await self.frage(dialect="bs", speak=True, dialectVoice=True)
        self.assertEqual(event["type"], "turn.complete")
        self.assertIn("assistant.audio", gesehen)
        self.assertEqual(self.gesprochen(), (["Baseldytsch"], []))

    async def test_getippt_mit_vorlesen_ohne_dialektstimme(self):
        await self.starten()
        await self.frage(dialect="bs", speak=True)
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_getippt_ohne_vorlesen_still(self):
        await self.starten()
        event, gesehen = await self.frage(dialect="bs", dialectVoice=True)
        self.assertEqual(event["type"], "turn.complete")
        self.assertNotIn("assistant.audio", gesehen)
        self.assertEqual(self.gesprochen(), ([], []))

    async def test_dialektstimme_spricht_geprueften_text(self):
        await self.starten()
        await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(self.gesprochen(), (["Baseldytsch"], []))

    async def test_ohne_schalter_hochdeutsch(self):
        await self.starten()
        await self.turn(dialect="bs")
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_dialekt_ohne_stimme_faellt_auf_hochdeutsch(self):
        await self.starten(stimmen={"bs": self.Stimme("bs")})
        await self.turn(dialect="zh", dialectVoice=True)
        self.assertEqual(self.hd.texte, ["Hochdeutsch"])

    async def test_apertus_umschrift_wird_nicht_gesprochen(self):
        await self.starten(quelle="apertus")
        await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_ohne_herkunft_wird_nicht_gesprochen(self):
        await self.starten(quelle=None)
        await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_ungepruefter_dialekt_hochdeutsch(self):
        await self.starten()
        await self.turn(dialect="be", dialectVoice=True)
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_dialekt_gesetzt_aber_kein_dialekttext(self):
        await self.starten(dialekttext=None)
        await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_dialectvoice_ohne_speak(self):
        await self.starten()
        event, gesehen = await self.turn(speak=False, dialect="bs", dialectVoice=True)
        self.assertEqual(event["type"], "turn.complete")
        self.assertNotIn("assistant.audio", gesehen)
        self.assertEqual(self.gesprochen(), ([], []))

    async def test_piper_wirft_rueckfall_auf_standardstimme(self):
        await self.starten()
        self.bs.fehler = True
        event, gesehen = await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(event["type"], "turn.complete")
        self.assertIn("assistant.audio", gesehen)
        self.assertEqual(self.gesprochen(), (["Baseldytsch"], ["Hochdeutsch"]))

    async def test_zuercher_stimme_spricht_geprueften_text(self):
        await self.starten()
        await self.turn(dialect="zh", dialectVoice=True)
        self.assertEqual(self.gesprochen(), (["Baseldytsch"], []))

    async def test_haengende_dialektstimme_wird_begrenzt(self):
        # Piper hängt: nach dem Restbudget spricht die Standardstimme, der Zug endet rechtzeitig.
        await self.starten()
        freigabe = threading.Event()
        self.addCleanup(freigabe.set)
        self.bs.synthesize = lambda text: (freigabe.wait(10), b"RIFFbs")[1]
        with mock.patch.object(server_module, "TURN_WAIT_BUDGET", 2.0),                 mock.patch.object(server_module, "DIALECT_MIN_REMAINING", 0.5),                 mock.patch.object(server_module, "FALLBACK_RESERVE", 0.5):
            beginn = time.monotonic()
            event, gesehen = await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(event["type"], "turn.complete")
        self.assertIn("assistant.audio", gesehen)
        self.assertEqual(self.hd.texte, ["Hochdeutsch"])
        self.assertLess(time.monotonic() - beginn, 3.5)

    async def test_haengende_dialektstimme_wird_gesperrt(self):
        # Ein hängender Thread behält seinen Slot: danach darf die Dialektstimme nicht mehr starten,
        # sonst blockieren die Folge-Züge alle Slots.
        await self.starten()
        freigabe = threading.Event()
        self.addCleanup(freigabe.set)
        self.bs.synthesize = lambda text: (freigabe.wait(10), b"RIFFbs")[1]
        with mock.patch.object(server_module, "TURN_WAIT_BUDGET", 2.0),                 mock.patch.object(server_module, "DIALECT_MIN_REMAINING", 0.5),                 mock.patch.object(server_module, "FALLBACK_RESERVE", 0.5):
            for nr in (1, 2, 3):
                event, gesehen = await self.turn(nr=nr, dialect="bs", dialectVoice=True)
                self.assertEqual(event["type"], "turn.complete", nr)
                self.assertIn("assistant.audio", gesehen)
        self.assertEqual(self.hd.texte, ["Hochdeutsch"] * 3)

    async def test_knappe_restzeit_rueckfall(self):
        await self.starten()
        with mock.patch.object(server_module, "DIALECT_MIN_REMAINING", 10_000):
            event, _ = await self.turn(dialect="bs", dialectVoice=True)
        self.assertEqual(event["type"], "turn.complete")
        self.assertEqual(self.gesprochen(), ([], ["Hochdeutsch"]))

    async def test_health_nennt_dialektstimmen(self):
        await self.starten(stimmen={"bs": self.Stimme("bs")})
        r = await self.client.get("/voice/health")
        self.assertEqual((await r.json())["dialectVoices"], ["bs"])

    async def test_demo_ohne_core_meldet_keine_dialektstimme(self):
        app = create_app(asr=FakeASR(), dialect_tts={"bs": self.Stimme("bs")})
        client = TestClient(TestServer(app))
        await client.start_server()
        try:
            self.assertEqual((await (await client.get("/voice/health")).json())["dialectVoices"], [])
        finally:
            await client.close()


class DialektHerkunftTest(unittest.IsolatedAsyncioTestCase):
    async def test_herkunft_geht_an_den_client(self):
        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            return {"typ": "antwort", "text": "HD", "quellen": [], "text_dialekt": "BS", "dialekt": dialekt,
                    "dialekt_quelle": "geprueft"}

        app = create_app(asr=FakeASR(), answer=fake_answer, source_loader=lambda s: [])
        client = TestClient(TestServer(app))
        await client.start_server()
        ws = await client.ws_connect("/voice/ws")
        await ws.send_json({"type": "text.query", "turn": 1, "text": "Frage", "dialect": "bs"})
        while True:
            event = (await ws.receive_json(timeout=5))["event"]
            if event["type"] == "assistant.text":
                break
        self.assertEqual(event["dialectSource"], "reviewed")
        await ws.close()
        await client.close()


class RechenwegTest(unittest.TestCase):
    ERGEBNIS = {"rechnung": 1200.0, "franchise": 2500.0, "franchise_bereits": 0.0, "selbstbehalt_bereits": 0.0,
                "kind": False, "anteil_franchise": 1200.0, "rest_nach_franchise": 0.0, "anteil_selbstbehalt": 0.0,
                "selbstbehalt_gedeckelt": False, "anteil_person": 1200.0, "anteil_versicherung": 0.0,
                "franchise_offen_danach": 1300.0, "selbstbehalt_offen_danach": 700.0}

    def test_musterrechnung(self):
        from voice.server import calculation_event

        c = calculation_event(self.ERGEBNIS)
        self.assertEqual((c["bill"], c["youPay"], c["insurerPays"], c["deductibleLeft"], c["coPayCap"]),
                         (1200.0, 1200.0, 0.0, 1300.0, 700.0))

    def test_unvollstaendig_oder_widerspruechlich(self):
        from voice.server import calculation_event

        self.assertIsNone(calculation_event(None))
        self.assertIsNone(calculation_event({k: v for k, v in self.ERGEBNIS.items() if k != "anteil_person"}))
        self.assertIsNone(calculation_event({**self.ERGEBNIS, "anteil_versicherung": 5.0}))
        self.assertIsNone(calculation_event({**self.ERGEBNIS, "rechnung": "1200"}))


class ApertusAuslastungTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from aiohttp.test_utils import TestClient, TestServer

        from voice.server import create_app

        class Monitor:
            def __init__(self):
                self.proben = []

            def auslastung(self):
                return {"fenster_s": 300, "stufe": "langsam",
                        "modelle": {"8B": {"stufe": "normal", "letzte": [{"alter_s": 5, "s": 0.5, "ok": True}]}}}

            def messprobe(self, modell):
                self.proben.append(modell)

            def router_modell(self):
                return "Apertus-8B"

            def modellname(self):
                return "Apertus-70B"

        self.monitor = Monitor()
        self.client = TestClient(TestServer(create_app(answer=lambda *a, **k: None, load_monitor=self.monitor)))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()

    async def test_auslastung_und_messprobe_nur_fuer_modelle_ohne_frische_werte(self):
        import asyncio

        daten = await (await self.client.get("/voice/apertus?probe=1")).json()
        self.assertEqual((daten["available"], daten["stufe"]), (True, "langsam"))
        await (await self.client.get("/voice/apertus?probe=1")).json()  # zweiter Abruf: keine weitere Probe
        await asyncio.sleep(0.05)
        self.assertEqual(self.monitor.proben, ["Apertus-70B"])

    async def test_ohne_probe_parameter_keine_messprobe(self):
        import asyncio

        for url in ("/voice/apertus", "/voice/apertus?probe=0", "/voice/apertus?probe=true"):
            self.assertTrue((await (await self.client.get(url)).json())["available"])
        await asyncio.sleep(0.05)
        self.assertEqual(self.monitor.proben, [])

    async def test_keine_messprobe_waehrend_ein_gespraech_laeuft(self):
        import asyncio
        import threading

        freigabe = threading.Event()
        self.addCleanup(freigabe.set)
        gestartet = threading.Event()

        def langsam(*a, **k):
            gestartet.set()
            freigabe.wait(5)
            return {"text": "x"}

        from aiohttp.test_utils import TestClient, TestServer

        from voice.server import create_app

        async with TestClient(TestServer(create_app(answer=langsam, load_monitor=self.monitor))) as client:
            ws = await client.ws_connect("/voice/ws")
            await ws.send_json({"type": "text.query", "turn": 1, "text": "Frage"})
            for _ in range(100):
                if gestartet.is_set():
                    break
                await asyncio.sleep(0.02)
            self.assertTrue(gestartet.is_set())
            await (await client.get("/voice/apertus?probe=1")).json()
            await asyncio.sleep(0.05)
            self.assertEqual(self.monitor.proben, [])
            freigabe.set()
            await ws.close()

    async def test_ohne_core_nicht_verfuegbar(self):
        from aiohttp.test_utils import TestClient, TestServer

        from voice.server import create_app

        async with TestClient(TestServer(create_app())) as client:
            self.assertEqual(await (await client.get("/voice/apertus")).json(), {"available": False})


class SprachStimmeTest(unittest.IsolatedAsyncioTestCase):
    """OmniVoice: Stimme pro Sprache, Satz für Satz; fällt sie aus, bleibt der Text."""

    class Satzstimme:
        def __init__(self, name, kaputt=False):
            self.name, self.kaputt, self.texte = name, kaputt, []

        def saetze(self, text):
            return text.split(" | ")

        def synthesize(self, text):
            if self.kaputt:
                raise RuntimeError("Worker beendet")
            self.texte.append(text)
            return b"RIFF" + self.name.encode()

    async def start(self, sprache, language_tts, antwort="Erster Satz. | Zweiter Satz."):
        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            return {"typ": "antwort", "text": antwort, "quellen": [], "sprache": sprache}

        asr = FakeASR()
        asr.sprache = sprache
        self.hd = DialektStimmeTest.Stimme("hd")
        app = create_app(asr=asr, tts=self.hd, answer=fake_answer, source_loader=lambda s: [],
                         language_tts=language_tts)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()
        self.ws = await self.client.ws_connect("/voice/ws")
        await self.ws.send_json({"type": "audio.start", "turn": 1, "mimeType": "audio/webm", "speak": True})
        await self.ws.send_bytes(b"\x00")
        await self.ws.send_json({"type": "audio.end", "turn": 1})
        events = []
        while True:
            event = (await self.ws.receive_json(timeout=5))["event"]
            events.append(event)
            if event["type"] in {"turn.complete", "conversation.error"}:
                return events

    async def asyncTearDown(self):
        await self.ws.close()
        await self.client.close()

    async def test_satz_fuer_satz(self):
        de = self.Satzstimme("de")
        events = await self.start("de", {"de": de})
        audio = [e for e in events if e["type"] == "assistant.audio"]
        self.assertEqual((de.texte, len(audio), self.hd.texte), (["Erster Satz.", "Zweiter Satz."], 2, []))
        self.assertEqual(events[-1]["type"], "turn.complete")

    async def test_franzoesisch_wird_vorgelesen(self):
        fr = self.Satzstimme("fr")
        await self.start("fr", {"fr": fr}, antwort="Première phrase.")
        self.assertEqual((fr.texte, self.hd.texte), (["Première phrase."], []))

    async def test_ohne_sprachstimme_bleibt_thorsten(self):
        await self.start("de", {"fr": self.Satzstimme("fr")}, antwort="Hochdeutsch")
        self.assertEqual(self.hd.texte, ["Hochdeutsch"])

    async def test_ausfall_ohne_fehler_fuer_die_person(self):
        events = await self.start("de", {"de": self.Satzstimme("de", kaputt=True)})
        typen = [e["type"] for e in events]
        self.assertIn("assistant.text", typen)
        self.assertNotIn("conversation.error", typen)
        self.assertEqual(typen[-1], "turn.complete")

    async def test_ausfall_im_ersten_satz_faellt_auf_piper_zurueck(self):
        events = await self.start("de", {"de": self.Satzstimme("de", kaputt=True)})
        audio = [e for e in events if e["type"] == "assistant.audio"]
        self.assertEqual((self.hd.texte, len(audio)), (["Erster Satz.", "Zweiter Satz."], 2))
        self.assertEqual(events[-1]["type"], "turn.complete")

    async def test_ausfall_mitten_in_der_antwort_restliche_saetze_mit_piper(self):
        class Bricht(self.Satzstimme):
            def synthesize(self, text):
                if self.texte:
                    raise RuntimeError("Worker beendet")
                return super().synthesize(text)

        de = Bricht("de")
        await self.start("de", {"de": de}, antwort="Eins. | Zwei. | Drei.")
        self.assertEqual((de.texte, self.hd.texte), (["Eins."], ["Zwei.", "Drei."]))

    async def test_beliebiger_fehler_der_stimme_wird_abgefangen(self):
        import json

        class Wirft(self.Satzstimme):
            def synthesize(self, text):
                raise json.JSONDecodeError("kaputt", "", 0)

        events = await self.start("de", {"de": Wirft("de")})
        self.assertNotIn("conversation.error", [e["type"] for e in events])
        self.assertEqual(len(self.hd.texte), 2)

    async def test_franzoesisch_ausfall_bleibt_text(self):
        events = await self.start("fr", {"fr": self.Satzstimme("fr", kaputt=True)}, antwort="Une phrase.")
        typen = [e["type"] for e in events]
        self.assertEqual((self.hd.texte, "assistant.audio" in typen, typen[-1]), ([], False, "turn.complete"))

    async def test_ausgefallene_stimme_wird_uebersprungen(self):
        de = self.Satzstimme("de")
        de.ausgefallen = True
        await self.start("de", {"de": de})
        self.assertEqual((de.texte, self.hd.texte), ([], ["Erster Satz. | Zweiter Satz."]))


class OmniStartTest(unittest.TestCase):
    def test_ohne_omnivoice_keine_stimmen(self):
        self.assertEqual(server_module.language_voices(None, 8), {})

    def test_startfehler_fuehrt_zu_start_ohne_omnivoice(self):
        for fehler in (RuntimeError("x"), OSError("x"), KeyError("sprachen")):
            with self.subTest(fehler=type(fehler).__name__), mock.patch("voice.omni_tts.omnivoice_stimmen", side_effect=fehler):
                self.assertEqual(server_module.language_voices("python", 8), {})


class GetipptesEnglischTest(unittest.IsolatedAsyncioTestCase):
    """Getipptes Englisch wird wie gesprochenes abgelehnt (Jury-Test: kam sonst auf Deutsch zurück)."""

    async def frage(self, text, answer=True):
        self.fragen = []

        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            self.fragen.append(text)
            return {"typ": "antwort", "text": "Antwort", "quellen": []}

        app = create_app(asr=FakeASR(), answer=fake_answer if answer else None, source_loader=lambda s: [])
        client = TestClient(TestServer(app))
        await client.start_server()
        try:
            ws = await client.ws_connect("/voice/ws")
            await ws.send_json({"type": "text.query", "turn": 1, "text": text})
            while True:
                event = (await ws.receive_json(timeout=5))["event"]
                if event["type"] in {"assistant.text", "conversation.error"}:
                    await ws.close()
                    return event
        finally:
            await client.close()

    async def test_englisch_wird_freundlich_abgelehnt(self):
        event = await self.frage("My deductible is 300 francs and the bill is 1000 francs. What do I pay?")
        self.assertEqual(event["type"], "conversation.error")
        self.assertTrue(event["recoverable"])
        self.assertEqual(event["message"], server_module.ENGLISCH_GETIPPT)
        self.assertEqual(self.fragen, [])

    async def test_deutsch_franzoesisch_mundart_gehen_durch(self):
        for text in ("Meine Franchise ist 300 Franken, die Rechnung 1000 Franken. Was zahle ich?",
                     "Ma franchise est de 300 francs et ma facture de 1000 francs. Combien dois-je payer ?",
                     "I ha my Rächnig übercho, was muess i zahle?"):
            with self.subTest(text=text):
                self.assertEqual((await self.frage(text))["type"], "assistant.text")

    async def test_ohne_erkennung_im_core_laeuft_es_wie_bisher(self):
        with mock.patch.object(server_module, "englisch_erkennung", return_value=None):
            event = await self.frage("My deductible is 300 francs and the bill is 1000 francs. What do I pay?")
        self.assertEqual(event["type"], "assistant.text")


class PortBelegtTest(unittest.TestCase):
    def starte(self, fehler):
        argv = ["voice.server", "--demo", "--port", "8765"]
        with mock.patch("sys.argv", argv), mock.patch.object(server_module.web, "run_app", side_effect=fehler):
            server_module.main()

    def test_belegter_port_gibt_klare_meldung_ohne_traceback(self):
        import errno

        for nummer in (errno.EADDRINUSE, 10048):
            with self.subTest(errno=nummer), self.assertRaises(SystemExit) as beendet:
                self.starte(OSError(nummer, "address already in use"))
            self.assertIn("Port 8765 ist belegt", str(beendet.exception.code))
            self.assertIn("--port 8766", str(beendet.exception.code))

    def test_andere_netzfehler_bleiben_sichtbar(self):
        import errno

        with self.assertRaises(OSError):
            self.starte(OSError(errno.EADDRNOTAVAIL, "cannot assign requested address"))


if __name__ == "__main__":
    unittest.main()
