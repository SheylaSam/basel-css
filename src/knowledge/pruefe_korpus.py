"""Prüft alle vorhandenen Korpus-Dateien.

Aufruf:  python src/knowledge/pruefe_korpus.py
Rückgabewert 0, wenn alles stimmt, sonst 1. Braucht nur die Standardbibliothek.
"""
import json
import sys
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
PFLICHTFELDER = ("id", "thema", "typ", "titel", "text", "wortlaut",
                 "herausgeber", "stand", "url", "lizenz")
TEXTFELDER = ("id", "thema", "typ", "titel", "text", "herausgeber", "stand", "url", "lizenz")


def pruefe_datei(pfad):
    """Gibt (fehler, ids) für eine Sprachdatei zurück."""
    fehler = []
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"kein gültiges JSON: {e}"], set()
    if not isinstance(daten, dict) or "meta" not in daten or "quellen" not in daten:
        return ['Aufbau muss { "meta": {...}, "quellen": [...] } sein'], set()
    meta, quellen = daten["meta"], daten["quellen"]
    lizenzen = meta.get("lizenzen", {}) if isinstance(meta, dict) else {}
    if not lizenzen:
        fehler.append("meta.lizenzen fehlt oder ist leer")
    sprache = pfad.name.split(".")[1]
    if isinstance(meta, dict) and meta.get("sprache") != sprache:
        fehler.append(f"meta.sprache ist {meta.get('sprache')!r}, erwartet {sprache!r}")
    if not isinstance(quellen, list) or not quellen:
        return fehler + ["quellen ist keine Liste oder leer"], set()
    ids = []
    for nr, q in enumerate(quellen, 1):
        if not isinstance(q, dict):
            fehler.append(f"Eintrag {nr}: kein Objekt")
            continue
        name = q.get("id", f"Eintrag {nr}")
        for feld in PFLICHTFELDER:
            if feld not in q:
                fehler.append(f"{name}: Pflichtfeld {feld!r} fehlt")
        for feld in TEXTFELDER:
            if feld in q and (not isinstance(q[feld], str) or not q[feld].strip()):
                fehler.append(f"{name}: Feld {feld!r} ist leer oder kein Text")
        if "wortlaut" in q and not isinstance(q["wortlaut"], bool):
            fehler.append(f"{name}: 'wortlaut' muss true oder false sein")
        if "lizenz" in q and q["lizenz"] not in lizenzen:
            fehler.append(f"{name}: Lizenz {q['lizenz']!r} steht nicht in meta.lizenzen")
        if "id" in q:
            ids.append(q["id"])
    doppelt = sorted({i for i in ids if ids.count(i) > 1})
    if doppelt:
        fehler.append("doppelte IDs: " + ", ".join(doppelt))
    return fehler, set(ids)


def main():
    dateien = sorted(ORDNER.glob("quellen.*.json"))
    if not dateien:
        print("Keine Korpus-Datei gefunden.")
        return 1
    ok = True
    ids_pro_sprache = {}
    for pfad in dateien:
        fehler, ids = pruefe_datei(pfad)
        ids_pro_sprache[pfad.name] = ids
        if fehler:
            ok = False
            print(f"FEHLER  {pfad.name}")
            for f in fehler:
                print(f"   - {f}")
        else:
            print(f"OK      {pfad.name}: {len(ids)} Abschnitte")
    alle = set().union(*ids_pro_sprache.values())
    for name, ids in ids_pro_sprache.items():
        fehlt = sorted(alle - ids)
        if fehlt:
            ok = False
            print(f"FEHLER  {name}: IDs fehlen gegenüber den anderen Sprachen: {', '.join(fehlt)}")
    if ok and len(ids_pro_sprache) > 1:
        print(f"OK      ID-Mengen stimmen in {len(ids_pro_sprache)} Sprachen überein")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
