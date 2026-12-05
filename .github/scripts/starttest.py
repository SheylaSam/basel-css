#!/usr/bin/env python3
"""Starttest: derselbe Weg wie im README (kein LLM_API_KEY nötig).

Aufruf:  python .github/scripts/starttest.py [--asr-model tiny] [--port 8799] [Optionen für run.py]

Unbekannte Optionen gehen an run.py weiter, z.B. der Befehl aus dem README:
    python .github/scripts/starttest.py --asr-model small --core core:answer --mithoeren --basel-stimme
Ohne solche Optionen startet der Server im Demo-Modus.

Startet src/voice/run.py (richtet Umgebung, Stimme und Oberfläche ein), wartet
auf den Sprachserver und prüft, dass Oberfläche und /voice/health antworten.
Nur Standardbibliothek. Exit-Code 1, wenn der Start nicht gelingt.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Kein Proxy für 127.0.0.1, egal was das System eingestellt hat.
OHNE_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def hole(url: str) -> bytes:
    with OHNE_PROXY.open(url, timeout=5) as antwort:
        return antwort.read()


def beende(prozess: subprocess.Popen) -> None:
    if prozess.poll() is not None:
        return
    if os.name == "nt":
        # run.py wartet auf Windows auf den Server als Unterprozess: den ganzen Baum beenden.
        subprocess.run(["taskkill", "/PID", str(prozess.pid), "/T", "/F"], capture_output=True)
    else:
        prozess.terminate()
    prozess.wait(timeout=30)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--asr-model", default="tiny", help="Whisper-Modell; tiny hält den Download klein")
    parser.add_argument("--port", default="8799")
    parser.add_argument("--frist", type=int, default=900, help="Sekunden bis der Server antworten muss")
    args, run_optionen = parser.parse_known_args()
    basis = f"http://127.0.0.1:{args.port}"
    prozess = subprocess.Popen(
        [sys.executable, str(ROOT / "src" / "voice" / "run.py"), "--asr-model", args.asr_model, "--port", args.port,
         *run_optionen]
    )
    try:
        ende = time.monotonic() + args.frist
        while time.monotonic() < ende:
            if prozess.poll() is not None:
                print(f"FEHLER  run.py ist vor dem Serverstart beendet (Exit-Code {prozess.returncode}).")
                return 1
            try:
                zustand = json.loads(hole(f"{basis}/voice/health"))
                break
            except (OSError, ValueError):
                time.sleep(2)
        else:
            print(f"FEHLER  Der Server antwortet nach {args.frist} s nicht.")
            return 1
        probleme = [name for name in ("asr", "tts") if not zustand.get(name)]
        if b'id="root"' not in hole(f"{basis}/"):
            probleme.append("Oberfläche")
        if "--core" in run_optionen and zustand.get("mock"):
            probleme.append("Core (Server läuft im Demo-Modus)")
        if "--basel-stimme" in run_optionen and "bs" not in zustand.get("dialectVoices", []):
            probleme.append("Basler Stimme")
        if probleme:
            print(f"FEHLER  Server läuft, aber es fehlt: {', '.join(probleme)}")
            return 1
        extras = "".join(f", {name}" for name, option in (("Core", "--core"), ("Basler Stimme", "--basel-stimme"))
                         if option in run_optionen)
        print(f"OK      Server läuft: Spracherkennung, Sprachausgabe, Oberfläche{extras}.")
        return 0
    finally:
        beende(prozess)


if __name__ == "__main__":
    sys.exit(main())
