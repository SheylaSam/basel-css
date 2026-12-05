"""Messlauf gegen einen laufenden Sprachserver: Aufnahmen aus data/ als Gesprächszüge, Ergebnis als JSONL.

Beleg für die Live-Zahlen in docs/FINAL_IMPLEMENTATION_REPORT.md. Schickt jede Aufnahme über
/voice/ws wie die Oberfläche und schreibt pro Zug eine Zeile: Whisper-Text, V2-Hörfassung,
erkannter Dialekt, Status und Latenzen von V2, Verhalten, Rechenweg, Dialektquelle. Die
Aufnahmen in data/ sind Testaufnahmen des Teams mit Einwilligung (siehe *.txt).

    PYTHONPATH=src python -m voice.v2_messung --port 8765 --dialekt be \\
        --aus docs/messungen/apertus-v2-live.jsonl data/*.wav
"""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from pathlib import Path

import aiohttp


async def zug(port: int, wav: Path, dialekt: str | None) -> dict:
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(f"http://127.0.0.1:{port}/voice/ws",
                                      headers={"Origin": f"http://127.0.0.1:{port}"}) as ws:
            await ws.send_json({"type": "conversation.start", "language": "de"})
            ready = (await ws.receive_json(timeout=15))["event"]
            await ws.send_json({"type": "audio.start", "turn": 1, "mimeType": "audio/wav",
                                **({"dialect": dialekt} if dialekt else {})})
            await ws.send_bytes(wav.read_bytes())
            start = time.monotonic()
            await ws.send_json({"type": "audio.end", "turn": 1})
            ereignisse = {}
            while True:
                ereignis = (await ws.receive_json(timeout=150))["event"]
                ereignisse[ereignis["type"]] = ereignis
                if ereignis["type"] in {"turn.complete", "conversation.error"}:
                    break
    final, antwort = ereignisse.get("transcript.final", {}), ereignisse.get("assistant.text", {})
    rechnung = antwort.get("calculation")
    return {
        "datei": wav.name,
        "dialektwahl": dialekt,
        "v2_bereit": (ready.get("capabilities") or {}).get("apertusV2"),
        "whisper": final.get("whisperText", final.get("text")),
        "v2_hoerfassung": final.get("normalizedText"),
        "frage_quelle": final.get("questionSource"),
        "erkannt": final.get("detectedDialect"),
        "v2": antwort.get("v2"),
        "verhalten": antwort.get("behavior"),
        "antwort": antwort.get("text"),
        "dialekt_text": antwort.get("dialectText"),
        "dialekt_quelle": antwort.get("dialectSource"),
        "dialekt_rueckfall": antwort.get("dialectFallback"),
        "rechnung": rechnung and {k: rechnung[k] for k in ("bill", "deductible", "youPay", "insurerPays")},
        "server_sekunden": antwort.get("latencySeconds"),
        "gesamt_sekunden": round(time.monotonic() - start, 2),
        "fehler": ereignisse.get("conversation.error", {}).get("message"),
    }


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dateien", nargs="+", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--dialekt", help="Dialektwahl pro Zug, z.B. be oder auto; leer = Hochdeutsch")
    parser.add_argument("--aus", type=Path, required=True, help="Ausgabe (JSONL), wird angehängt")
    args = parser.parse_args()
    args.aus.parent.mkdir(parents=True, exist_ok=True)
    with args.aus.open("a", encoding="utf-8") as aus:
        for datei in args.dateien:
            zeile = await zug(args.port, datei, args.dialekt)
            zeile["zeit"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            aus.write(json.dumps(zeile, ensure_ascii=False) + "\n")
            aus.flush()
            print(f"{datei.name}: {zeile['verhalten']} · {zeile['dialekt_quelle']} · {zeile['server_sekunden']} s", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
