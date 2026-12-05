import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from voice.asr import WhisperASR


class Modell:
    def __init__(self, probs, text="Welche Franchise habe ich?"):
        self.probs, self.text, self.aufruf = probs, text, None

    def detect_language(self, audio, vad_filter):
        return self.probs[0][0], self.probs[0][1], self.probs

    def transcribe(self, audio, **kw):
        self.aufruf = kw
        return ([SimpleNamespace(text=self.text)] if self.text else []), None


def erkenne(modell):
    asr = WhisperASR.__new__(WhisperASR)
    asr.model, asr.lock = modell, threading.Lock()
    with patch("faster_whisper.audio.decode_audio", return_value=[0.0]):
        return asr.transcribe_bytes(b"x")


class Sprachwahl(unittest.TestCase):
    def test_kurze_mundart_wird_nicht_als_fremdsprache_abgelehnt(self):
        modell = Modell([("ar", 0.67), ("de", 0.2), ("fr", 0.01), ("it", 0.01)])
        self.assertEqual(erkenne(modell)["sprache"], "de")
        self.assertEqual(modell.aufruf["language"], "de")

    def test_franzoesisch_bleibt_franzoesisch(self):
        self.assertEqual(erkenne(Modell([("fr", 0.9), ("de", 0.05), ("it", 0.01)]))["sprache"], "fr")

    def test_eindeutiges_englisch_wird_abgelehnt(self):
        with self.assertRaises(ValueError):
            erkenne(Modell([("en", 0.97), ("de", 0.01), ("fr", 0.01), ("it", 0.01)]))

    def test_unsicheres_englisch_bleibt_deutsch(self):
        modell = Modell([("en", 0.5), ("de", 0.4), ("fr", 0.05), ("it", 0.05)])
        self.assertEqual(erkenne(modell)["sprache"], "de")

    def test_stille_bleibt_ein_fehler(self):
        with self.assertRaises(ValueError):
            erkenne(Modell([("de", 0.5), ("fr", 0.1), ("it", 0.1)], text=""))

    def test_unlesbares_audio_wird_verstaendlicher_fehler(self):
        # z. B. iOS-Simulator ohne Mikrofonsignal: MP4 nur mit ftyp-Header
        # (28 Bytes) -> PyAV InvalidDataError darf nicht roh zum Client.
        def kaputt(audio, sampling_rate):
            raise ValueError("[Errno 1094995529] Invalid data found")

        asr = WhisperASR.__new__(WhisperASR)
        asr.model = Modell([("de", 0.9), ("fr", 0.05), ("it", 0.01)])
        asr.lock = threading.Lock()
        with patch("faster_whisper.audio.decode_audio", side_effect=kaputt):
            with self.assertRaises(ValueError) as ctx:
                asr.transcribe_bytes(b"x" * 28)
        self.assertIn("konnte nicht gelesen werden", str(ctx.exception))
        self.assertNotIn("Errno", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
