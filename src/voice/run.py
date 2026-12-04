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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ui-only", action="store_true", help="Nur UI-Mock, ohne Sprachmodelle")
    parser.add_argument("--setup-only", action="store_true",
                        help="Nur Python-Umgebung und Stimme einrichten (für npm run dev)")
    parser.add_argument("--core", help="Später: vorhandene Core-Funktion, z.B. core:answer")
    parser.add_argument("--sources", help="Alternativer Quellenloader (Standard: knowledge:lade_quellen)")
    parser.add_argument("--asr-model", default="small")
    parser.add_argument("--port", default="8765")
    args = parser.parse_args()
    npm = shutil.which("npm")
    if not npm:
        parser.error("Node.js >= 22.12 mit npm wird benötigt.")
    if not (WEB / "node_modules").exists():
        subprocess.run([npm, "ci"], cwd=WEB, check=True)
    if args.ui_only:
        os.chdir(WEB)
        os.execv(npm, [npm, "run", "dev:web"])
    python = VOICE / ".venv" / "bin" / "python"
    if not python.exists():
        print("Installiere lokale Sprachlaufzeit …", flush=True)
        venv.create(VOICE / ".venv", with_pip=True)
    subprocess.run([str(python), "-m", "pip", "install", "-q", "-r", str(VOICE / "requirements.txt")], check=True)
    models = VOICE / ".models"
    models.mkdir(exist_ok=True)
    voice = models / "de_DE-thorsten-medium.onnx"
    if not voice.exists() or not Path(str(voice) + ".json").exists():
        print("Lade deutsche Piper-Stimme (einmalig) …", flush=True)
        subprocess.run([str(python), "-m", "piper.download_voices", "--data-dir", str(models), "de_DE-thorsten-medium"], check=True)
    if args.setup_only:
        return
    subprocess.run([npm, "run", "build"], cwd=WEB, check=True)
    command = [str(python), "-m", "voice.server", "--asr-model", args.asr_model,
               "--tts-model", str(voice), "--web-dist", str(WEB / "dist"), "--port", args.port]
    command += ["--core", args.core] if args.core else ["--demo"]
    if args.sources:
        command += ["--sources", args.sources]
    os.environ["PYTHONPATH"] = str(ROOT / "src")
    os.chdir(ROOT)
    print(f"Lokale Sprachdemo: http://127.0.0.1:{args.port} · im UI «Lokaler Sprachserver» wählen.", flush=True)
    print("Erster ASR-Start lädt das offene Whisper-Modell; danach bleibt Audio lokal.", flush=True)
    os.execv(str(python), command)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except KeyboardInterrupt:
        sys.exit(130)
