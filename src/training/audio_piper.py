"""Vertont die Kundenfragen von css_training_dataset_v1 lokal mit Piper (statt ElevenLabs).

    src/voice/.venv/bin/python src/training/audio_piper.py [--stimmen build/piper-swissdial] [--aus build/css_audio]

Stimmen: basel, aargau, bern und zuerich mit d41k4n/piper-swissdial (SwissDial v1.1, je eine weibliche Stimme,
CC BY-NC 4.0), de mit de_DE-thorsten-medium. Lokal, kein externer Dienst.
Die WAV-Dateien kommen nicht ins Repo (Lizenz NC, Grösse); das Manifest beschreibt sie.

Grenzen (siehe README des Datensatzes): nur eine Stimme pro Dialekt. Für audio_dialect_classification
(Task F) ungeeignet, das Modell würde die Stimme statt des Dialekts lernen. Kein Speaker-Split möglich.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

DATEN = ROOT / "data" / "css_training_dataset_v1"
STIMME = {"basel": "bs_de_CH-swissdial_bs-medium.onnx", "aargau": "ag_de_CH-swissdial_ag-medium.onnx",
          "bern": "be_de_CH-swissdial_be-medium.onnx", "zuerich": "zh_de_CH-swissdial_zh-medium.onnx"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stimmen", default=str(ROOT / "build" / "piper-swissdial"))
    ap.add_argument("--thorsten", default=str(ROOT / "src" / "voice" / ".models" / "de_DE-thorsten-medium.onnx"))
    ap.add_argument("--aus", default=str(ROOT / "build" / "css_audio"))
    a = ap.parse_args()
    from voice.tts import PiperTTS

    stimmen = {d: PiperTTS(str(Path(a.stimmen) / f)) for d, f in STIMME.items()}
    stimmen["de"] = PiperTTS(a.thorsten)
    aus = Path(a.aus)
    manifest = []
    for zeile in (DATEN / "dialogues" / "all_dialogues.jsonl").open(encoding="utf-8"):
        d = json.loads(zeile)
        for art, text in (("question", d["tts_text"]), ("answer", d["tts_answer_text"])):
            name = f"{d['id']}_v01.wav" if art == "question" else f"{d['id']}_answer_v01.wav"
            pfad = aus / d["dialect"] / name
            pfad.parent.mkdir(parents=True, exist_ok=True)
            pfad.write_bytes(stimmen[d["dialect"]].synthesize(text))
            manifest.append({"id": f"{d['id']}_{art}", "dialogue_id": d["id"], "kind": art, "dialect": d["dialect"],
                             "split": d["split"], "audio_path": f"datasets/audio/synthetic/{d['dialect']}/{name}",
                             "local_path": str(pfad.relative_to(ROOT)),
                             "voice_id": "piper:" + (STIMME.get(d["dialect"]) or "de_DE-thorsten-medium.onnx").removesuffix(".onnx").split("_", 1)[-1],
                             "license": "CC BY-NC 4.0" if d["dialect"] in STIMME else "Piper-Stimme thorsten (siehe Modellkarte)",
                             "audio_verified": False})
    (aus / "audio_manifest_piper.jsonl").write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in manifest), encoding="utf-8")
    print(len(manifest), "Dateien in", aus)


if __name__ == "__main__":
    main()
