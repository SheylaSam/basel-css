"""Non-destructive ASR measurement; emits JSON to stdout or a NEW file."""

import argparse
import json
import sys
import time
from pathlib import Path

from .asr import WhisperASR


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--model", default="small")
    parser.add_argument("--local-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    # Check destination before spending time on model inference; never overwrite.
    if args.output and args.output.exists():
        parser.error("Ausgabedatei existiert bereits. Bestehende Dateien werden nicht überschrieben.")
    engine = WhisperASR(args.model, local_only=args.local_only)
    results = []
    for path in args.files:
        start = time.monotonic()
        row = {"file": path.name, "model": args.model}
        try:
            row.update(engine.transcribe(str(path)))
            row["status"] = "ok"
        except Exception as error:
            # Audio/transcripts and decoder exceptions are not logged implicitly.
            row.update(status="error", error="Transkription fehlgeschlagen", error_type=type(error).__name__)
        row["seconds"] = round(time.monotonic() - start, 2)
        results.append(row)
    payload = json.dumps({"results": results}, ensure_ascii=False, indent=2)
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            output.write(payload + "\n")
    else:
        print(payload)
    if any(row["status"] == "error" for row in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
