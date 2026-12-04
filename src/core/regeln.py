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
    for art, muster in _MUSTER_ABSICHT:
        if muster.search(text):
            return Treffer(art, "uebergabe")
    return None


def schwaerze(text: str) -> str:
    """Ersetzt erkannte Werte durch Platzhalter. Für Verläufe, die weitergehen."""
    for art, muster in _MUSTER_WERTE:
        text = muster.sub(f"[{art} entfernt]", text)
    return text
