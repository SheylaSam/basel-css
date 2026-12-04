"""Umschreiben einer geprüften hochdeutschen Antwort in Dialekt.

Apertus schreibt um, der Code prüft, dass alle Zahlen erhalten sind.
Schlägt die Prüfung fehl, gibt die Funktion None zurück und der Bot zeigt
Hochdeutsch (docs/auslegeordnung.md, Abschnitt 8).
"""

from __future__ import annotations

import re

from . import llm

DIALEKTE = {
    "bs": "Baseldeutsch (moderne Form, z.B. «Rugge», «het», «mir händ»; nicht das traditionelle Baseldytsch)",
    "zh": "Zürichdeutsch",
    "ag": "Aargauerdeutsch",
    "be": "Berndeutsch",
    "lu": "Luzernerdeutsch",
    "sg": "St. Gallerdeutsch",
    "gr": "Bündnerdeutsch",
    "vs": "Walliserdeutsch",
}
GEPRUEFT = {"bs", "zh", "ag"}

SYSTEM = """Du schreibst einen hochdeutschen Text in {dialekt} um, so wie man am Telefon spricht.
Regeln:
- Inhalt, Reihenfolge und alle Zahlen bleiben genau gleich. Nichts hinzufügen, nichts weglassen.
- Zahlen als Ziffern lassen (z.B. 1'000, 370, 10 %).
- Fachbegriffe unverändert: Franchise, Selbstbehalt, Prämie, Grundversicherung, Kundenservice-Center.
- Nur Perfekt, kein Präteritum. Kein Genitiv. Relativsatz mit «wo». Verkleinerung auf -li. ss statt ß.
- Typische Formen: Huus, Ziit, guet, nöd/nid, isch, händ/hän, mir, öppis.
- Gib nur den umgeschriebenen Text zurück."""

_ZAHL = re.compile(r"\d[\d'’]*(?:[.,]\d+)?")


def _zahlen(text: str) -> list[str]:
    return sorted(z.replace("’", "'").replace(",", ".") for z in _ZAHL.findall(text))


def umschreiben(text: str, dialekt: str) -> str | None:
    if dialekt not in DIALEKTE or not llm.konfiguriert():
        return None
    try:
        aus = llm.chat(
            [
                {"role": "system", "content": SYSTEM.format(dialekt=DIALEKTE[dialekt])},
                {"role": "user", "content": text},
            ],
            max_tokens=700,
            temperatur=0.2,
        )
    except llm.LLMFehler:
        return None
    aus = aus.strip().strip("«»\"")
    if not aus or _zahlen(aus) != _zahlen(text):
        return None
    return aus
