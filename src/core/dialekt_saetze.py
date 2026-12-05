"""Geprüfte Dialektsätze nachschlagen statt live umschreiben.

`dialekt_saetze.json` hat pro Satz die hochdeutsche Fassung und die Dialekte.
Beträge sind Lücken wie {p}; der Code setzt die Zahlen aus der Antwort ein.
Ein Dialekt kommt erst zum Einsatz, wenn sein Kürzel unter «geprueft» steht,
also jemand den Satz gelesen hat, der den Dialekt spricht.
"""

from __future__ import annotations

import functools
import json
import re
from pathlib import Path

SAETZE: dict[str, dict] = json.loads(Path(__file__).with_name("dialekt_saetze.json").read_text(encoding="utf-8"))

_LUECKE = re.compile(r"\{(\w+)\}")
_BETRAG = r"\d[\d'’]*(?:\.\d+)?"


# Felder eines Eintrags, die keine Dialektfassung sind.
KEINE_FASSUNG = {"de", "geprueft", "vorschlag", "unsicher"}


def luecken(text: str) -> list[str]:
    return sorted(_LUECKE.findall(text))


@functools.lru_cache(maxsize=None)
def _muster(vorlage: str) -> re.Pattern:
    teile = _LUECKE.split(vorlage)  # abwechselnd Text und Name der Lücke
    gesehen: set[str] = set()
    regex = ""
    for i, t in enumerate(teile):
        if i % 2 == 0:
            regex += re.escape(t)
        elif t in gesehen:  # dieselbe Lücke zweimal («Franchise von {f} … Franchise von {f}»): gleicher Betrag
            regex += f"(?P={t})"
        else:
            gesehen.add(t)
            regex += f"(?P<{t}>{_BETRAG})"
    return re.compile(regex + r"(?:\s+|$)")


def zerlegen(text: str) -> list[tuple[str, dict[str, str]]] | None:
    """Die Antwort als Folge von (Satzname, Beträge). None, sobald ein Teil nicht in der Datei steht."""
    muster = {name: _muster(satz["de"]) for name, satz in SAETZE.items()}
    text, pos, teile = text.strip(), 0, []
    while pos < len(text):
        for name, m in muster.items():
            if treffer := m.match(text, pos):
                teile.append((name, treffer.groupdict()))
                pos = treffer.end()
                break
        else:
            return None
    return teile or None


def nachschlagen(text: str, dialekt: str) -> str | None:
    """Die ganze Antwort im Dialekt, oder None, wenn ein Satz fehlt oder nicht geprüft ist."""
    teile = zerlegen(text)
    if not teile or any(dialekt not in SAETZE[name]["geprueft"] for name, _ in teile):
        return None
    return " ".join(SAETZE[name][dialekt].format(**betraege) for name, betraege in teile)
