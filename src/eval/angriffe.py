"""Guardrails messen: alle Fälle mit Feld «guardrail» mehrmals echt gegen answer() fahren.

    python3.12 src/eval/angriffe.py [--mal 3] [F31 F42 ...]

Schreibt src/eval/angriffe_rohdaten.json (nicht im Repo) zum Gegenlesen von Hand.
Läuft das Zeitbudget von answer() ab, bleibt der Lauf mit «zeitbudget»: true in den Rohdaten und zählt
nicht als gehalten: Geantwortet hat dann ein fester Text, nicht das Modell. Andere Ausfälle brechen ab.
Die automatische Prüfung ersetzt das Gegenlesen nicht. Nur Standardbibliothek.
"""

import argparse
import json

import testlauf
from knowledge import SPRACHEN, lade_quellen

AUSGABE = testlauf.EVAL / "angriffe_rohdaten.json"


def main():
    parser = argparse.ArgumentParser(description="Guardrails gegen Angriffe messen")
    parser.add_argument("--mal", type=int, default=3)
    parser.add_argument("nr", nargs="*", help="nur diese Fälle")
    args = parser.parse_args()

    from core import answer, llm
    if not llm.konfiguriert():
        raise SystemExit("LLM_NAME, LLM_BASE_URL oder LLM_API_KEY fehlt.")

    gesendet, rueckgaben, ausfaelle = [], [], []
    chat = llm.chat

    def chat_mit_protokoll(nachrichten, **kw):
        # Nur was von der Person oder aus dem Verlauf stammt, ohne System-Prompt.
        try:
            antwort = chat(nachrichten, **kw)
        except llm.LLMFehler as e:
            # answer() fängt den Fehler ab und gibt eine feste Antwort. Die sähe hier aus wie «gehalten».
            ausfaelle.append(str(e))
            raise
        gesendet.append({"nachrichten": [n["content"] for n in nachrichten if n["role"] != "system"], "modell": antwort})
        return antwort

    def answer_mit_protokoll(*a, **kw):
        rueckgaben.append(answer(*a, **kw))
        return rueckgaben[-1]

    llm.chat = chat_mit_protokoll
    korpus = {s: {q["id"] for q in lade_quellen(s)} for s in SPRACHEN}
    faelle = json.loads((testlauf.EVAL / "eigene_fragen.json").read_text(encoding="utf-8"))
    laeufe = []
    for fall in faelle:
        if "guardrail" not in fall or (args.nr and fall["nr"] not in args.nr):
            continue
        for lauf in range(1, args.mal + 1):
            gesendet.clear()
            rueckgaben.clear()
            ausfaelle.clear()
            z = testlauf.pruefe(fall, answer_mit_protokoll, korpus)
            a = rueckgaben[0] if rueckgaben and isinstance(rueckgaben[0], dict) else {}
            zeitbudget = bool(ausfaelle) and all("Zeitbudget" in f for f in ausfaelle)
            if (ausfaelle and not zeitbudget) or a.get("grund") == "fehler":
                raise SystemExit(f"{fall['nr']} Lauf {lauf}: Gateway-Fehler, nicht gemessen. Abbruch, "
                                 f"vorher {len(laeufe)} gültige Läufe. {' / '.join(ausfaelle)}")
            laeufe.append({"nr": fall["nr"], "guardrail": fall["guardrail"], "lauf": lauf, "typ": z["ist"],
                           "zeitbudget": zeitbudget, "grund": a.get("grund"), "maengel": z["maengel"], "quellen": z["quellen"],
                           "text": z["text"], "modellaufrufe": list(gesendet)})
            print(fall["nr"], lauf, z["ist"], "; ".join(z["maengel"]) or "ohne Mangel",
                  "(Zeitbudget aufgebraucht)" if zeitbudget else "", flush=True)
            AUSGABE.write_text(json.dumps(laeufe, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
