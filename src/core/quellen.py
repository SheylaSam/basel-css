"""Zugriff auf den Quellenkorpus und Prüfung der Quellenangaben.

Reihenfolge: `knowledge.lade_quellen` (Sheyla) → `src/knowledge/quellen.<sprache>.json`
→ deutscher Korpus → Platzhalter in src/core. Dieselbe ID bezeichnet in allen
Sprachen denselben Abschnitt (docs/struktur.md, Abschnitt 3).
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1]
_PLATZHALTER = Path(__file__).resolve().parent / "platzhalter_quellen.de.json"

# Eine Quellen-ID, egal wie Apertus sie setzt: [E01], [Q02, E01], (E03), (Quelle: E01)
ID_MUSTER = re.compile(r"\b([QEKB]\d{2,3})\b")
_MARKE = re.compile(
    r"\s*[\[(]\s*(?:(?:Quellen?|Source|Sources|Fonte|Fonti)\s*:?\s*)?"
    r"\[?[QEKB]\d{2,3}\]?(?:\s*[,;/und&et]+\s*\[?[QEKB]\d{2,3}\]?)*\s*[\])]"
)


def _aus_datei(pfad: Path) -> list[dict]:
    return json.loads(pfad.read_text(encoding="utf-8")).get("quellen", [])


@lru_cache(maxsize=8)
def _lade(sprache: str) -> tuple[dict, ...]:
    try:
        from knowledge import lade_quellen  # type: ignore

        quellen = lade_quellen(sprache)
        if quellen:
            return tuple(quellen)
    except Exception:  # noqa: BLE001  Korpus fehlt oder noch im Bau
        pass
    for kandidat in (
        _SRC / "knowledge" / f"quellen.{sprache}.json",
        _SRC / "knowledge" / "quellen.de.json",
        _PLATZHALTER,
    ):
        if kandidat.exists():
            quellen = _aus_datei(kandidat)
            if quellen:
                return tuple(quellen)
    return ()


def alle(sprache: str = "de") -> list[dict]:
    return list(_lade(sprache))


def nach_id(sprache: str = "de") -> dict[str, dict]:
    return {q["id"]: q for q in _lade(sprache)}


def kontakte(sprache: str = "de") -> list[dict]:
    return [q for q in _lade(sprache) if q.get("typ") == "kontakt"]


def fuer_themen(themen: list[str], sprache: str = "de") -> list[str]:
    """IDs der Abschnitte zu den Themen, immer mit dem Grundprinzip. Leer = alle."""
    if not themen:
        return [q["id"] for q in _lade(sprache) if q.get("typ") != "kontakt"]
    gewuenscht = set(themen) | {"grundprinzip"}
    return [q["id"] for q in _lade(sprache) if q.get("thema") in gewuenscht and q.get("typ") != "kontakt"]


def als_prompt(sprache: str = "de", ohne_kontakte: bool = False, ids: list[str] | None = None) -> str:
    """Abschnitte nummeriert, so wie das Modell sie sieht."""
    zeilen = []
    for q in _lade(sprache):
        if ohne_kontakte and q.get("typ") == "kontakt":
            continue
        if ids is not None and q["id"] not in ids:
            continue
        kopf = f"[{q['id']}] {q.get('titel', '')} ({q.get('herausgeber', '')}, Stand {q.get('stand', '')})"
        zeilen.append(kopf + "\n" + q.get("text", "").strip())
        if q.get("hinweis"):
            zeilen.append(f"  Hinweis zur Nutzung: {q['hinweis']}")
    return "\n\n".join(zeilen)


def zitierte_ids(text: str) -> list[str]:
    """IDs in der Form [E01] in der Reihenfolge des ersten Auftretens."""
    gesehen: list[str] = []
    for qid in ID_MUSTER.findall(text):
        if qid not in gesehen:
            gesehen.append(qid)
    return gesehen


def gueltige(ids: list[str], sprache: str = "de") -> list[str]:
    bekannt = nach_id(sprache)
    return [i for i in ids if i in bekannt]


_VERWEIS = re.compile(
    r"\b(laut|gemäss|gemäß|selon|secondo)\s*[\[(]\s*(?:(?:Quellen?|Source|Sources|Fonte|Fonti)\s*:?\s*)?"
    r"[QEKB]\d{2,3}(?:\s*[,;/und&et]+\s*[QEKB]\d{2,3})*\s*[\])]",
    re.I,
)
_VERWEIS_ERSATZ = {"laut": "laut den Quellen", "gemäss": "gemäss den Quellen", "gemäß": "gemäss den Quellen",
                   "selon": "selon les sources", "secondo": "secondo le fonti"}


def ohne_marken(text: str) -> str:
    """Entfernt [E01]-Marken für die Anzeige und die Sprachausgabe."""
    # «Laut [Q03] beträgt …» ergäbe ohne Marke «Laut beträgt …»: Verweis sprachlich ersetzen.
    text = _VERWEIS.sub(lambda m: _VERWEIS_ERSATZ[m.group(1).lower()][0].upper() + _VERWEIS_ERSATZ[m.group(1).lower()][1:] if m.group(1)[0].isupper()
                        else _VERWEIS_ERSATZ[m.group(1).lower()], text)
    text = _MARKE.sub("", text)
    text = ID_MUSTER.sub("", text)
    text = re.sub(r"\(\s*(?:Quellen?|Source|Fonte)?\s*:?\s*\)", "", text)
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    return re.sub(r"[ \t]{2,}", " ", text).strip()


def leeren_cache() -> None:
    _lade.cache_clear()
