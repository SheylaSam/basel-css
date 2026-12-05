#!/usr/bin/env python3
"""One-command local demo, Mac/Linux. Run from any working directory."""

import argparse
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOICE = ROOT / "src" / "voice"
WEB = ROOT / "src" / "web"


# Fertige Pakete (PyAV, onnxruntime, ctranslate2) gibt es für Python 3.11 bis 3.14.
UNTERSTUETZT = ((3, 11), (3, 12), (3, 13), (3, 14))


def passendes_python():
    """Bei zu neuem Python: eine unterstützte Version auf dem PATH suchen (neueste zuerst)."""
    for major, minor in reversed(UNTERSTUETZT):
        kandidat = shutil.which(f"python{major}.{minor}")
        if kandidat:
            return kandidat
    return None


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
    parser.add_argument("--port", default="8765")
    parser.add_argument("--apertus-v2", metavar="URL",
                        help="Apertus CSS V2 über SSH-Tunnel (scripts/clariden_tunnel.sh), z.B. http://127.0.0.1:18800")
    parser.add_argument("--apertus-v2-token-datei", metavar="PFAD",
                        help="Optional: Datei mit Bearer-Token für den V2-Server (nie ins Repo)")
    parser.add_argument("--apertus-v2-ohne-hoeren", action="store_true",
                        help="V2 nur für die Dialektfassung (kein Hören, schneller)")
    parser.add_argument("--lexikon", metavar="PFAD",
                        help="Optional: lexicon.sqlite (Dialektbelege nur in der Technikansicht)")
    args = parser.parse_args()
    if args.apertus_v2 and not args.core:
        parser.error("--apertus-v2 benötigt --core core:answer")
    if sys.version_info < (3, 11):
        parser.error("Python 3.11 oder neuer wird benötigt. Starten Sie mit python3.11 oder python3.12.")
    if sys.version_info[:2] not in UNTERSTUETZT:
        anderes = passendes_python()
        if not anderes:
            parser.error(f"Python {sys.version_info.major}.{sys.version_info.minor} ist zu neu: Für PyAV und onnxruntime "
                         "gibt es fertige Pakete nur für Python 3.11 bis 3.14. Bitte z.B. python3.13 installieren.")
        print(f"Python {sys.version_info.major}.{sys.version_info.minor} ist zu neu für die Sprachpakete, "
              f"starte mit {anderes} …", flush=True)
        os.execv(anderes, [anderes, str(Path(__file__).resolve()), *sys.argv[1:]])
    npm = shutil.which("npm")
    if not npm:
        parser.error("Node.js >= 22.12 mit npm wird benötigt.")
    if not (WEB / "node_modules").exists():
        subprocess.run([npm, "ci"], cwd=WEB, check=True)
    if args.ui_only:
        os.chdir(WEB)
        os.execv(npm, [npm, "run", "dev:web"])
    python = VOICE / ".venv" / "bin" / "python"
    if python.exists():
        probe = subprocess.run(
            [str(python), "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
            capture_output=True, text=True,
        )
        expected = f"{sys.version_info.major}.{sys.version_info.minor}"
        if probe.returncode != 0 or probe.stdout.strip() != expected:
            parser.error(
                f"Die vorhandene {VOICE / '.venv'} passt nicht zu Python {expected}. "
                "Entferne diese virtuelle Umgebung und starte erneut."
            )
    if not python.exists():
        print("Installiere lokale Sprachlaufzeit …", flush=True)
        venv.create(VOICE / ".venv", with_pip=True, symlinks=True)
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
    if args.setup_only:
        return
    subprocess.run([npm, "run", "build"], cwd=WEB, check=True)
    command = [str(python), "-m", "voice.server", "--asr-model", args.asr_model,
               "--tts-model", str(voice), "--web-dist", str(WEB / "dist"), "--port", args.port]
    command += ["--core", args.core] if args.core else ["--demo"]
    if args.sources:
        command += ["--sources", args.sources]
    if args.mithoeren and args.core:
        command += ["--verstehen", "core.hoeren:verstehen"]
    if args.basel_stimme:
        command += ["--dialekt-stimme", f"bs={basel}"]
    if args.apertus_v2:
        command += ["--apertus-v2", args.apertus_v2]
        if args.apertus_v2_ohne_hoeren:
            command += ["--apertus-v2-ohne-hoeren"]
        if args.apertus_v2_token_datei:
            command += ["--apertus-v2-token-datei", args.apertus_v2_token_datei]
    if args.lexikon:
        command += ["--lexikon", args.lexikon]
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    os.environ["PYTHONPATH"] = str(ROOT / "src")
    os.chdir(ROOT)
    print("Lade Whisper-Modell. Beim ersten Start kann der Download einige Minuten dauern …", flush=True)
    os.execv(str(python), command)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except KeyboardInterrupt:
        sys.exit(130)
