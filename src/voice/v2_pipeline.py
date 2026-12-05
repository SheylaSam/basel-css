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
    """Beide Fassungen nennen Zahlen, aber nicht dieselben: (nur Whisper, nur V2), sonst None."""
    w, v = zahlen(whisper), zahlen(v2)
    if not w or not v or w == v:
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


def normalisierung_pruefen(whisper: str, v2: str) -> str | None:
    """Grund, warum Whisper gilt, oder None, wenn die V2-Fassung übernommen wird."""
    return abweichung(whisper, v2)


def dialektfassung_pruefen(text: str, aus: str) -> str | None:
    """Grund, warum die Dialektfassung verworfen wird, oder None. Regeln aus core.dialekt."""
    aus = aus.strip().strip("«»\"").strip()
    if not aus:
        return "leer"
    if core_dialekt._zahlen(aus) != core_dialekt._zahlen(text):
        return "Zahlen geändert"
    if zahlen(aus) != zahlen(text):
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
