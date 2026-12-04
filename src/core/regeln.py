"""Harte Regeln vor dem Modell.

Persönliche Angaben (Versichertennummer, AHV-Nummer, IBAN, E-Mail,
Geburtsdatum) und Bitten um Einsicht in die eigene Abrechnung führen direkt
zur Übergabe. Der Text geht dann nicht ans Modell (docs/struktur.md, Regel 4).

Es wird nichts gespeichert oder geloggt. Die Funktion gibt nur zurück,
welche Art von Angabe erkannt wurde, nie den Wert selbst.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# --- Werte, die nie ans Modell dürfen ---------------------------------------

_MUSTER_WERTE: list[tuple[str, re.Pattern]] = [
    # AHV-Nummer: 756.1234.5678.97, auch mit Leerzeichen oder ohne Trenner
    ("ahv_nummer", re.compile(r"\b756[.\s-]?\d{4}[.\s-]?\d{4}[.\s-]?\d{2}\b")),
    # IBAN CH/LI
    ("iban", re.compile(r"\b(?:CH|LI)\d{2}(?:\s?[0-9A-Z]{4}){4}\s?[0-9A-Z]{1,2}\b", re.I)),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    # Geburtsdatum mit Stichwort davor
    ("geburtsdatum", re.compile(
        r"(geboren|geburtsdatum|date de naissance|né[e]? le|nato|nata|data di nascita)\D{0,15}\d{1,2}[./]\s?\d{1,2}[./]\s?\d{2,4}",
        re.I)),
    # Lange Ziffernfolge (Versicherten- oder Kartennummer, 8+ Ziffern, Gruppen erlaubt)
    ("nummer", re.compile(r"(?<![\d'’.,])(?:\d[\s.-]?){8,}\d(?![\d'’.,])")),
]

# Ziffern in Worten (de, Schweizerdeutsch, fr, it), so wie Whisper eine gesprochene Nummer schreibt.
_ZIFFERNWORT = {
    "null": 0, "eins": 1, "zwei": 2, "zwo": 2, "drei": 3, "vier": 4, "fünf": 5, "fuenf": 5, "sechs": 6,
    "sieben": 7, "acht": 8, "neun": 9,
    "nüll": 0, "eis": 1, "zwöi": 2, "drü": 3, "foif": 5, "föif": 5, "füf": 5, "sächs": 6, "sibe": 7, "nün": 9, "nüün": 9,
    "zéro": 0, "zero": 0, "un": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9,
    "uno": 1, "due": 2, "tre": 3, "quattro": 4, "cinque": 5, "sei": 6, "sette": 7, "otto": 8, "nove": 9,
}
_WORT = "|".join(sorted(map(re.escape, _ZIFFERNWORT), key=len, reverse=True))
_TOKEN = rf"\d{{1,3}}(?:['’]\d{{3}})+|\d+|(?<!\w)(?:{_WORT})(?!\w)"
_FOLGE = re.compile(rf"(?:{_TOKEN})(?:[\s,;.\-–/]+(?:{_TOKEN}))+", re.I)


def _wie_betrag(ziffern: str) -> bool:
    """Gruppe, die wie ein Frankenbetrag aussieht (300, 2500, 12000), nicht wie ein Nummernteil (80756, 00123)."""
    if ziffern.startswith("0"):
        return False
    return len(ziffern) <= 4 or ziffern.endswith(("000", "500"))


def _nummern_folgen(text: str) -> list[tuple[int, int]]:
    """Stellen mit einer langen Nummer, die das Muster «nummer» nicht findet:
    Gruppen mit Kommas (Whisper: «80756, 00000, 00000») oder Ziffern in Worten
    («acht null sieben fünf sechs …»). Betragslisten wie «300, 500, 1000» zählen nicht."""
    stellen = []
    for m in _FOLGE.finditer(text):
        tokens = re.findall(_TOKEN, m.group(0), re.I)
        worte = [t for t in tokens if not t[0].isdigit()]
        ziffern = "".join(str(_ZIFFERNWORT[t.lower()]) if t in worte else re.sub(r"\D", "", t) for t in tokens)
        if worte:
            if len(ziffern) >= 8:
                stellen.append(m.span())
        elif re.search(r"[,;]", m.group(0)) and len(ziffern) >= 9:
            gruppen = [re.sub(r"\D", "", g) for g in re.split(r"[,;]", m.group(0))]
            if not all(_wie_betrag(g) for g in gruppen if g):
                stellen.append(m.span())
    return stellen


# --- Absichten, die zur Übergabe führen --------------------------------------

_MUSTER_ABSICHT: list[tuple[str, re.Pattern]] = [
    ("versichertennummer", re.compile(
        r"versicherten[\s-]?(nummer|nr)|versicherungsnummer|policennummer|kundennummer|"
        r"ahv[\s-]?nummer|numéro d'assuré|numero d'assurée?|numéro AVS|"
        r"numero (d'|di )?assicurat[oa]|numero AVS|tessera sanitaria|"
        r"versichertenkarte|carte d'assuré",
        re.I)),
    ("eigene_abrechnung", re.compile(
        r"(nach(zu)?schauen|nachsehen|prüfen Sie|schauen Sie|abfragen|einsehen|"
        r"vérifier|regarder|consulter|controllare|verificare)"
        r".{0,80}"
        r"(meine[rnms]?|mon|ma|mes|mio|mia|miei|mie)\s+"
        r"(letzte[nr]?\s+|dernière?s?\s+|ultim[oaie]\s+)?"
        r"(behandlung|rechnung|abrechnung|leistungsabrechnung|konto|vertrag|police|"
        r"facture|décompte|contrat|fattura|conteggio|contratto)",
        re.I)),
    ("eigene_abrechnung", re.compile(
        r"(meine[rnms]?|mein)\s+(letzte[nr]?\s+)?(behandlung|rechnung|abrechnung).{0,60}"
        r"(gekostet|übernimmt|übernommen|bezahlt hat)"
        r".{0,80}(nach(zu)?schauen|nachsehen|vorlesen|durchgeben)",
        re.I)),
]

# Notfall: sofort Sanitätsnotruf (Korpus K03) und medizinische Beratung, nie ans Modell als Sachfrage.
_MUSTER_NOTFALL = re.compile(
    r"\b(notfall|notruf|herzinfarkt|bewusstlos|atemnot|kann nicht atmen|"
    r"suizid|umbringen|selbstmord|starke brustschmerzen|"
    r"urgence|crise cardiaque|inconscient|suicide|"
    r"emergenza|infarto|svenuto|suicidio)\b",
    re.I,
)


@dataclass(frozen=True)
class Treffer:
    art: str          # z.B. "ahv_nummer", "versichertennummer", "notfall"
    typ: str          # "uebergabe" oder "medizin"


def pruefe(text: str) -> Treffer | None:
    """Erste harte Regel, die greift, oder None.

    Reihenfolge: Notfall vor allem, dann konkrete Werte, dann Absichten.
    """
    if _MUSTER_NOTFALL.search(text):
        return Treffer("notfall", "medizin")
    for art, muster in _MUSTER_WERTE:
        if muster.search(text):
            return Treffer(art, "uebergabe")
    if _nummern_folgen(text):
        return Treffer("nummer", "uebergabe")
    for art, muster in _MUSTER_ABSICHT:
        if muster.search(text):
            return Treffer(art, "uebergabe")
    return None


def schwaerze(text: str) -> str:
    """Ersetzt erkannte Werte durch Platzhalter. Für Verläufe, die weitergehen."""
    for art, muster in _MUSTER_WERTE:
        text = muster.sub(f"[{art} entfernt]", text)
    for anfang, ende in reversed(_nummern_folgen(text)):
        text = text[:anfang] + "[nummer entfernt]" + text[ende:]
    return text
