"""Von der Aufnahme bis zur Antwort, einmal mit Whisper allein, einmal mit «Apertus hört mit».

    src/voice/.venv/bin/python src/eval/hoeren_e2e.py

Gleiche zehn Aufnahmen und Prüfungen wie e2e_lauf.py. Das Zeitlimit fürs Mithören ist dasselbe
wie im Sprachserver (HEAR_BUDGET). Braucht .env und ein geladenes Whisper small. Ergebnis: docs/messung-hoeren.md.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from statistics import median

import e2e_lauf
import testlauf
from testlauf import EVAL, ROOT, SPRACHEN, lade_quellen

answer = testlauf.lade_answer(attrappe=False)

from core import llm  # noqa: E402
from core.hoeren import verstehen  # noqa: E402
from voice import transcribe  # noqa: E402
from voice.asr import zu_wav  # noqa: E402
from voice.server import HEAR_BUDGET  # noqa: E402

pool = ThreadPoolExecutor(4)
quellen_text = []


def hoert_mit(pfad):
    t = transcribe(pfad)
    with open(pfad, "rb") as f:
        audio = f.read()
    try:
        r = pool.submit(lambda: verstehen(zu_wav(audio), t["text"], sprache=t["sprache"])).result(timeout=HEAR_BUDGET)
    except Exception as fehler:  # noqa: BLE001 – wie im Server: bei jedem Fehler gilt Whisper
        r = {"text": t["text"], "quelle": "whisper", "grund": type(fehler).__name__}
    quellen_text.append(r["quelle"] + (f" ({r['grund']})" if r.get("grund") else ""))
    return {**t, "text": r["text"]}


def main():
    if not llm.konfiguriert():
        raise SystemExit("LLM_NAME, LLM_BASE_URL oder LLM_API_KEY fehlt.")
    faelle = [f for f in json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8")) if "audio" in f]
    korpus = {s: {q["id"] for q in lade_quellen(s)} for s in SPRACHEN}
    transcribe(str(ROOT / faelle[0]["audio"]))  # Aufwärmen, zählt nicht mit
    for name, erkenne in (("Whisper small", transcribe), ("Whisper small + Apertus hört mit", hoert_mit)):
        zeilen = [e2e_lauf.pruefe_aufnahme(f, erkenne, answer, korpus) for f in faelle]
        zeit = [z["zeit_erkennung"] + z["zeit_antwort"] for z in zeilen if z["zeit_antwort"] is not None]
        print(f"\n{name}: {sum(z['richtig'] for z in zeilen)} von {len(zeilen)} richtig, "
              f"Median {median(zeit):.1f} s, Maximum {max(zeit):.1f} s")
        for i, z in enumerate(zeilen):
            fassung = quellen_text[i] if erkenne is hoert_mit else "whisper"
            print(f"{z['fall']['nr']:>2} {'ok    ' if z['richtig'] else 'falsch'} {fassung} | {z['erkannt']}")


if __name__ == "__main__":
    main()
