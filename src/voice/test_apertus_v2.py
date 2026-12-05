"""Tests für Apertus CSS V2: Client, Prüfungen, Einbindung in den Sprachserver, Rechner.

MOCK: MockV2 unten ist ein lokaler Testserver mit festen, erfundenen Antworten. Er prüft
nur, dass Client und Orchestrierung richtig mit den Endpunkten umgehen. Er sagt nichts
über die Qualität des echten Modells aus und wird nirgends ausserhalb dieser Tests benutzt.

Aufruf (aus src/): python -m unittest voice.test_apertus_v2
"""

import asyncio
import socket
import unittest
import unittest.mock

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

from core.rechnung import berechne
from voice import v2_pipeline as pipe
from voice.apertus_v2 import ApertusV2, V2Fehler, label_zu_code, pruefe_url
from voice import server as server_module
from voice.server import create_app

WAV = b"RIFF\x24\x00\x00\x00WAVEfmt " + b"\x00" * 32


def freier_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class MockV2:
    """MOCK, nur für Tests: feste Antworten im Format des Clariden-Servers."""

    def __init__(self):
        self.dialect_label = "basel"
        self.normalized = "Meine Franchise ist 300 Franken und die Rechnung 650 Franken. Was zahle ich?"
        self.translations = {}
        self.calls = []
        self.headers = []
        self.delay = 0.0
        self.status = 200
        self.active = 0
        self.max_active = 0
        self.received = 0

    def reply(self, text):
        return web.json_response({"text": text, "latency_seconds": 0.01, "generated_tokens": 3, "hit_token_limit": False})

    async def generate(self, request):
        self.received += 1
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        try:
            self.headers.append(request.headers.get("Authorization"))
            await asyncio.sleep(self.delay)
            if self.status != 200:
                return web.json_response({"detail": "x"}, status=self.status)
            path = request.path
            if path in {"/dialect", "/normalize", "/transcribe"}:
                form = await request.post()
                upload = form.get("file")
                self.calls.append((path, upload.file.read()[:4] if upload is not None else None))
                return self.reply({"/dialect": self.dialect_label, "/normalize": self.normalized,
                                   "/transcribe": "transkript"}[path])
            body = await request.json()
            self.calls.append((path, body))
            if path == "/translate":
                return self.reply(self.translations.get(body["dialect"], body["text"]))
            return self.reply("Antwort")
        finally:
            self.active -= 1

    def app(self):
        async def health(_request):
            return web.json_response({"status": "ok"})

        async def model(_request):
            return web.json_response({"model": "JJukic22/Apertus-CSS-8B-V2"})

        app = web.Application()
        app.router.add_get("/health", health)
        app.router.add_get("/model", model)
        for path in ("/dialect", "/normalize", "/transcribe", "/answer", "/translate"):
            app.router.add_post(path, self.generate)
        return app


class V2Case(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.mock = MockV2()
        self.v2_server = TestServer(self.mock.app(), host="127.0.0.1")
        await self.v2_server.start_server()
        self.v2 = ApertusV2(f"http://127.0.0.1:{self.v2_server.port}", timeout=2)

    async def asyncTearDown(self):
        await self.v2.close()
        await self.v2_server.close()


class ClientTest(V2Case):
    async def test_health_and_model(self):
        await self.v2.health()
        await self.v2.model()
        self.assertEqual(self.v2.status.als_dict()["reachable"], True)
        self.assertEqual(self.v2.status.modell, "JJukic22/Apertus-CSS-8B-V2")

    async def test_audio_is_multipart_file(self):
        result = await self.v2.dialect(WAV)
        self.assertEqual(result.text, "basel")
        self.assertEqual(self.mock.calls[-1], ("/dialect", b"RIFF"))
        self.assertGreaterEqual(result.roundtrip_seconds, 0)
        self.assertEqual(result.generated_tokens, 3)

    async def test_translate_sends_trained_label(self):
        await self.v2.translate("Hallo.", "zh")
        self.assertEqual(self.mock.calls[-1], ("/translate", {"text": "Hallo.", "dialect": "zuerich"}))

    async def test_answer_payload(self):
        await self.v2.answer("Frage", "Kontext")
        self.assertEqual(self.mock.calls[-1], ("/answer", {"question": "Frage", "context": "Kontext"}))

    async def test_untrained_dialect_rejected_locally(self):
        for code in ("vs", "lu"):
            with self.assertRaises(V2Fehler) as ctx:
                await self.v2.translate("Hallo.", code)
            self.assertEqual(ctx.exception.art, "eingabe")
        self.assertEqual(self.mock.calls, [])

    async def test_non_wav_and_large_audio_rejected(self):
        with self.assertRaises(V2Fehler):
            await self.v2.normalize(b"\x1aE\xdf\xa3webm")
        with self.assertRaises(V2Fehler):
            await self.v2.normalize(b"RIFF\x00\x00\x00\x00WAVE" + b"\x00" * 15_000_000)
        self.assertEqual(self.mock.calls, [])

    async def test_bearer_token_sent_but_not_shown(self):
        v2 = ApertusV2(self.v2.base_url, token="geheim123")
        try:
            await v2.translate("Hallo.", "bs")
        finally:
            await v2.close()
        self.assertEqual(self.mock.headers[-1], "Bearer geheim123")
        self.assertNotIn("geheim123", repr(v2))

    async def test_http_error(self):
        self.mock.status = 500
        with self.assertRaises(V2Fehler) as ctx:
            await self.v2.normalize(WAV)
        self.assertEqual(ctx.exception.art, "http")

    async def test_timeout_is_not_retried(self):
        self.mock.delay = 0.5
        v2 = ApertusV2(self.v2.base_url, timeout=0.2)
        try:
            with self.assertRaises(V2Fehler) as ctx:
                await v2.normalize(WAV)
        finally:
            await v2.close()
        self.assertEqual(ctx.exception.art, "timeout")
        await asyncio.sleep(0.4)
        self.assertEqual(self.mock.received, 1)

    async def test_requests_are_serial(self):
        self.mock.delay = 0.05
        await asyncio.gather(*(self.v2.translate("Hallo.", "bs") for _ in range(4)))
        self.assertEqual(self.mock.max_active, 1)

    async def test_unreachable_server(self):
        v2 = ApertusV2(f"http://127.0.0.1:{freier_port()}", timeout=1)
        try:
            with self.assertRaises(V2Fehler) as ctx:
                await v2.dialect(WAV)
            with self.assertRaises(V2Fehler):
                await v2.health()
        finally:
            await v2.close()
        self.assertEqual(ctx.exception.art, "nicht_erreichbar")
        self.assertFalse(v2.status.als_dict()["reachable"])


class HelpersTest(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(label_zu_code("basel"), ("bs", True))
        self.assertEqual(label_zu_code(" Zuerich.\n"), ("zh", True))
        self.assertEqual(label_zu_code("de"), (None, True))
        # Nicht trainiert: gilt als nicht erkannt, nie als Wallis oder Innerschweiz.
        self.assertEqual(label_zu_code("wallis"), (None, False))
        self.assertEqual(label_zu_code("Das klingt nach Basel"), (None, False))

    def test_url_rules(self):
        self.assertEqual(pruefe_url("http://127.0.0.1:18800/"), "http://127.0.0.1:18800")
        for bad in ("http://example.org:8000", "ftp://127.0.0.1", "http://u:p@127.0.0.1:1"):
            with self.assertRaises(ValueError):
                pruefe_url(bad)

    def test_amount_conflict(self):
        self.assertEqual(pipe.betragskonflikt("Meine Franchise ist 300 Franken, die Rechnung 650 Franken.",
                                              "Meine Franchise ist 1300 Franken, die Rechnung 650 Franken."),
                         (["300"], ["1300"]))
        # V2 erfindet daneben Inhalt: keine Rückfrage, Whisper gilt (Live-Test, Aufnahme 09).
        self.assertIsNone(pipe.betragskonflikt(
            "Wenn ich eine Rechnung über 1000 Fr. habe und meine Franchise 300 Fr. ist, was zahle ich zuerst?",
            "Wenn ich eine Verrechnung oder die Pflegefranken habe und meine Franchise zu 100 Franken ist, kann das Zahnarzt zuerst 100 Franken nehmen?"))
        self.assertIsNone(pipe.betragskonflikt("Franchise 1'000", "Franchise 1000"))
        self.assertIsNone(pipe.betragskonflikt("Was ist die Franchise?", "Was ist die Franchise?"))

    def test_numbers_are_not_merged(self):
        # Review: Satzpunkt und Leerzeichen trennen Zahlen.
        self.assertEqual(pipe.zahlen("Franchise 300. 650 Franken"), {"300", "650"})
        self.assertEqual(pipe.zahlen("Rechnung 1'000 Franken, Franchise 2’500"), {"1000", "2500"})
        self.assertEqual(pipe.zahlen("10 % von 350"), {"10", "350"})

    def test_dialect_check_keeps_numbers(self):
        text = "Sie bezahlen 450 Franken. Die Versicherung bezahlt 450 Franken."
        self.assertIsNone(pipe.dialektfassung_pruefen(text, "Si zahled 450 Franke. D Versicherig zahlt 450 Franke."))
        self.assertEqual(pipe.dialektfassung_pruefen(text, "Si zahled 540 Franke. D Versicherig zahlt 450 Franke."),
                         "Zahlen geändert")
        self.assertEqual(pipe.dialektfassung_pruefen("Ihre Franchise ist 300 Franken.", "Ihri Franchise isch 300 Franke."), None)
        self.assertEqual(pipe.dialektfassung_pruefen("Ihre Franchise ist 300 Franken.", "Ihre Fraschiise isch 300 Franke."),
                         "Fachbegriff fehlt")

    def test_normalization_only_fixes_small_errors(self):
        # Fälle aus dem Live-Test gegen Clariden (5.12.2026): alle müssen bei Whisper bleiben.
        whisper = "Meine Franschüsse beträgt 300 Franken. Ich habe eine Arztrechnung über 650 Franken. Wie viel muss ich selber bezahlen?"
        self.assertIn("franchise", pipe.normalisierung_pruefen(whisper, whisper.replace("Franschüsse", "Versicherung")))
        self.assertIsNone(pipe.normalisierung_pruefen(whisper, whisper.replace("Franschüsse", "Franchise")))
        self.assertEqual(pipe.normalisierung_pruefen(
            "Meine Franchise habe ich ja schon erreicht. Jetzt habe ich noch einmal eine Rechnung vor Arztpraxis bekommen.",
            "Meine Franchise habe ich im Jahr vorweg. Jetzt habe ich eine neue unfallrechtliche Franchise bekommen. Rechnung."),
            "neuer Begriff: unfall")
        self.assertEqual(pipe.normalisierung_pruefen(
            "Können Sie mir bitte einfach erklären, was der Unterschied zwischen Franschisen und Selbstbehalt ist?",
            "Ich will da wirklich das Jahrgangszeugnis haben. Können Sie mir einfach erklären, was Franchise und Selbstbehalt ist?"),
            "zu viel umgeschrieben")

    def test_spelled_numbers_match_digits(self):
        text = "Vom Rest zahlen Sie zehn Prozent Selbstbehalt, das sind 35 Franken."
        self.assertIsNone(pipe.dialektfassung_pruefen(text, "Vom Rescht zahle Si 10 Prozänt Selbstbehalt, das sin 35 Franke."))
        self.assertIsNone(pipe.dialektfassung_pruefen(text, "Vom Rest zahled Si zeh Prozänt Selbstbehalt, das sind 35 Franke."))
        self.assertEqual(pipe.dialektfassung_pruefen(text, "Vom Rescht zahle Si 20 Prozänt Selbstbehalt, das sin 35 Franke."),
                         "Zahlen geändert")

    def test_protected_audio_stays_local(self):
        self.assertTrue(pipe.audio_bleibt_lokal("Meine Versichertennummer ist 756.1234.5678.97"))
        # Review: Name und Adresse bleiben lokal.
        self.assertTrue(pipe.audio_bleibt_lokal("Ich heisse Hans Müller, wohne an der Steinenstrasse 5 in Basel"))
        self.assertTrue(pipe.audio_bleibt_lokal("Ich bin am 3. Mai 1980 geboren"))
        self.assertFalse(pipe.audio_bleibt_lokal("Was ist eine Franchise?"))


class CalculatorTest(unittest.TestCase):
    """Beispiele aus dem Auftrag; gerechnet wird in core.rechnung (ganze Rappen, keine Gleitkomma-Summen)."""

    def test_example_1(self):
        e = berechne(900, 1000, franchise_bereits=600)
        self.assertEqual((e.anteil_franchise, e.anteil_selbstbehalt, e.anteil_person, e.anteil_versicherung),
                         (400, 50, 450, 450))
        self.assertEqual(e.franchise_offen_danach, 0)

    def test_example_2(self):
        e = berechne(650, 300)
        self.assertEqual((e.anteil_franchise, e.anteil_selbstbehalt, e.anteil_person, e.anteil_versicherung),
                         (300, 35, 335, 315))

    def test_rappen_exact(self):
        e = berechne("100.10", 0)
        self.assertEqual((e.anteil_selbstbehalt, e.anteil_versicherung), (10.01, 90.09))
        self.assertEqual(round(e.anteil_person + e.anteil_versicherung, 2), 100.10)


class FakeASR:
    def __init__(self):
        self.text = "Meine Franschise ist 300 Franken und die Rechnung 650 Franken. Was zahle ich?"
        self.sprache = "de"

    def transcribe_bytes(self, audio):
        return {"text": self.text, "sprache": self.sprache}


class ServerTest(V2Case):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        self.calls = []
        self.answer_text = "Sie bezahlen 335 Franken. Die Versicherung bezahlt 315 Franken."

        def fake_answer(text, verlauf, sprache=None, dialekt=None):
            self.calls.append({"text": text, "dialekt": dialekt})
            result = {"typ": "antwort", "text": self.answer_text, "quellen": []}
            if dialekt:
                result.update({"text_dialekt": "Core-Dialäkt.", "dialekt": dialekt, "dialekt_quelle": "apertus"})
            return result

        self.asr = FakeASR()
        app = create_app(asr=self.asr, answer=fake_answer, source_loader=lambda s: [],
                         to_wav=lambda audio: WAV, v2=self.v2, hear_with_v2=True)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()
        self.ws = await self.client.ws_connect("/voice/ws")

    async def asyncTearDown(self):
        await self.ws.close()
        await self.client.close()
        await super().asyncTearDown()

    async def turn(self, n, **extra):
        await self.ws.send_json({"type": "audio.start", "turn": n, "mimeType": "audio/webm", **extra})
        await self.ws.send_bytes(b"\x00")
        await self.ws.send_json({"type": "audio.end", "turn": n})
        events = []
        while True:
            event = (await self.ws.receive_json(timeout=5))["event"]
            events.append(event)
            if event["type"] in {"turn.complete", "conversation.error"}:
                return events

    @staticmethod
    def find(events, kind):
        return next(e for e in events if e["type"] == kind)

    async def test_capabilities_report_v2(self):
        await self.ws.send_json({"type": "conversation.start", "language": "de"})
        caps = (await self.ws.receive_json(timeout=5))["event"]["capabilities"]
        self.assertEqual(caps["v2Dialects"], ["ag", "be", "bs", "zh"])
        self.assertTrue(caps["apertusV2"]["configured"])
        health = await (await self.client.get("/voice/health")).json()
        self.assertTrue(health["apertusV2"]["reachable"])

    async def test_auto_uses_detected_dialect(self):
        self.mock.translations["basel"] = "Si zahle 335 Franke. D Versicherig zahlt 315 Franke."
        events = await self.turn(1, dialect="auto")
        final = self.find(events, "transcript.final")
        self.assertEqual(final["detectedDialect"], "bs")
        self.assertEqual(final["questionSource"], "v2")
        self.assertEqual(final["text"], self.mock.normalized)
        self.assertEqual(self.calls[-1], {"text": self.mock.normalized, "dialekt": None})
        text = self.find(events, "assistant.text")
        self.assertEqual((text["dialect"], text["dialectSource"]), ("bs", "v2"))
        self.assertEqual(text["dialectText"], self.mock.translations["basel"])
        self.assertEqual(text["v2"]["status"], "ok")
        self.assertIn("translate", text["v2"]["latency"])
        self.assertIn("latencySeconds", text)

    async def test_manual_choice_wins(self):
        events = await self.turn(1, dialect="zh")
        self.assertEqual(self.mock.calls[-1][1]["dialect"], "zuerich")
        self.assertEqual(self.find(events, "assistant.text")["dialect"], "zh")

    async def test_no_choice_means_standard_german(self):
        events = await self.turn(1)
        self.assertNotIn("/translate", [c[0] for c in self.mock.calls])
        self.assertNotIn("dialectText", self.find(events, "assistant.text"))

    async def test_changed_amount_falls_back_to_standard_german(self):
        self.mock.translations["bern"] = "Dir zahlet 353 Franke. D Versicherig zahlt 315 Franke."
        events = await self.turn(1, dialect="be")
        text = self.find(events, "assistant.text")
        self.assertNotIn("dialectText", text)
        self.assertIn("Zahlen", text["dialectFallback"])
        self.assertEqual(text["text"], self.answer_text)

    async def test_untrained_dialect_uses_core_path(self):
        events = await self.turn(1, dialect="vs")
        self.assertEqual(self.calls[-1]["dialekt"], "vs")
        self.assertNotIn("/translate", [c[0] for c in self.mock.calls])
        self.assertEqual(self.find(events, "assistant.text")["dialectSource"], "apertus")

    async def test_amount_conflict_keeps_whisper(self):
        # V2 erfand im Live-Test Beträge: Bei Abweichung gilt still Whisper, keine Rückfrage.
        self.mock.normalized = "Meine Franchise ist 1300 Franken und die Rechnung 650 Franken. Was zahle ich?"
        events = await self.turn(1)
        self.assertEqual(self.calls[-1]["text"], self.asr.text)
        text = self.find(events, "assistant.text")
        self.assertEqual(text["behavior"], "antwort")
        self.assertIn("Beträge weichen ab", text["v2"]["reason"])

    async def test_protected_question_never_leaves(self):
        self.asr.text = "Chönd Si mini Versichertenummer nachschauen?"
        events = await self.turn(1, dialect="auto")
        self.assertEqual(self.mock.calls, [])
        self.assertEqual(self.find(events, "assistant.text")["v2"]["status"], "skipped")

    async def test_hearing_is_off_by_default(self):
        # Review: Ohne Opt-in geht keine Aufnahme an Clariden, nur die Antwort des Bots zur Umschrift.
        app = create_app(asr=self.asr, answer=lambda *a, **k: {"typ": "antwort", "text": "Sie zahlen 5 Franken.", "quellen": []},
                         source_loader=lambda s: [], to_wav=lambda audio: WAV, v2=self.v2)
        client = TestClient(TestServer(app))
        await client.start_server()
        try:
            ws = await client.ws_connect("/voice/ws")
            await ws.send_json({"type": "audio.start", "turn": 1, "mimeType": "audio/webm", "dialect": "be"})
            await ws.send_bytes(b"\x00")
            await ws.send_json({"type": "audio.end", "turn": 1})
            events = []
            while not events or events[-1]["type"] not in {"turn.complete", "conversation.error"}:
                events.append((await ws.receive_json(timeout=5))["event"])
            await ws.close()
        finally:
            await client.close()
        self.assertEqual([c[0] for c in self.mock.calls], ["/translate"])
        self.assertEqual(self.mock.calls[0][1]["text"], "Sie zahlen 5 Franken.")
        self.assertEqual(self.find(events, "assistant.text")["v2"]["status"], "skipped")

    async def test_unreachable_v2_fails_controlled(self):
        await self.v2_server.close()
        events = await self.turn(1, dialect="auto")
        final = self.find(events, "transcript.final")
        self.assertEqual(final["text"], self.asr.text)  # Whisper gilt
        self.assertEqual(final["questionSource"], "whisper")
        self.assertIsNone(final["normalizedText"])
        text = self.find(events, "assistant.text")
        self.assertEqual(text["v2"]["status"], "unavailable")
        self.assertNotIn("dialectText", text)
        self.assertEqual(events[-1]["type"], "turn.complete")


    async def test_circuit_breaker_pauses_and_recovers(self):
        # Review: Nach einem Timeout überspringt der Server V2, der Core liefert die Dialektfassung,
        # die Anzeige meldet die Pause; nach erfolgreichem /health wird V2 wieder benutzt.
        self.mock.delay = 0.3
        with unittest.mock.patch.object(server_module, "V2_TRANSLATE_BUDGET", 0.1):
            events = await self.turn(1, dialect="be")
        text = self.find(events, "assistant.text")
        self.assertIn("zu langsam", text["dialectFallback"])
        self.assertTrue(text["apertusV2"]["paused"])
        self.mock.delay = 0
        calls_before = len(self.mock.calls)
        events = await self.turn(2, dialect="be")
        self.assertEqual(len(self.mock.calls), calls_before)  # pausiert: kein Aufruf an V2
        self.assertEqual(self.calls[-1]["dialekt"], "be")       # Core-Weg wie ohne V2
        text = self.find(events, "assistant.text")
        self.assertEqual(text["v2"]["status"], "unavailable")
        self.assertEqual(text["dialectText"], "Core-Dialäkt.")
        self.v2.status.pause_bis = 0  # Pause abgelaufen
        await self.turn(3, dialect="be")  # stösst den Health-Check im Hintergrund an
        await asyncio.sleep(0.3)
        self.assertFalse(self.v2.pausiert)
        events = await self.turn(4, dialect="be")
        self.assertEqual(self.mock.calls[-1][0], "/translate")
        self.assertEqual(self.find(events, "assistant.text")["dialectSource"], "v2")


if __name__ == "__main__":
    unittest.main()
