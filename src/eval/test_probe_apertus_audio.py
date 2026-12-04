"""Selbsttests für probe_apertus_audio.py. Aufruf aus dem Repo-Root:

    python3.12 src/eval/test_probe_apertus_audio.py

Nur Standardbibliothek, ohne Netz.
"""

import base64
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import probe_apertus_audio as probe

ROOT = Path(__file__).resolve().parents[2]
FAELLE = {f["nr"]: f for f in probe.lade_faelle()}


def aufruf(nr, text, **mehr):
    return {"modell": "swiss-ai/Apertus-v1.5-70B", "variante": "woertlich", "lauf": 1, "nr": nr,
            "status": 200, "text": text, "sekunden": 2.0, "audio_tokens": 500, "http_aufrufe": 1, **mehr}


# Zwei Fälle, ein Modell, Variante «woertlich»: Fall 1 trifft 3 von 3, Fall 2 keinen der 4 Schlüssel.
ROHDATEN_BEISPIEL = {
    "datum": "04.12.2026 21:00",
    "endpunkt": "https://beispiel.invalid/v1",
    "modell": "swiss-ai/Apertus-v1.5-70B",
    "router_modell": "swiss-ai/Apertus-v1.5-8B",
    "laeufe": 1,
    "aufrufe": [aufruf("1", FAELLE["1"]["frage_de"]), aufruf("2", "Ich habe eine Frage.", sekunden=4.0)],
}


def profil_aufruf(fall):
    """Profil-Antwort, die in allen Punkten stimmt."""
    text = json.dumps({"a_frage": fall.get("frage_original", fall["frage_de"]),
                       "b_sprache": fall["sprache"][:2],
                       "c_dialekt": probe.DIALEKT_ETIKETT.get(fall["dialekt"], "none"),
                       "d_sicherheit": "hoch"}, ensure_ascii=False)
    return aufruf(fall["nr"], text, variante="profil")


class FalscheAntwort:
    """Antwort des gefälschten Openers: wiederholt den Schlüssel im Text, wie es manche Gateways tun."""

    def __init__(self, schluessel):
        self.status = 200
        self._text = json.dumps({"choices": [{"message": {"content": f"Schlüssel {schluessel}"}}],
                                 "usage": {"prompt_tokens_details": {"multimodal_tokens": {"audio": 694}}}})

    def read(self):
        return self._text.encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class ProbeApertusAudio(unittest.TestCase):
    def test_audio_teil_ist_input_audio_wav(self):
        teil = probe.audio_teil(ROOT / "data/08_wallis_frage08.wav")
        self.assertEqual(teil["type"], "input_audio")
        self.assertEqual(teil["input_audio"]["format"], "wav")
        self.assertTrue(base64.b64decode(teil["input_audio"]["data"]).startswith(b"RIFF"))

    def test_dialekt_etikett(self):
        self.assertTrue(probe.dialekt_richtig({"dialekt": "Wallis"}, "wallis"))
        self.assertFalse(probe.dialekt_richtig({"dialekt": "Wallis"}, "bern"))
        self.assertFalse(probe.dialekt_richtig({"dialekt": "Bern"}, "none"))

    def test_referenz_trifft_alle_schluessel(self):
        fall = next(f for f in probe.lade_faelle() if f["nr"] == "1")
        z = probe.werte_aus(fall, fall["frage_de"])
        self.assertEqual((z["da"], z["insgesamt"]), (3, 3))

    def test_bericht_zaehlt_aus_rohdaten(self):
        text = probe.bericht(ROHDATEN_BEISPIEL)          # zwei Fälle, ein Modell, Variante «woertlich»
        self.assertIn("| swiss-ai/Apertus-v1.5-70B | wörtlich | 3 von 7 |", text)

    def test_rohdaten_ohne_schluessel(self):
        schluessel = "test-schluessel-0123456789"
        umgebung = {"LLM_API_KEY": schluessel, "LLM_BASE_URL": "https://beispiel.invalid/v1"}
        with mock.patch.dict(os.environ, umgebung), \
                mock.patch("urllib.request.OpenerDirector.open", return_value=FalscheAntwort(schluessel)), \
                mock.patch("time.sleep"):
            ergebnis = probe.frage_modell("swiss-ai/Apertus-v1.5-70B", ROOT / "data/08_wallis_frage08.wav",
                                          "woertlich")
        self.assertEqual((ergebnis["status"], ergebnis["audio_tokens"]), (200, 694))
        self.assertIn("***", ergebnis["text"])
        self.assertNotIn(schluessel, json.dumps(ergebnis))

    def test_fehlschlag_bleibt_im_nenner(self):
        aufrufe = [profil_aufruf(f) for f in FAELLE.values()]
        aufrufe[4] = aufruf("5", "Internal Server Error", variante="profil", status=500)
        text = probe.bericht({**ROHDATEN_BEISPIEL, "aufrufe": aufrufe})
        zeile = next(z for z in text.splitlines() if z.startswith("| swiss-ai/Apertus-v1.5-70B | Profil |"))
        # Frage 5 (Bern, 4 Schlüssel) fehlt im Zähler, nicht im Nenner.
        self.assertTrue(zeile.startswith("| swiss-ai/Apertus-v1.5-70B | Profil | 30 von 34 | 9 von 10 | 7 von 8 |"),
                        zeile)
        self.assertTrue(zeile.endswith("| 1 |"), zeile)


if __name__ == "__main__":
    unittest.main()
