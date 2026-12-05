import ast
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
                mock.patch.object(run, "UNTERSTUETZT", (sys.version_info[:2],)), \
                mock.patch.object(run, "umgebung_wechsel", return_value=None), \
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


class PythonWahlTest(unittest.TestCase):
    """Zu altes (3.9, 3.10) oder zu neues Python startet run.py mit einem installierten 3.11–3.14 neu."""

    def test_passendes_python_bleibt(self):
        self.assertIsNone(run.python_wechsel((3, 12, 1), finde=lambda: self.fail("sucht unnötig")))

    def test_zu_altes_python_startet_neu(self):
        for version in ((3, 9, 6), (3, 10, 13)):
            with self.subTest(version=version):
                anderes, hinweis = run.python_wechsel(version, finde=lambda: "/opt/homebrew/bin/python3.12")
                self.assertEqual(anderes, "/opt/homebrew/bin/python3.12")
                self.assertIn(f"Python {version[0]}.{version[1]} ist zu alt", hinweis)

    def test_zu_neues_python_startet_neu(self):
        anderes, hinweis = run.python_wechsel((3, 15, 0), finde=lambda: "/usr/bin/python3.13")
        self.assertIn("ist zu neu", hinweis)

    def test_ohne_passendes_python_installationshinweis(self):
        with self.assertRaises(SystemExit) as beendet:
            run.python_wechsel((3, 9, 6), finde=lambda: None)
        self.assertIn("Python 3.9 ist zu alt", str(beendet.exception.code))
        self.assertIn("brew install python@3.12", str(beendet.exception.code))

    def suche(self, im_pfad, laeuft, venv_da=False):
        def which(name):
            return f"/bin/{name}" if name in im_pfad else None

        def lauf(befehl, **kwargs):
            name = Path(befehl[0]).name
            if name not in laeuft:
                return subprocess.CompletedProcess(befehl, 127, "", "pyenv: command not found")
            return subprocess.CompletedProcess(befehl, 0, f"/echt/{name}\n{laeuft[name]}\n", "")

        with mock.patch.object(run.Path, "exists", return_value=venv_da):
            return run.passendes_python(which=which, lauf=lauf)

    def test_kaputter_pyenv_shim_wird_uebersprungen(self):
        gefunden = self.suche({"python3.14", "python3.12"}, {"python3.12": "3.12"})
        self.assertEqual(gefunden, "/echt/python3.12")

    def test_vorhandene_umgebung_hat_vorrang(self):
        # Sonst nähme run.py 3.14 und die vorhandene .venv (3.11) passte nicht mehr.
        gefunden = self.suche({"python3.14"}, {"python3.14": "3.14", "python": "3.11"}, venv_da=True)
        self.assertEqual(gefunden, "/echt/python")

    def test_nichts_gefunden(self):
        self.assertIsNone(self.suche(set(), {}))

    def test_datei_parst_unter_python_39(self):
        quelle = Path(run.__file__).read_text(encoding="utf-8")
        ast.parse(quelle, feature_version=(3, 9))


class UmgebungWechselTest(unittest.TestCase):
    """Vorhandene .venv (z.B. 3.11) und Start mit anderem unterstütztem Python (3.12): mit der .venv neu starten."""

    def setUp(self):
        ordner = Path(tempfile.mkdtemp())
        self.python = ordner / ".venv" / "bin" / "python"
        self.python.parent.mkdir(parents=True)
        self.python.write_text("", encoding="utf-8")

    def wechsel(self, aktuell, ausgabe, code=0):
        def lauf(befehl, **kwargs):
            return subprocess.CompletedProcess(befehl, code, ausgabe, "")

        return run.umgebung_wechsel(self.python, aktuell, lauf=lauf)

    def test_ohne_umgebung_nichts_zu_tun(self):
        self.python.unlink()
        self.assertIsNone(self.wechsel((3, 12), ""))

    def test_passende_umgebung_bleibt(self):
        self.assertIsNone(self.wechsel((3, 11, 14), f"{self.python}\n3.11\n"))

    def test_andere_unterstuetzte_version_startet_mit_der_umgebung_neu(self):
        anderes, hinweis = self.wechsel((3, 12, 1), f"{self.python}\n3.11\n")
        self.assertEqual(anderes, str(self.python))
        self.assertIn("nutzt Python 3.11, nicht 3.12", hinweis)

    def test_kaputte_oder_zu_alte_umgebung_bricht_mit_hinweis_ab(self):
        for ausgabe, code in (("", 1), (f"{self.python}\n3.10\n", 0)):
            with self.subTest(ausgabe=ausgabe), self.assertRaises(SystemExit) as beendet:
                self.wechsel((3, 12, 1), ausgabe, code)
            self.assertIn("Entferne diese virtuelle Umgebung", str(beendet.exception.code))


if __name__ == "__main__":
    unittest.main()
