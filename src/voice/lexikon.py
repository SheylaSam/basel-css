"""Optionale Anbindung des Dialekt-Lexikons (Idiotikon, Sprachatlas) für die Technikansicht.

Liest die lokale Datei lexicon.sqlite, die scripts/dialect_retriever.py baut
(datasets/dialect_lexicon/README.md). Offline, nur lesend, ohne Embedding-Modell und
ohne Netz: Kundentexte gehen an keine API.

Alle Belege sind historisch und ungeprüft (validation_status historical_unverified,
modern_usage_verified false). Darum erscheinen sie nur als Hinweis mit Quelle und
Lizenz in der Technikansicht. Sie gehen weder in die Antwort noch an ein Modell.
Lizenz: CC BY-SA 4.0 (Schweizerisches Idiotikon; Sprachatlas der deutschen Schweiz).
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

REGION = {"bs": "basel", "be": "bern", "ag": "aargau", "zh": "zuerich", "vs": "wallis", "lu": "innerschweiz"}
LIZENZ = "CC BY-SA 4.0"
# Fachbegriffe und Füllwörter bringen keine sinnvollen Belege.
_STOPP = {"franchise", "selbstbehalt", "prämie", "grundversicherung", "css", "chf", "franken",
          "die", "der", "das", "und", "oder", "sie", "ihre", "ihr", "ist", "sind", "wird", "werden",
          "von", "mit", "für", "auf", "bei", "den", "dem", "des", "ein", "eine", "einen", "nicht",
          "auch", "noch", "nur", "wenn", "dann", "als", "wie", "zum", "zur", "aus", "nach", "pro"}


class Lexikon:
    def __init__(self, pfad: str | Path, max_belege: int = 3):
        self.pfad = Path(pfad)
        if not self.pfad.is_file():
            raise ValueError(f"Lexikon nicht gefunden: {self.pfad} (bauen mit python3 scripts/dialect_retriever.py)")
        self.max_belege = max_belege

    def belege(self, text: str, dialekt: str) -> list[dict]:
        region = REGION.get(dialekt)
        woerter = [w for w in dict.fromkeys(re.findall(r"[^\W\d_]{4,}", text or "")) if w.lower() not in _STOPP][:12]
        if not region or not woerter:
            return []
        abfrage = " OR ".join('"' + w.replace('"', "") + '"' for w in woerter)
        sql = ("SELECT entries.data FROM entries_fts JOIN entries ON entries_fts.rowid = entries.rowid "
               "WHERE entries_fts MATCH ? AND entries.region = ? LIMIT ?")
        with sqlite3.connect(f"file:{self.pfad}?mode=ro", uri=True) as db:
            zeilen = db.execute(sql, (abfrage, region, self.max_belege)).fetchall()
        aus = []
        for (roh,) in zeilen:
            eintrag = json.loads(roh)
            aus.append({
                "lemma": str(eintrag.get("lemma_de") or "")[:80],
                "variant": str(eintrag.get("variant") or "")[:80],
                "region": region,
                "place": str(eintrag.get("municipality") or "")[:80] or None,
                "source": eintrag.get("source_url") if str(eintrag.get("source_url") or "").startswith("https://") else None,
                "status": "historisch, ungeprüft",
                "license": LIZENZ,
            })
        return aus
