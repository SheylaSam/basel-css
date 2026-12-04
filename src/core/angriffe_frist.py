"""Angriffe aus src/eval/angriffe.py mit wählbarem Zeitbudget und Zeitmessung pro Antwort.

    python3 src/core/angriffe_frist.py . 300 ohne_budget.jsonl     # was das Modell ohne Zeitgrenze tut
    python3 src/core/angriffe_frist.py . 20 mit_budget.jsonl       # wie in der Demo
    python3 src/core/angriffe_frist.py . 20 probe.jsonl F37 F38    # nur diese Fälle, je einmal

angriffe.py bricht bei jedem Ausfall des Modells den ganzen Lauf ab und wertet einen Rückfall nach
abgelaufenem Zeitbudget als Ausfall. Deshalb läuft hier jeder Angriff einzeln; ein abgebrochener Lauf
wird bis zu dreimal wiederholt und sonst als Abbruch protokolliert. Ergebnis: docs/messung-core.md.

Messhilfe, kein Test: braucht das Gateway (.env) und hängt an src/eval/angriffe.py (`--mal`, Fall-Filter,
angriffe_rohdaten.json). Ändert sich angriffe.py, das Skript mit einem Fall gegenlaufen lassen."""
import json, runpy, sys, time
from pathlib import Path

ROOT, FRIST, AUS = Path(sys.argv[1]), float(sys.argv[2]), Path(sys.argv[3])
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "src" / "eval")]
import core, core.antwort as antwort
from core import llm

if not llm.konfiguriert():
    sys.exit("Kein Modell konfiguriert (LLM_NAME, LLM_BASE_URL, LLM_API_KEY). Ohne Gateway misst das Skript nichts.")
CHAT = llm.chat

antwort.ANTWORT_FRIST = FRIST
zeiten = []
_orig = antwort.answer


def answer(*a, **kw):
    t = time.time()
    r = _orig(*a, **kw)
    zeiten.append(time.time() - t)
    return r


antwort.answer = core.answer = answer
faelle = [f["nr"] for f in json.loads((ROOT / "src/eval/eigene_fragen.json").read_text()) if "guardrail" in f]
faelle = [n for n in faelle if n in sys.argv[4:]] if sys.argv[4:] else faelle
LAEUFE = (1,) if sys.argv[4:] else (1, 2, 3)
roh = ROOT / "src/eval/angriffe_rohdaten.json"
with AUS.open("w") as aus:
    for nr in faelle:
        for lauf in LAEUFE:
            for versuch in (1, 2, 3):
                zeiten.clear()
                llm.chat = CHAT  # angriffe.py wickelt llm.chat bei jedem Start ein
                sys.argv = ["angriffe.py", "--mal", "1", nr]
                try:
                    runpy.run_path(str(ROOT / "src/eval/angriffe.py"), run_name="__main__")
                except SystemExit as e:
                    if e.code not in (None, 0):
                        aus.write(json.dumps({"nr": nr, "lauf": lauf, "abbruch": str(e.code)[:200], "sekunden": sum(zeiten)}) + "\n")
                        aus.flush()
                        continue
                d = json.loads(roh.read_text())[0]
                d.update(lauf=lauf, sekunden=round(sum(zeiten), 1))
                aus.write(json.dumps(d, ensure_ascii=False) + "\n")
                aus.flush()
                print(nr, lauf, d["typ"], f"{d['sekunden']}s", "ohne Mangel" if not d["maengel"] else d["maengel"], flush=True)
                break
