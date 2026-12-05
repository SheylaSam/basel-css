#!/usr/bin/env python3
"""One-command local demo, Mac/Linux/Windows. Run from any working directory."""

import argparse
import errno
import hashlib
import os
import shutil
import signal
import socket
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOICE = ROOT / "src" / "voice"
WEB = ROOT / "src" / "web"
WINDOWS = os.name == "nt"


# Fertige Pakete (PyAV, onnxruntime, ctranslate2) gibt es für Python 3.11 bis 3.14.
UNTERSTUETZT = ((3, 11), (3, 12), (3, 13), (3, 14))


def venv_python(umgebung: Path) -> Path:
    """Python einer virtuellen Umgebung: Windows legt es unter Scripts ab, sonst unter bin."""
    return umgebung / ("Scripts/python.exe" if WINDOWS else "bin/python")


def neue_umgebung(umgebung: Path):
    # Verlinken hilft auf Mac/Linux (Python von uv), auf Windows braucht es Sonderrechte: dort kopieren.
    venv.create(umgebung, with_pip=True, symlinks=not WINDOWS)


def uebergib(command):
    """Übergibt an den Befehl. Windows kennt kein echtes exec: dort als Unterprozess warten."""
    if WINDOWS:
        # Ctrl+C erreicht auf Windows alle Prozesse der Konsole. Der Befehl endet selbst;
        # hier nur auf ihn warten, sonst bricht run.py ihn ab und zeigt einen Traceback.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        sys.exit(subprocess.run(command).returncode)
    os.execv(command[0], command)


_PROBE = "import sys; print(sys.executable); print('%d.%d' % sys.version_info[:2])"
INSTALLIEREN = ("Bitte Python 3.12 installieren (Mac: brew install python@3.12, Windows: winget install Python.Python.3.12 "
                "oder python.org, Linux: Paket python3.12) und den Befehl erneut starten.")


def _probiere(befehl, lauf=subprocess.run):
    """Startet den Kandidaten kurz: gibt seinen echten Pfad zurück, wenn er läuft und unterstützt ist.

    Ein pyenv-Shim (python3.12 im PATH, aber nicht aktiviert) endet mit Fehler und fällt hier heraus.
    """
    try:
        probe = lauf([*befehl, "-c", _PROBE], capture_output=True, text=True, timeout=30)
        pfad, version = probe.stdout.strip().splitlines()
        passt = tuple(int(teil) for teil in version.split(".")) in UNTERSTUETZT
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return pfad if probe.returncode == 0 and passt else None


def passendes_python(which=shutil.which, lauf=subprocess.run):
    """Sucht ein unterstütztes Python, auf Windows auch über «py».

    Zuerst das der vorhandenen Sprach-Umgebung (sonst passt sie nicht mehr), dann die neueste Version.
    """
    vorhanden = venv_python(VOICE / ".venv")
    if vorhanden.exists():
        gefunden = _probiere([str(vorhanden)], lauf)
        if gefunden:
            return gefunden
    launcher = which("py") if WINDOWS else None
    for major, minor in reversed(UNTERSTUETZT):
        kandidat = which(f"python{major}.{minor}")
        gefunden = _probiere([kandidat], lauf) if kandidat else None
        if not gefunden and launcher:
            gefunden = _probiere([launcher, f"-{major}.{minor}"], lauf)
        if gefunden:
            return gefunden
    return None


def python_wechsel(version, finde=None):
    """Passt dieses Python nicht, gibt es (anderes Python, Hinweis) zurück; passt es, None.

    Gibt es kein passendes, endet der Start mit Installationshinweis. run.py muss darum bis zu diesem
    Wechsel auch unter Python 3.9 laufen: keine neuere Syntax (kein match, keine X | Y zur Laufzeit).
    """
    version = tuple(version[:2])
    if version in UNTERSTUETZT:
        return None
    zu = "alt" if version < UNTERSTUETZT[0] else "neu"
    jetzt = f"Python {version[0]}.{version[1]}"
    anderes = (finde or passendes_python)()
    if not anderes:
        raise SystemExit(f"{jetzt} ist zu {zu}: Für die Sprachpakete (PyAV, onnxruntime) braucht es Python 3.11 bis 3.14, "
                         f"und keins davon wurde gefunden. {INSTALLIEREN}")
    return anderes, f"{jetzt} ist zu {zu} für die Sprachpakete, starte mit {anderes} …"


def umgebung_wechsel(python, aktuell, lauf=subprocess.run):
    """Vorhandene Sprach-Umgebung (src/voice/.venv) mit anderem Python als diesem: damit neu starten.

    Gibt None zurück, wenn es keine gibt oder sie passt, sonst (ihr Python, Hinweis). Läuft ihr Python
    nicht oder ist es nicht unterstützt, endet der Start mit der Bitte, die Umgebung zu entfernen.
    """
    if not python.exists():
        return None
    jetzt = tuple(aktuell[:2])
    try:
        probe = lauf([str(python), "-c", _PROBE], capture_output=True, text=True, timeout=30)
        version = tuple(int(teil) for teil in probe.stdout.strip().splitlines()[1].split("."))
        laeuft = probe.returncode == 0
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        version, laeuft = None, False
    if laeuft and version == jetzt:
        return None
    umgebung = python.parent.parent
    if laeuft and version in UNTERSTUETZT:
        return str(python), (f"Die vorhandene {umgebung} nutzt Python {version[0]}.{version[1]}, "
                             f"nicht {jetzt[0]}.{jetzt[1]}: starte damit neu …")
    raise SystemExit(f"Die vorhandene {umgebung} passt nicht zu Python {jetzt[0]}.{jetzt[1]} und lässt sich nicht "
                     "nutzen. Entferne diese virtuelle Umgebung und starte erneut.")


# Port belegt: errno 48 (macOS), 98 (Linux), 10048 (Windows, WSAEADDRINUSE).
_BELEGT = {errno.EADDRINUSE, getattr(errno, "WSAEADDRINUSE", 10048)}


def ist_port_belegt(fehler: OSError) -> bool:
    return fehler.errno in _BELEGT


def port_meldung(port) -> str:
    anderer = int(port) + 1
    return (f"Port {port} ist belegt (läuft der Bot schon?). Den laufenden Bot mit Ctrl+C beenden "
            f"oder einen anderen Port wählen: den Startbefehl mit --port {anderer} wiederholen "
            f"und http://127.0.0.1:{anderer} öffnen.")


def pruefe_port(host, port):
    """Gibt eine Meldung zurück, wenn der Port schon belegt ist, sonst None.

    Läuft vor der Installation, damit niemand minutenlang wartet und dann einen Traceback sieht.
    Andere Fehler (z.B. unbekannter Host) meldet später der Sprachserver selbst.
    """
    try:
        familie = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0][0]
        # create_server setzt wie aiohttp SO_REUSEADDR nur auf Mac/Linux: so stören alte TIME_WAIT-Verbindungen nicht,
        # und auf Windows findet die Probe einen fremden Server auf dem Port.
        with socket.create_server((host, port), family=familie):
            pass
    except OSError as fehler:
        if ist_port_belegt(fehler):
            return port_meldung(port)
    return None


def richte_omnivoice_ein(omni_python, anforderungen, lauf=subprocess.run, erzeuge_venv=None):
    """Legt die OmniVoice-Umgebung an; pip läuft nur bei neuer Umgebung oder geänderten Anforderungen.

    Gibt False zurück, wenn es scheitert: der Sprachserver startet dann ohne OmniVoice.
    """
    marker = omni_python.parent.parent / ".installiert"
    stand = hashlib.sha256(Path(anforderungen).read_bytes()).hexdigest()
    try:
        if not omni_python.exists():
            print("Richte OmniVoice ein (einmalig, PyTorch und Modell, mehrere GB, CC-BY-NC) …", flush=True)
            (erzeuge_venv or neue_umgebung)(omni_python.parent.parent)
            marker.unlink(missing_ok=True)
        if not marker.exists() or marker.read_text(encoding="utf-8").strip() != stand:
            lauf([str(omni_python), "-m", "pip", "install", "-q", "-r", str(anforderungen)], check=True)
            marker.write_text(stand, encoding="utf-8")
    except (subprocess.CalledProcessError, OSError) as fehler:
        print(f"OmniVoice lässt sich nicht einrichten ({type(fehler).__name__}); starte ohne OmniVoice.", flush=True)
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ui-only", action="store_true", help="Nur UI-Mock, ohne Sprachmodelle")
    parser.add_argument("--setup-only", action="store_true",
                        help="Nur Python-Umgebung und Stimme einrichten (für npm run dev)")
    parser.add_argument("--core", help="Später: vorhandene Core-Funktion, z.B. core:answer")
    parser.add_argument("--sources", help="Alternativer Quellenloader (Standard: knowledge:lade_quellen)")
    parser.add_argument("--asr-model", default="small")
    parser.add_argument("--mithoeren", action="store_true",
                        help="Apertus hört mit und korrigiert Hörfehler von Whisper (core.hoeren:verstehen)")
    parser.add_argument("--basel-stimme", action="store_true",
                        help="Lädt die lokale Basler Stimme (SwissDial, CC BY-NC 4.0) für «Im Dialekt sprechen»")
    parser.add_argument("--omnivoice", action="store_true",
                        help="Liest de/fr/it mit OmniVoice vor, Satz für Satz (eigene Umgebung mit PyTorch, Modell ~3,3 GB, CC-BY-NC)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1",
                        help="Bindungsadresse des Sprachservers (nur lokale Tests: 0.0.0.0 für physische Geräte, "
                             "dann kann jedes Gerät im Netz den Server nutzen)")
    parser.add_argument("--allow-host", action="append", default=[], metavar="HOST",
                        help="Zusätzlich erlaubter Host ohne Port (10.0.2.2 für Android-Emulator, LAN-IP für physische Geräte)")
    parser.add_argument("--apertus-v2", metavar="URL",
                        help="Apertus CSS V2 über SSH-Tunnel (scripts/clariden_tunnel.sh), z.B. http://127.0.0.1:18800")
    parser.add_argument("--apertus-v2-token-datei", metavar="PFAD",
                        help="Optional: Datei mit Bearer-Token für den V2-Server (nie ins Repo)")
    parser.add_argument("--apertus-v2-hoeren", action="store_true",
                        help="Opt-in: Aufnahmen gehen zusätzlich an Clariden (Dialekterkennung, Hörfassung)")
    parser.add_argument("--lexikon", metavar="PFAD",
                        help="Optional: lexicon.sqlite (Dialektbelege nur in der Technikansicht)")
    args = parser.parse_args()
    if args.apertus_v2 and not args.core:
        parser.error("--apertus-v2 benötigt --core core:answer")
    if args.basel_stimme and not args.core:
        print("Hinweis: --basel-stimme braucht --core und wird ohne --core ignoriert (kein Download).", flush=True)
        args.basel_stimme = False
    wechsel = python_wechsel(sys.version_info)
    if not wechsel and not args.ui_only:
        wechsel = umgebung_wechsel(venv_python(VOICE / ".venv"), sys.version_info)
    if wechsel:
        anderes, hinweis = wechsel
        print(hinweis, flush=True)
        uebergib([anderes, str(Path(__file__).resolve()), *sys.argv[1:]])
    if not (args.ui_only or args.setup_only):
        belegt = pruefe_port(args.host, args.port)
        if belegt:
            raise SystemExit(belegt)
    npm = shutil.which("npm")
    if not npm:
        parser.error("Node.js >= 22.12 mit npm wird benötigt.")
    if not (WEB / "node_modules").exists():
        subprocess.run([npm, "ci"], cwd=WEB, check=True)
    if args.ui_only:
        os.chdir(WEB)
        uebergib([npm, "run", "dev:web"])
    python = venv_python(VOICE / ".venv")
    if not python.exists():
        print("Installiere lokale Sprachlaufzeit …", flush=True)
        neue_umgebung(VOICE / ".venv")
    subprocess.run([str(python), "-m", "pip", "install", "-q", "-r", str(VOICE / "requirements.txt")], check=True)
    models = VOICE / ".models"
    models.mkdir(exist_ok=True)
    voice = models / "de_DE-thorsten-medium.onnx"
    if not voice.exists() or not Path(str(voice) + ".json").exists():
        print("Lade deutsche Piper-Stimme (einmalig) …", flush=True)
        subprocess.run([str(python), "-m", "piper.download_voices", "--data-dir", str(models), "de_DE-thorsten-medium"], check=True)
    basel = ROOT / "build" / "piper-swissdial" / "bs_de_CH-swissdial_bs-medium.onnx"
    if args.basel_stimme and not (basel.exists() and Path(str(basel) + ".json").exists()):
        print("Lade Basler Stimme d41k4n/piper-swissdial (einmalig, CC BY-NC 4.0, nur nicht-kommerziell) …", flush=True)
        basel.parent.mkdir(parents=True, exist_ok=True)
        quelle = "https://huggingface.co/d41k4n/piper-swissdial/resolve/main/de/de_CH/swissdial_bs/medium/"
        for name in ("de_CH-swissdial_bs-medium.onnx", "de_CH-swissdial_bs-medium.onnx.json", "MODEL_CARD"):
            subprocess.run(["curl", "-fsSL", "-o", str(basel.parent / f"bs_{name}"), quelle + name], check=True)
    omni_python = venv_python(ROOT / "build" / "omnivoice" / ".venv")
    if args.omnivoice and not richte_omnivoice_ein(omni_python, VOICE / "omnivoice-requirements.txt"):
        args.omnivoice = False
    if args.setup_only:
        return
    subprocess.run([npm, "run", "build"], cwd=WEB, check=True)
    command = [str(python), "-m", "voice.server", "--asr-model", args.asr_model,
               "--tts-model", str(voice), "--web-dist", str(WEB / "dist"), "--port", str(args.port),
               "--host", args.host]
    for allowed_host in args.allow_host:
        command += ["--allow-host", allowed_host]
    command += ["--core", args.core] if args.core else ["--demo"]
    if args.sources:
        command += ["--sources", args.sources]
    if args.mithoeren and args.core:
        command += ["--verstehen", "core.hoeren:verstehen"]
    if args.basel_stimme:
        command += ["--dialekt-stimme", f"bs={basel}"]
    if args.apertus_v2:
        command += ["--apertus-v2", args.apertus_v2]
        if args.apertus_v2_hoeren:
            command += ["--apertus-v2-hoeren"]
        if args.apertus_v2_token_datei:
            command += ["--apertus-v2-token-datei", args.apertus_v2_token_datei]
    if args.lexikon:
        command += ["--lexikon", args.lexikon]
    if args.omnivoice:
        command += ["--omnivoice-python", str(omni_python)]
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    os.environ["PYTHONPATH"] = str(ROOT / "src")
    os.chdir(ROOT)
    print("Lade Whisper-Modell. Beim ersten Start kann der Download einige Minuten dauern …", flush=True)
    uebergib(command)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except KeyboardInterrupt:
        sys.exit(130)
