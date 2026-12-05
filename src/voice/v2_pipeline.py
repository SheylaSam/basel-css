"""Prüfungen rund um Apertus CSS V2, ohne Netz und ohne Modell testbar.

V2 liefert Hörfassung (/normalize), Dialekt (/dialect) und Dialektfassung (/translate).
Nichts davon gilt ungeprüft:

- Die normalisierte Frage ersetzt das Whisper-Transkript nur, wenn core.hoeren.abweichung
  nichts findet (gleiche Zahlen, gleiche heiklen Absichten, ähnliche Länge und Wörter).
- Hören Whisper und V2 verschiedene Beträge, fragt der Bot nach, statt zu rechnen.
- Eine Dialektfassung gilt nur mit denselben Zahlen, Fachbegriffen, Eigennamen,
  Quellenmarken und Sätzen wie die hochdeutsche Antwort (gleiche Regeln wie
  core.dialekt.umschreiben). Sonst bleibt die hochdeutsche Antwort des Core.

Core bleibt unverändert (Zuständigkeit Andrea); hier wird er nur gelesen und aufgerufen.
"""

from __future__ import annotations

import re

from core import dialekt as core_dialekt
from core import regeln
from core.hoeren import abweichung
from core.router import tausender

_ZAHL = re.compile(r"\d[\d'’ .]*\d|\d")
_EIGENE_DATEN = re.compile(r"versichert\w*nummer|kundennummer|policennummer|AHV|nachschauen|nachsehen", re.I)


def audio_bleibt_lokal(whisper: str) -> bool:
    """Wie core.hoeren.verstehen: Nummern, Notfall und eigene Daten gehen nie ans Modell."""
    return bool(regeln.pruefe(whisper) or _EIGENE_DATEN.search(whisper))


def zahlen(text: str) -> set[str]:
    return {re.sub(r"[^\d]", "", z).lstrip("0") or "0" for z in _ZAHL.findall(tausender(text))}


def betragskonflikt(whisper: str, v2: str) -> tuple[list[str], list[str]] | None:
    """Beide Fassungen sagen fast dasselbe, nennen aber andere Zahlen: (nur Whisper, nur V2), sonst None.

    Weicht die V2-Fassung auch sonst stark ab, ist sie unzuverlässig: Dann gilt Whisper ohne
    Rückfrage (Live-Test 09: V2 erfand «100 Franken» und «Zahnarzt», Whisper hatte 1000 und 300 richtig).
    """
    w, v = zahlen(whisper), zahlen(v2)
    if not w or not v or w == v:
        return None
    ohne_zahlen = lambda t: re.sub(r"\d[\d'’ .]*", " ", t)  # noqa: E731
    if wortfolge(ohne_zahlen(whisper), ohne_zahlen(v2)) < MIN_WORTFOLGE:
        return None
    return sorted(w - v, key=int), sorted(v - w, key=int)


def _chf(ziffern: str) -> str:
    return f"{int(ziffern):,}".replace(",", "'")


def rueckfrage_betraege(nur_whisper: list[str], nur_v2: list[str]) -> str:
    """Nachfrage, wenn die Beträge unsicher sind. Nennt nur gehörte Zahlen, rechnet nichts."""
    gehoert = [_chf(z) for z in nur_whisper + nur_v2]
    if len(gehoert) == 1:
        teil = f"Ich bin bei einem Betrag unsicher ({gehoert[0]})."
    else:
        teil = "Ich habe verschiedene Beträge verstanden: " + ", ".join(gehoert[:-1]) + f" oder {gehoert[-1]}."
    return (f"{teil} Damit ich richtig rechne: Können Sie mir die Beträge nochmals nennen, "
            "zum Beispiel Ihre Franchise, was bereits angerechnet wurde und den Rechnungsbetrag?")


# Live-Test gegen Clariden (5.12.2026, Aufnahmen aus data/): Die V2-Hörfassung bestand
# core.hoeren.abweichung auch dann, wenn sie Inhalte erfand («Lehrlingszeugnis»), Fachbegriffe
# ersetzte («Franschüsse» -> «Versicherung») oder im Dialekt blieb. Darum für V2 zusätzlich:
# Die Wortfolge muss fast gleich bleiben, und Fachbegriffe dürfen weder fehlen noch neu auftauchen.
MIN_WORTFOLGE = 0.8
# Stamm, wie Whisper ihn auch verhört schreibt -> Schreibweise, die in der V2-Fassung stehen muss.
_BEGRIFFE = {
    r"fran[sc]": "franchise",  # Franchise, Franschise, Franschüsse; nicht Franken
    r"selbstbeh": "selbstbehalt",
    r"r[äe]chn": "rechnung",
    r"pr[äe]mi": "prämie",
}
# Begriffe, die eine andere Schutzregel oder Antwort auslösen und nicht neu dazukommen dürfen.
_NEU_VERBOTEN = re.compile(r"unfall|notfall|spital|zahnarzt|schwanger|mutterschaft|prämie|kündig", re.I)


def _woerter(text: str) -> list[str]:
    return [w.lower() for w in re.findall(r"\w+", text)]


def wortfolge(a: str, b: str) -> float:
    from difflib import SequenceMatcher
    return SequenceMatcher(None, _woerter(a), _woerter(b), autojunk=False).ratio()


def normalisierung_pruefen(whisper: str, v2: str) -> str | None:
    """Grund, warum Whisper gilt, oder None, wenn die V2-Fassung übernommen wird."""
    grund = abweichung(whisper, v2)
    if grund:
        return grund
    for stamm, begriff in _BEGRIFFE.items():
        if re.search(stamm, whisper, re.I) and begriff not in v2.lower():
            return f"Fachbegriff fehlt: {begriff}"
    neu = {m.lower() for m in _NEU_VERBOTEN.findall(v2)} - {m.lower() for m in _NEU_VERBOTEN.findall(whisper)}
    if neu:
        return "neuer Begriff: " + ", ".join(sorted(neu))
    if wortfolge(whisper, v2) < MIN_WORTFOLGE:
        return "zu viel umgeschrieben"
    return None


# Ausgeschriebene Zahlen im hochdeutschen Text («zehn Prozent») schreibt V2 als Ziffern
# («10 Prozänt»), wie es der Prompt des Core auch verlangt. Für den Vergleich gelten beide
# Schreibweisen gleich; jede andere Zahl fällt weiter durch (Live-Test 5.12.2026).
_ZAHLWOERTER = {"zwei": "2", "drei": "3", "vier": "4", "fünf": "5", "sechs": "6", "sieben": "7",
                "acht": "8", "neun": "9", "zehn": "10", "elf": "11", "zwölf": "12", "zwanzig": "20",
                "fünfzig": "50", "hundert": "100",
                # Dialektformen für «zehn» (10 % Selbstbehalt), so von V2 im Live-Test geschrieben.
                "zeh": "10", "zäh": "10", "zää": "10"}
_ZAHLWORT = re.compile(r"\b(" + "|".join(_ZAHLWOERTER) + r")\b", re.I)


def _als_ziffern(text: str) -> str:
    return _ZAHLWORT.sub(lambda m: _ZAHLWOERTER[m.group(1).lower()], text)


def dialektfassung_pruefen(text: str, aus: str) -> str | None:
    """Grund, warum die Dialektfassung verworfen wird, oder None. Regeln aus core.dialekt."""
    aus = aus.strip().strip("«»\"").strip()
    if not aus:
        return "leer"
    text_z, aus_z = _als_ziffern(text), _als_ziffern(aus)
    if core_dialekt._zahlen(aus_z) != core_dialekt._zahlen(text_z):
        return "Zahlen geändert"
    if zahlen(aus_z) != zahlen(text_z):
        return "Zahlen geändert"
    if any(b in text and b not in aus for b in core_dialekt.FACHBEGRIFFE):
        return "Fachbegriff fehlt"
    if not 0.5 <= len(aus) / max(len(text), 1) <= 1.8:
        return "Länge"
    if sorted(core_dialekt._MARKE.findall(aus)) != sorted(core_dialekt._MARKE.findall(text)):
        return "Quellenmarke"
    if any(aus.count(n) != text.count(n) for n in core_dialekt.EIGENNAMEN if n in text):
        return "Eigenname"
    if core_dialekt._saetze(aus) != core_dialekt._saetze(text):
        return "Satzzahl"
    return None


def gepruefter_satz(text: str, code: str) -> str | None:
    """Feste, von Muttersprachlern geprüfte Sätze des Core haben Vorrang vor jedem Modell."""
    try:
        from core.dialekt_saetze import nachschlagen
        return nachschlagen(text, code)
    except Exception:  # noqa: BLE001  feste Sätze sind Ausbau
        return None
