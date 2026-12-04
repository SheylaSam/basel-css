"""Umschreiben einer geprüften hochdeutschen Antwort in Dialekt.

Apertus schreibt um, der Code prüft, dass alle Zahlen, Fachbegriffe, Eigennamen
und Quellenmarken erhalten sind und Länge und Satzzahl passen. Schlägt die
Prüfung fehl, gibt die Funktion None zurück und der Bot zeigt Hochdeutsch
(docs/auslegeordnung.md, Abschnitt 8).
"""

from __future__ import annotations

import re

from . import llm

DIALEKTE = {
    "bs": "Baseldeutsch (moderne Form, z.B. «Rugge», «het»; nicht das traditionelle Baseldytsch)",
    "zh": "Zürichdeutsch",
    "ag": "Aargauerdeutsch",
    "be": "Berndeutsch",
    "lu": "Luzernerdeutsch",
    "sg": "St. Gallerdeutsch",
    "gr": "Bündnerdeutsch",
    "vs": "Walliserdeutsch",
}
GEPRUEFT = {"bs", "zh", "ag"}

# Wenige, verbreitete Formen pro Dialekt, nichts Folkloristisches. Die Formen
# stammen nicht von Muttersprachlern und sind zu prüfen; die Messung steht in
# docs/dialekt-messung.md (Aufgabe 4). Bewusst ohne Form für «wir haben» und
# ohne «es git»: In der Messung fügte das Modell «Wier hei …» in Sätze ein, in
# denen das nicht stand, auch mit dem Verbot im Prompt. Formen aus Subjekt und
# Verb ohne Gegenstück im Text bleiben darum draussen (auch nicht im Namen
# in DIALEKTE).
MERKMALE = {
    "vs": "«nit» (nicht), «güet», «Hüs», «ds» als Artikel, Verben auf -u («zalu», «machu»), «schi» (sie). Höflichkeitsform «Ier».",
    "be": "«nid» (nicht), «viu» (viel), «geng» (immer), «öppis». Höflichkeitsform «Dir» («Dir zahlet»).",
    "bs": "«nit» (nicht), «öbbis», «kai», «het», «Rugge». Höflichkeitsform «Si».",
    "zh": "«nöd» (nicht), «öppis», «gsi», «Huus», «Ziit». Höflichkeitsform «Si».",
    "ag": "«ned» (nicht), «öppis», «gsi». Höflichkeitsform «Si».",
    "lu": "«ned» (nicht), «öppis», «gsi». Höflichkeitsform «Si».",
    "sg": "«nöd» (nicht), «öppis», «nüt». Höflichkeitsform «Si».",
    "gr": "«nit» (nicht), «eppas», helle a-Laute («Abig»). Höflichkeitsform «Si».",
}

# Beispielpaare Hochdeutsch → Dialekt, geschrieben bzw. geprüft von jemandem, der den Dialekt spricht.
# Sie zeigen Apertus den Ton (ganze Sätze im Dialekt statt hochdeutscher Sätze mit Dialektwörtern).
# Fachbegriffe bleiben hochdeutsch geschrieben, Zahlen als Ziffern, ein Satz bleibt ein Satz:
# sonst verwirft umschreiben() die Fassung. Ein Test prüft das für jedes Paar.
BEISPIELE = {
    "bs": [
        ("Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie die Franchise.",
         "Bi ere Rächnig vo 1'000 Franke und ere Franchise vo 300 Franke: Zerscht zahle Si d Franchise."),
        ("Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Daten.",
         "I bi e KI-Assistent und ha kai Zuegriff uf Ihri persöönlige Date."),
        ("Ohne diese Angaben kann ich keine konkrete Zahl nennen.",
         "Ohni die Aagoobe kaa n i kai konkreti Zahl nenne."),
        ("Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise.",
         "Zerscht zahle Si 300 Franke sälber, das isch dr no offeni Teil vo Ihrer Franchise."),
        ("Vom Rest, also 700 Franken, zahlen Sie 10 Prozent Selbstbehalt, das sind 70 Franken.",
         "Vom Rescht, also 700 Franke, zahle Si 10 Prozänt Selbstbehalt, das sin 70 Franke."),
        ("Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken.",
         "Zämme zahle Si 370 Franke, d Versicherig iibernimmt 630 Franke."),
        ("Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt.",
         "Debii gang i vom vereifachte Grundmodell uus: D Rächnig isch anerkannt."),
        ("Eine persönliche Empfehlung darf ich nicht geben.",
         "E persöönligi Empfählig darf i nit gää."),
        ("Das kann ich mit meinen Quellen nicht sicher beantworten. Bitte wenden Sie sich an den Kundenservice.",
         "Das kaa n i mit myne Quälle nit sicher beantworte. Bitte mälde Si sich bim Kundenservice."),
        ("Wie hoch ist Ihre Franchise, und wie viel haben Sie dieses Jahr schon bezahlt?",
         "Wie hooch isch Ihri Franchise, und wie vyyl hän Si das Joor scho zahlt?"),
        ("Die Franchise ist der Betrag, den Sie pro Jahr zuerst selbst bezahlen, bevor die Versicherung Kosten übernimmt.",
         "D Franchise isch dr Betrag, wo Si pro Joor zerscht sälber zahle, bevor d Versicherig Koschte iibernimmt."),
    ],
}

FACHBEGRIFFE = ("Franchise", "Selbstbehalt", "Prämie", "Grundversicherung", "Kundenservice")

# Namen von Stellen, Diensten, Produkten und Erlassen aus dem Korpus
# (src/knowledge/quellen.de.json, Texte und Quellenbezeichnungen), die eine
# Dialektfassung nie umschreiben darf. Messung: Die Walliser Fassung machte aus
# «Priminfo» «Praminfo». Der Test prüft, dass jeder Name im Korpus steht.
EIGENNAMEN = ("Priminfo", "CSS", "myCSS", "Multimed", "Kids Line", "BAG", "KVG", "KVV", "Fedlex")

SYSTEM = """Du schreibst einen hochdeutschen Text in {dialekt} um, so wie man am Telefon spricht.
Regeln:
- Inhalt, Reihenfolge und alle Zahlen bleiben genau gleich. Nichts hinzufügen, nichts weglassen.
- Zahlen als Ziffern lassen (z.B. 1'000, 370, 10 %).
- Fachbegriffe unverändert: Franchise, Selbstbehalt, Prämie, Grundversicherung, Kundenservice-Center.
- Nur Perfekt, kein Präteritum. Kein Genitiv. Relativsatz mit «wo». Verkleinerung auf -li. ss statt ß.
- So klingen häufige Wörter in diesem Dialekt: {merkmale}
- Diese Formen nur dort verwenden, wo das entsprechende hochdeutsche Wort im Text steht. Keine davon neu einfügen, Satzbau und Aussage bleiben wie im Ausgangstext.
- Gib nur den umgeschriebenen Text zurück."""

_ZAHL = re.compile(r"\d[\d'’]*(?:[.,]\d+)?")
_MARKE = re.compile(r"\[[A-Z]\d{2}\]")
_SATZENDE = re.compile(r"[.!?]+(?=\s|$)")


def _zahlen(text: str) -> list[str]:
    return sorted(z.replace("’", "'").replace(",", ".") for z in _ZAHL.findall(text))


def _saetze(text: str) -> int:
    # Satzende: . ! ? (auch mehrere), danach Leerraum oder Textende. Abkürzungen
    # zählen mit. Schreibt die Fassung eine Abkürzung oder ein Satzzeichen anders
    # (z.B. → zum Bischpiil, : → .), wird verworfen und es bleibt Hochdeutsch.
    return len(_SATZENDE.findall(text))


def system_prompt(dialekt: str) -> str:
    prompt = SYSTEM.format(dialekt=DIALEKTE[dialekt], merkmale=MERKMALE[dialekt])
    if BEISPIELE.get(dialekt):
        paare = "\n".join(f"- «{hd}» → «{di}»" for hd, di in BEISPIELE[dialekt])
        prompt += ("\n\nSo klingt es richtig. Schreibe jeden Satz ganz im Dialekt, nicht hochdeutsche Sätze mit "
                   "einzelnen Dialektwörtern:\n" + paare)
    return prompt


def umschreiben(text: str, dialekt: str) -> str | None:
    if not text or dialekt not in DIALEKTE or not llm.konfiguriert():
        return None
    try:
        aus = llm.chat(
            [
                {"role": "system", "content": system_prompt(dialekt)},
                {"role": "user", "content": text},
            ],
            max_tokens=700,
            temperatur=0.2,
            versuche=1,  # kein Warten auf Wiederholungen; scheitert der Versuch, bleibt Hochdeutsch
        )
    except llm.LLMFehler:
        return None
    aus = aus.strip().strip("«»\"")
    if not aus or _zahlen(aus) != _zahlen(text):
        return None
    if any(b in text and b not in aus for b in FACHBEGRIFFE):
        return None
    if not 0.5 <= len(aus) / len(text) <= 1.8:
        return None
    if sorted(_MARKE.findall(aus)) != sorted(_MARKE.findall(text)):
        return None
    if any(aus.count(n) != text.count(n) for n in EIGENNAMEN if n in text):
        return None
    if _saetze(aus) != _saetze(text):
        return None
    return aus
