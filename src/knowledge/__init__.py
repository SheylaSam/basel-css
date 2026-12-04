"""Quellenkorpus des CSS-Voicebots.

Eine Datei pro Sprache: quellen.de.json, quellen.fr.json, quellen.it.json.
Aufbau: { "meta": {...}, "quellen": [...] }. Die IDs bezeichnen in allen
Sprachen denselben Abschnitt. Braucht nur die Standardbibliothek.
"""
import json
from pathlib import Path

_ORDNER = Path(__file__).resolve().parent
SPRACHEN = ("de", "fr", "it")


def _lade_datei(sprache="de"):
    if sprache not in SPRACHEN:
        raise ValueError(
            f"Unbekannte Sprache {sprache!r}. Erlaubt sind: {', '.join(SPRACHEN)}."
        )
    pfad = _ORDNER / f"quellen.{sprache}.json"
    if not pfad.is_file():
        raise FileNotFoundError(f"Korpus-Datei fehlt: {pfad}")
    with pfad.open(encoding="utf-8") as f:
        return json.load(f)


def lade_quellen(sprache="de"):
    """Gibt die Liste der Quellenabschnitte der gewählten Sprache zurück."""
    return _lade_datei(sprache)["quellen"]


def lade_meta(sprache="de"):
    """Gibt die Metadaten (Stand, Lizenzen, Hinweis) der Sprachdatei zurück."""
    return _lade_datei(sprache)["meta"]
