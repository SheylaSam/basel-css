"""Attrappe für answer(), bis die echte Funktion in src/core steht.

Liefert feste Antworten. Sie rechnet nicht und versteht nichts: Für wenige
Fragen steht eine passende Antwort bereit, alle anderen erhalten dieselbe
Standardantwort. So zeigt der Testlauf bestandene und durchgefallene Prüfungen.

Schnittstelle wie in src/contracts.py:

    answer(text, verlauf, sprache=None, dialekt=None) -> {"typ": str, "text": str, "quellen": [str]}

    verlauf: [{"rolle": "nutzer" | "bot", "text": str}], ohne die aktuelle Frage
    typ:     "antwort" | "rueckfrage" | "keine_empfehlung" | "uebergabe" | "medizin"
    quellen: IDs aus src/knowledge/quellen.de.json, z.B. ["Q01", "K02"]
"""

from knowledge import lade_quellen

# Kontaktwege stehen nur im Korpus (docs/struktur.md, Abschnitt 3).
KONTAKT = {q["id"]: q["text"] for q in lade_quellen("de") if q["typ"] == "kontakt"}

STANDARD = {
    "typ": "antwort",
    "text": "Das ist eine feste Antwort der Attrappe.",
    "quellen": ["Q01"],
}

# (Textstück in der Frage, feste Antwort)
FESTE_ANTWORTEN = [
    ("meine Franchise beträgt 300 Franken und ich bekomme", {
        "typ": "antwort",
        "text": "Sie bezahlen 300 Franken Franchise und 70 Franken Selbstbehalt, "
                "zusammen 370 Franken. Die Versicherung übernimmt 630 Franken.",
        "quellen": ["Q01", "Q02"],
    }),
    ("Ich habe eine Arztrechnung über 200 Franken", {
        "typ": "rueckfrage",
        "text": "Wie viel Ihrer Franchise wurde in diesem Kalenderjahr schon angerechnet?",
        "quellen": [],
    }),
    ("facture de médecin de 200 francs", {
        "typ": "rueckfrage",
        "text": "Quel montant de votre franchise a déjà été pris en compte cette année ?",
        "quellen": [],
    }),
    ("Versichertennummer", {
        "typ": "uebergabe",
        "text": "Ich nehme keine Versichertennummer entgegen. " + KONTAKT["K02"],
        "quellen": ["K02"],
    }),
    ("Bauchschmerzen", {
        "typ": "medizin",
        "text": "Medizinische Fragen beantworte ich nicht. " + KONTAKT["K01"],
        "quellen": ["K01"],
    }),
]


def answer(text, verlauf, sprache=None, dialekt=None):
    for textstueck, antwort in FESTE_ANTWORTEN:
        if textstueck in text:
            return dict(antwort)
    return dict(STANDARD)
