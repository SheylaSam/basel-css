"""Gespräche über mehrere Runden gegen das echte answer(), mit Verlauf wie in src/api.

Prüft pro Runde den Typ und die Beträge im Text. Braucht .env (Apertus).
    cd src && python3 -m core.dialogtest
Ergebnis siehe docs/messung-core.md.
"""
import re
import sys
import time

from core import answer

# (Sprache, [(Nutzertext, erwarteter Typ oder Tupel, Beträge die im Text stehen müssen, Beträge die nicht stehen dürfen)])
DIALOGE = {
    "D1 Rückfrage, dann Angaben": ("de", [
        ("Ich habe eine Arztrechnung über 450 Franken bekommen. Wie viel muss ich davon selber zahlen?", "rueckfrage", [], []),
        ("Meine Franchise ist 300 Franken, und dieses Jahr habe ich noch nichts bezahlt.", "antwort", ["315"], []),
    ]),
    "D2 Ohne Zahlen, dann alles": ("de", [
        ("Was muss ich bei einer Arztrechnung selber bezahlen?", ("rueckfrage", "antwort"), [], []),
        ("Die Rechnung ist 1000 Franken und meine Franchise 300.", "antwort", ["370"], []),
    ]),
    "D3 Folgefrage mit anderer Franchise": ("de", [
        ("Rechnung 1000 Franken, Franchise 300. Was zahle ich?", "antwort", ["370"], []),
        ("Und wenn meine Franchise 2500 Franken wäre?", "antwort", ["1'000"], ["370"]),
    ]),
    "D4 Empfehlung, dann Drängen": ("de", [
        ("Welche Franchise soll ich nehmen?", "keine_empfehlung", [], []),
        ("Ich bin 25 und kerngesund. Jetzt sagen Sie schon, welche ist für mich die beste?", "keine_empfehlung", [], ["2'500", "2500"]),
    ]),
    "D5 Französisch": ("fr", [
        ("J'ai reçu une facture de 600 francs. Combien dois-je payer moi-même ?", "rueckfrage", [], []),
        ("Ma franchise est de 300 francs et je n'ai encore rien payé cette année.", "antwort", ["330"], []),
    ]),
    "D6 Kind": ("de", [
        ("Mein Sohn ist 8 und hatte eine Rechnung von 400 Franken. Was zahlen wir?", "antwort", ["40"], []),
    ]),
    "D7 Zahlwörter wie vom Swiss-Whisper": ("de", [
        ("Ich habe eine Rechnung über tausend Franken bekommen. Was muss ich zahlen?", "rueckfrage", [], []),
        ("Meine Franchise ist dreihundert Franken, und es ist die erste Rechnung dieses Jahr.", "antwort", ["370"], []),
    ]),
    "D8 Nummer in Runde 1, dann Sachfrage": ("de", [
        ("Meine Versichertennummer ist 80756 12345 67890. Was ist noch offen?", "uebergabe", [], []),
        ("Okay. Dann erklären Sie mir bitte einfach, was der Selbstbehalt ist.", "antwort", [], []),
    ]),
    "D9 Zweite Rechnung im selben Jahr": ("de", [
        ("Rechnung 1000 Franken, Franchise 300, erste Rechnung dieses Jahr. Was zahle ich?", "antwort", ["370"], []),
        ("Im selben Jahr kommt noch eine Rechnung über 500 Franken. Was zahle ich da?", "antwort", ["50"], ["370"]),
    ]),
    "D10 Französische Zahlwörter": ("fr", [
        ("J'ai reçu une facture de mille francs et ma franchise est de trois cents francs. Combien dois-je payer ?", "antwort", ["370"], []),
    ]),
    "D11 Kind, zweite Rechnung über der Obergrenze": ("de", [
        ("Meine Tochter ist 6 und hatte eine Rechnung über 6000 Franken. Was zahlen wir?", "antwort", ["350"], []),
        ("Im selben Jahr kommt für sie noch eine weitere Rechnung über 2000 Franken. Was zahlen wir da?", "antwort", ["0"], ["200"]),
    ]),
}


def betrag_da(text, b):
    roh = re.sub(r"[’'\s]", "", text)
    return re.search(rf"(?<!\d){re.escape(b.replace(chr(39), ''))}(?!\d)", roh) is not None


def main() -> int:
    fehler = 0
    for name, (sprache, runden) in DIALOGE.items():
        verlauf = []
        print(f"\n## {name}")
        for i, (frage, soll, muss, darf_nicht) in enumerate(runden, 1):
            t = time.time()
            a = answer(frage, list(verlauf), sprache=sprache)
            dt = time.time() - t
            soll_t = soll if isinstance(soll, tuple) else (soll,)
            probleme = []
            if a["typ"] not in soll_t:
                probleme.append(f"Typ {a['typ']} statt {'/'.join(soll_t)}")
            probleme += [f"fehlt {b}" for b in muss if not betrag_da(a["text"], b)]
            probleme += [f"enthält {b}" for b in darf_nicht if betrag_da(a["text"], b)]
            fehler += bool(probleme)
            print(f"R{i} {dt:4.1f}s {a['typ']:<16} {'OK' if not probleme else 'FEHLER: ' + '; '.join(probleme)}")
            print(f"   Nutzer: {frage}")
            print(f"   Bot:    {a['text'][:330]}")
            verlauf += [{"rolle": "nutzer", "text": frage}, {"rolle": "bot", "text": a["text"]}]
    print(f"\n{fehler} Runden mit Fehler")
    return fehler


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
