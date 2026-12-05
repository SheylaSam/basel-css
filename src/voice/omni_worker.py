"""OmniVoice-Worker: läuft in einer eigenen Python-Umgebung mit PyTorch.

Der Sprachserver startet diese Datei als Unterprozess (siehe omni_tts.py) und
spricht über stdin/stdout zeilenweise JSON mit ihr:

    -> {"text": "...", "sprache": "de"}
    <- {"ok": true, "wav": "<base64>"}  oder  {"ok": false, "fehler": "..."}

Das Modell wird einmal geladen. Die Stimmen stammen aus kurzen Referenzaufnahmen
in src/voice/stimmen/omnivoice (eine pro Sprache). Keine Inhalte im Log.
Modell k2-fsa/OmniVoice: Gewichte CC-BY-NC, nur nicht-kommerziell.
"""

import argparse
import base64
import io
import json
import os
import sys
from pathlib import Path

# stdout gehört allein dem Protokoll; Bibliotheken schreiben auf stderr.
PROTOKOLL = os.fdopen(os.dup(sys.stdout.fileno()), "w", buffering=1, encoding="utf-8")
os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
sys.stdout = sys.stderr

import re  # noqa: E402

import soundfile as sf  # noqa: E402
import torch  # noqa: E402
from num2words import num2words  # noqa: E402
from omnivoice import OmniVoice  # noqa: E402

RATE = 24000
# OmniVoice liest Ziffern ausserhalb von Chinesisch/Englisch unzuverlässig: ganze Zahlen ausschreiben.
# Schweizer Französisch sagt «septante», «nonante».
ZAHLWORT_SPRACHE = {"de": "de", "fr": "fr_CH", "it": "it"}


def zahlen_als_worte(text, sprache):
    return re.sub(r"\d+", lambda m: num2words(int(m.group(0)), lang=ZAHLWORT_SPRACHE.get(sprache, sprache)), text)


def antworte(nachricht):
    PROTOKOLL.write(json.dumps(nachricht) + "\n")
    PROTOKOLL.flush()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stimmen", type=Path, required=True, help="Ordner mit referenz.json und <sprache>.wav")
    parser.add_argument("--schritte", type=int, default=8, help="Diffusionsschritte: 8 schnell, 16/32 genauer")
    args = parser.parse_args()

    geraet = "mps" if torch.backends.mps.is_available() else "cuda:0" if torch.cuda.is_available() else "cpu"
    modell = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=geraet, dtype=torch.float32)
    referenzen = json.loads((args.stimmen / "referenz.json").read_text(encoding="utf-8"))
    stimmen = {}
    for sprache, text in referenzen.items():
        wav = args.stimmen / f"{sprache}.wav"
        if wav.exists():
            stimmen[sprache] = modell.create_voice_clone_prompt(ref_audio=str(wav), ref_text=text)
    # Aufwärmen, damit die erste echte Antwort nicht die Startkosten trägt.
    for sprache, prompt in stimmen.items():
        modell.generate(text=referenzen[sprache], voice_clone_prompt=prompt, language=sprache, num_step=args.schritte)
    antworte({"bereit": True, "sprachen": sorted(stimmen), "geraet": geraet})

    for zeile in sys.stdin:
        try:
            auftrag = json.loads(zeile)
            sprache, text = auftrag["sprache"], auftrag["text"]
            if sprache not in stimmen or not isinstance(text, str) or not text.strip():
                raise ValueError("Sprache oder Text ungültig")
            torch.manual_seed(0)
            audio = modell.generate(text=zahlen_als_worte(text, sprache), voice_clone_prompt=stimmen[sprache], language=sprache,
                                    num_step=args.schritte)
            puffer = io.BytesIO()
            sf.write(puffer, audio[0], RATE, format="WAV", subtype="PCM_16")
            antworte({"ok": True, "wav": base64.b64encode(puffer.getvalue()).decode("ascii")})
        except Exception as fehler:  # der Server fällt dann auf Text zurück
            antworte({"ok": False, "fehler": type(fehler).__name__})


if __name__ == "__main__":
    main()
