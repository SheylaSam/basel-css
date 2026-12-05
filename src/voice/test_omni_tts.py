import os
import sys
import time
import unittest
from unittest import mock

from voice.omni_tts import saetze, zum_sprechen


class SaetzeTest(unittest.TestCase):
    def test_teilt_an_satzenden(self):
        text = ("Zuerst zahlen Sie 300 Franken selbst, das ist Ihre Franchise. "
                "Vom Rest zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken.")
        self.assertEqual(len(saetze(text)), 2)

    def test_nicht_nach_abkuerzungen(self):
        text = "Das gilt ab der 13. Schwangerschaftswoche, siehe Art. 29 Abs. 2 KVG, z. B. für Kontrollen."
        self.assertEqual(saetze(text), [text])

    def test_kurze_stuecke_haengen_am_naechsten_satz(self):
        self.assertEqual(saetze("Grüezi. Wie kann ich Ihnen bei Ihrer Rechnung helfen?"),
                         ["Grüezi. Wie kann ich Ihnen bei Ihrer Rechnung helfen?"])

    def test_leer(self):
        self.assertEqual(saetze("   "), [])


class ZumSprechenTest(unittest.TestCase):
    def test_franchise_deutsch(self):
        self.assertIn("Fransch-iese", zum_sprechen("Ihre Franchise beträgt CHF 300.", "de"))

    def test_franchise_franzoesisch_bleibt(self):
        self.assertIn("franchise", zum_sprechen("Votre franchise est de CHF 300.", "fr"))

    def test_betrag_und_prozent_franzoesisch(self):
        self.assertEqual(zum_sprechen("CHF 1'200 et 10 %", "fr"), "1200 francs et 10 pour cent")

    def test_rappen_italienisch(self):
        self.assertEqual(zum_sprechen("CHF 54.10", "it"), "54 franchi 10")

    def test_webadresse_italienisch(self):
        self.assertEqual(zum_sprechen("priminfo.admin.ch", "it"), "priminfo punto admin punto ch")

    def test_telefon_ziffernweise(self):
        self.assertEqual(zum_sprechen("0844 277 277", "fr"), "0 8 4 4, 2 7 7, 2 7 7")


class NitsTest(unittest.TestCase):
    def test_quellenmarker_und_markdown_fallen_weg(self):
        text = zum_sprechen("**Wichtig:** Ihre Franchise [Q05] steht unter `Art. 64` [Q12].", "fr")
        for rest in ("*", "`", "[Q05]", "[Q12]"):
            self.assertNotIn(rest, text)
        self.assertNotIn("[Q", zum_sprechen("Das gilt [Q01].", "de"))

    def test_teilt_auch_an_zeilenumbruechen(self):
        text = "Das ist die erste lange Zeile ohne Punkt\nDas ist die zweite lange Zeile ohne Punkt"
        self.assertEqual(saetze(text), text.split("\n"))


# Fake-Worker: spricht das Protokoll von omni_worker.py, ohne Modell.
FAKE = r'''
import base64, io, json, os, sys, time, wave
MODUS = {modus!r}
def wav(frames):
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b"\x01\x00" * frames)
    return base64.b64encode(b.getvalue()).decode()
def say(o):
    sys.stdout.write(json.dumps(o) + "\n"); sys.stdout.flush()
if MODUS == "start_haengt":
    time.sleep(60)
if MODUS == "start_stirbt":
    sys.exit(3)
if MODUS == "nicht_bereit":
    say({{"bereit": False}}); time.sleep(60)
say({{"bereit": True, "sprachen": ["LLM_API_KEY" if "LLM_API_KEY" in os.environ else "de"]}})
for zeile in sys.stdin:
    if MODUS == "haengt": time.sleep(60)
    elif MODUS == "stirbt": sys.exit(4)
    elif MODUS == "kein_json": sys.stdout.write("kein json\n"); sys.stdout.flush()
    elif MODUS == "ausgelastet": say({{"ok": False, "fehler": "ausgelastet"}})
    elif MODUS == "base64_muell": say({{"ok": True, "wav": "@@@@"}})
    elif MODUS == "leer": say({{"ok": True, "wav": wav(0)}})
    else: say({{"ok": True, "wav": wav(100)}})
'''


class WorkerTest(unittest.TestCase):
    def worker(self, modus, **optionen):
        import os
        import tempfile
        from pathlib import Path

        from voice.omni_tts import OmniVoiceWorker
        ordner = tempfile.mkdtemp()
        skript = Path(ordner) / "fake_worker.py"
        skript.write_text(FAKE.format(modus=modus), encoding="utf-8")
        optionen.setdefault("lese_timeout", 1)
        optionen.setdefault("start_timeout", 2)
        worker = OmniVoiceWorker(sys.executable, stimmen=Path(ordner), skript=skript, **optionen)
        self.addCleanup(worker.close)
        return worker

    def test_normalfall(self):
        worker = self.worker("ok")
        self.assertTrue(worker.synthesize("Hallo.", "de").startswith(b"RIFF"))
        self.assertFalse(worker.ausgefallen)

    def test_haenger_wird_nach_timeout_beendet(self):
        worker = self.worker("haengt", lese_timeout=0.5)
        beginn = time.monotonic()
        with self.assertRaises(RuntimeError):
            worker.synthesize("Hallo.", "de")
        self.assertLess(time.monotonic() - beginn, 5)
        self.assertTrue(worker.ausgefallen)
        self.assertIsNotNone(worker.prozess.poll())
        with self.assertRaises(RuntimeError):  # danach sofort, ohne zu warten
            worker.synthesize("Nochmal.", "de")

    def test_fehlerarten_werden_zu_runtime_error_und_markieren_ausfall(self):
        for modus in ("stirbt", "kein_json", "ausgelastet", "base64_muell", "leer"):
            with self.subTest(modus=modus):
                worker = self.worker(modus)
                with self.assertRaises(RuntimeError):
                    worker.synthesize("Hallo.", "de")
                self.assertTrue(worker.ausgefallen)

    def test_start_scheitert_und_prozess_wird_beendet(self):
        from voice.omni_tts import OmniVoiceWorker
        for modus in ("start_stirbt", "start_haengt", "nicht_bereit"):
            with self.subTest(modus=modus):
                with self.assertRaises(RuntimeError):
                    self.worker(modus)

    def test_worker_sieht_keine_geheimnisse(self):
        with mock.patch.dict(os.environ, {"LLM_API_KEY": "geheim"}):
            worker = self.worker("ok")
        self.assertEqual(worker.sprachen, ["de"])

    def test_close_beendet_prozess(self):
        worker = self.worker("ok")
        worker.close()
        self.assertIsNotNone(worker.prozess.poll())


if __name__ == "__main__":
    unittest.main()
