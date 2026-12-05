import subprocess
import tempfile
import unittest
from pathlib import Path

from voice.run import richte_omnivoice_ein


class OmniEinrichtenTest(unittest.TestCase):
    def setUp(self):
        self.ordner = Path(tempfile.mkdtemp())
        self.python = self.ordner / ".venv" / "bin" / "python"
        self.anforderungen = self.ordner / "req.txt"
        self.anforderungen.write_text("torch\n", encoding="utf-8")
        self.aufrufe = []

    def lauf(self, *args, **kwargs):
        self.aufrufe.append(args[0])
        if self.fehler:
            raise subprocess.CalledProcessError(1, args[0])

    def venv(self, ziel):
        self.python.parent.mkdir(parents=True, exist_ok=True)
        self.python.write_text("", encoding="utf-8")

    def einrichten(self, fehler=False):
        self.fehler = fehler
        return richte_omnivoice_ein(self.python, self.anforderungen, lauf=self.lauf, erzeuge_venv=self.venv)

    def test_neues_venv_installiert_einmal(self):
        self.assertTrue(self.einrichten())
        self.assertEqual(len(self.aufrufe), 1)

    def test_zweiter_start_installiert_nicht_erneut(self):
        self.einrichten()
        self.assertTrue(self.einrichten())
        self.assertEqual(len(self.aufrufe), 1)

    def test_fehler_wird_abgefangen_und_kein_marker_gesetzt(self):
        self.assertFalse(self.einrichten(fehler=True))
        self.fehler = False
        self.assertTrue(self.einrichten())
        self.assertEqual(len(self.aufrufe), 2)


if __name__ == "__main__":
    unittest.main()
