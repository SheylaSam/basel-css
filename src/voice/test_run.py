import contextlib
import errno
import io
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from voice import run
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


class PortPruefungTest(unittest.TestCase):
    """Belegter Port fällt vor der minutenlangen Installation auf, mit Meldung statt Traceback."""

    def setUp(self):
        self.belegt = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(self.belegt.close)
        self.port = self.belegt.getsockname()[1]

    def test_belegter_port_wird_gemeldet(self):
        meldung = run.pruefe_port("127.0.0.1", self.port)
        self.assertIn(f"Port {self.port} ist belegt", meldung)
        self.assertIn(f"--port {self.port + 1}", meldung)

    def test_freier_port_geht_durch(self):
        with socket.create_server(("127.0.0.1", 0)) as probe:
            frei = probe.getsockname()[1]
        self.assertIsNone(run.pruefe_port("127.0.0.1", frei))

    def test_windows_fehlernummer_zaehlt_als_belegt(self):
        self.assertTrue(run.ist_port_belegt(OSError(10048, "WSAEADDRINUSE")))
        self.assertTrue(run.ist_port_belegt(OSError(errno.EADDRINUSE, "in use")))
        self.assertFalse(run.ist_port_belegt(OSError(errno.EACCES, "denied")))

    def test_start_bricht_vor_der_installation_ab(self):
        argv = ["run.py", "--core", "core:answer", "--port", str(self.port)]
        with mock.patch("sys.argv", argv), mock.patch.object(run.shutil, "which") as which, \
                mock.patch.object(run.subprocess, "run") as lauf:
            with self.assertRaises(SystemExit) as beendet:
                run.main()
        self.assertIn(f"Port {self.port} ist belegt", str(beendet.exception.code))
        which.assert_not_called()
        lauf.assert_not_called()

    def test_nur_ui_prueft_den_port_nicht(self):
        argv = ["run.py", "--ui-only", "--port", str(self.port)]
        # Aktuelles Python als unterstützt gelten lassen: der Test darf nie ein anderes Python starten.
        with mock.patch("sys.argv", argv), mock.patch.object(run, "pruefe_port") as pruefe, \
                mock.patch.object(run, "UNTERSTUETZT", (sys.version_info[:2],)), \
                mock.patch.object(run.shutil, "which", return_value=None), \
                contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                run.main()  # endet hier, weil npm «fehlt»
        pruefe.assert_not_called()


if __name__ == "__main__":
    unittest.main()
