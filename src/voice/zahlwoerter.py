"""Zahlen für eine Dialektstimme ausschreiben.

Die Piper-Dialektstimmen bekommen ihre Lautschrift von espeak (Deutsch). Ziffern liest
die Stimme darum hochdeutsch («eintausend»), ausgeschrieben bleibt sie im Dialekt («dausig»).

`zahlwoerter.json` enthält pro Dialekt die Wörter in der Schreibweise für die Stimme,
nicht für die Anzeige: getrennt geschrieben, weil espeak in «sibehundert» das h verschluckt,
und ohne «y», das espeak als «ü» liest. Eine Zahl wird nur ersetzt, wenn alle ihre Wörter
unter «geprueft» stehen, also jemand sie mit dieser Stimme gehört hat. Sonst bleibt die
Ziffer stehen wie bisher.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)


def lade_tabellen(pfad: Path) -> dict[str, dict]:
    """Tabellen laden. Fehlt die Datei oder ist sie kaputt, bleiben alle Ziffern stehen,
    statt dass der ganze Voice-Server (auch Standardstimme) nicht startet."""
    try:
        tabellen = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError) as fehler:
        log.warning("Zahlwörter nicht geladen (%s: %s), Ziffern bleiben stehen.", pfad.name, fehler)
        return {}
    if not isinstance(tabellen, dict):
        log.warning("Zahlwörter nicht geladen (%s ist kein Objekt), Ziffern bleiben stehen.", pfad.name)
        return {}
    return tabellen


TABELLEN: dict[str, dict] = lade_tabellen(Path(__file__).with_name("zahlwoerter.json"))

# Ganze Zahlen von 0 bis 999'999. Nicht: Dezimalzahlen (12.50, 2.500), führende Nullen, «A4».
_GANZE_ZAHL = re.compile(r"(?<![\w.,'’])(?:0|[1-9]\d{0,5})(?![\w'’]|[.,]\d)")


def _unter_tausend(n: int, t: dict) -> list[str]:
    hunderter, rest = divmod(n, 100)
    woerter = []
    if hunderter:
        woerter += ([] if hunderter == 1 else [t["einer"][hunderter]]) + [t["hundert"]]
    if 10 <= rest < 20:
        woerter.append(t["zehn_bis_neunzehn"][rest - 10])
    elif rest >= 20:
        zehner, einer = divmod(rest, 10)
        if einer:
            woerter.append(t["einer_vor_zehner"][einer])
        woerter.append(t["zehner"][zehner])
    elif rest:
        woerter.append(t["einer"][rest])
    return woerter


def _woerter(n: int, t: dict) -> list[str]:
    if n == 0:
        return [t["einer"][0]]
    tausender, rest = divmod(n, 1000)
    woerter = []
    if tausender:
        woerter += ([] if tausender == 1 else _unter_tausend(tausender, t)) + [t["tausend"]]
    return woerter + _unter_tausend(rest, t)


def ausschreiben(text: str, tabelle: dict) -> str:
    """Ganze Zahlen im Text durch die Dialektwörter ersetzen, soweit alle Wörter freigegeben sind."""
    frei = set(tabelle["geprueft"])

    def ersetzen(treffer: re.Match) -> str:
        woerter = _woerter(int(treffer.group(0)), tabelle)
        return " ".join(woerter) if frei.issuperset(woerter) else treffer.group(0)

    return _GANZE_ZAHL.sub(ersetzen, text)
