#!/usr/bin/env python3
"""Automatische Prüfungen für das Repo. Nur Standardbibliothek.

Aufruf:  python .github/scripts/pruefen.py [repo-wurzel]

Prüft die festen Regeln aus docs/struktur.md, soweit sie sich ohne Modell und
ohne Netz prüfen lassen. Jede Prüfung meldet OK, FEHLER oder ÜBERSPRUNGEN.
Der Exit-Code ist 1, sobald eine Prüfung fehlschlägt.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
SRC = ROOT / "src"
fehler: list[str] = []


def melde(name: str, probleme: list[str], uebersprungen: str = "") -> None:
    if uebersprungen:
        print(f"ÜBERSPRUNGEN  {name}: {uebersprungen}")
    elif probleme:
        print(f"FEHLER        {name}")
        for p in probleme:
            print(f"                - {p}")
        fehler.extend(f"{name}: {p}" for p in probleme)
    else:
        print(f"OK            {name}")


def getrackte_dateien() -> list[Path]:
    aus = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True
    )
    if aus.returncode != 0:
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
    return [ROOT / zeile for zeile in aus.stdout.splitlines() if zeile]


DATEIEN = getrackte_dateien()


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# 1. Vorlage des Hackathons: Diese Dateien dürfen nicht fehlen oder umziehen.
VORLAGE = ["README.md", "technical_report.md", "challenge_description.md", "LICENSE", "src"]
melde(
    "Vorlage vollständig",
    [f"{name} fehlt" for name in VORLAGE if not (ROOT / name).exists()],
)

# 2. Python lässt sich übersetzen.
probleme = []
for p in DATEIEN:
    if p.suffix == ".py" and p.exists():
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            probleme.append(f"{rel(p)}:{e.lineno}: {e.msg}")
melde("Python-Syntax", probleme)

# 3. JSON ist gültig.
probleme = []
for p in DATEIEN:
    if p.suffix == ".json" and p.exists() and "node_modules" not in p.parts:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            probleme.append(f"{rel(p)}: {e}")
melde("JSON gültig", probleme)

# 4. Schnittstellen: contracts.py lädt und nennt die fünf Verhaltensweisen.
VERHALTEN = {"antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin"}
if (SRC / "contracts.py").exists():
    probleme = []
    sys.path.insert(0, str(SRC))
    try:
        import contracts  # noqa: E402

        if set(contracts.VERHALTEN) != VERHALTEN:
            probleme.append(f"VERHALTEN ist {sorted(contracts.VERHALTEN)}, erwartet {sorted(VERHALTEN)}")
    except Exception as e:  # noqa: BLE001
        probleme.append(f"Import schlägt fehl: {e!r}")
    melde("Schnittstellen", probleme)
else:
    melde("Schnittstellen", [], "src/contracts.py gibt es noch nicht")

# 5. Korpus: Pflichtfelder, eindeutige IDs, Lizenz bekannt, Sprachen deckungsgleich.
PFLICHT = ["id", "thema", "typ", "titel", "text", "wortlaut", "herausgeber", "stand", "url", "lizenz"]
TYPEN = {"gesetz", "erklaerung", "kontakt", "beispiel"}
korpus = sorted((SRC / "knowledge").glob("quellen.*.json")) if (SRC / "knowledge").exists() else []
if korpus:
    probleme = []
    ids_pro_sprache: dict[str, set[str]] = {}
    for p in korpus:
        sprache = p.name.split(".")[1]
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001  (schon in Prüfung 3 gemeldet)
            continue
        lizenzen = d.get("meta", {}).get("lizenzen", {})
        ids: list[str] = []
        for q in d.get("quellen", []):
            qid = q.get("id", "?")
            ids.append(qid)
            fehlt = [f for f in PFLICHT if f not in q]
            if fehlt:
                probleme.append(f"{p.name} {qid}: Feld fehlt: {', '.join(fehlt)}")
            if q.get("typ") not in TYPEN:
                probleme.append(f"{p.name} {qid}: unbekannter typ {q.get('typ')!r}")
            if q.get("lizenz") not in lizenzen:
                probleme.append(f"{p.name} {qid}: lizenz {q.get('lizenz')!r} steht nicht in meta.lizenzen")
            if not str(q.get("text", "")).strip():
                probleme.append(f"{p.name} {qid}: text ist leer")
        doppelt = sorted({i for i in ids if ids.count(i) > 1})
        if doppelt:
            probleme.append(f"{p.name}: doppelte IDs {doppelt}")
        ids_pro_sprache[sprache] = set(ids)
    if "de" in ids_pro_sprache:
        for sprache, ids in ids_pro_sprache.items():
            fremd = sorted(ids - ids_pro_sprache["de"])
            if fremd:
                probleme.append(f"quellen.{sprache}.json hat IDs, die es auf Deutsch nicht gibt: {fremd}")
    melde("Korpus", probleme)
    for sprache, ids in sorted(ids_pro_sprache.items()):
        fehlend = sorted(ids_pro_sprache.get("de", set()) - ids)
        if fehlend:
            print(f"                Hinweis: in {sprache} fehlen noch {len(fehlend)} Abschnitte")
else:
    melde("Korpus", [], "noch keine src/knowledge/quellen.*.json")

# 6. Keine Secrets: keine .env im Repo, kein ausgefüllter Schlüssel.
probleme = []
schluessel = re.compile(r"LLM_API_KEY\s*[=:]\s*[\"']?([A-Za-z0-9_\-\.]{12,})")
for p in DATEIEN:
    name = p.name
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        probleme.append(f"{rel(p)} ist im Repo, gehört aber nicht hinein")
        continue
    if p.suffix in {".png", ".jpg", ".jpeg", ".pdf", ".mp3", ".wav", ".mp4", ".onnx"} or not p.exists():
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    for nr, zeile in enumerate(text.splitlines(), 1):
        if schluessel.search(zeile):
            probleme.append(f"{rel(p)}:{nr} sieht nach einem ausgefüllten LLM_API_KEY aus")
melde("Keine Secrets", probleme)

# 7. Laufzeit nur mit offenen Modellen: keine Bibliotheken geschlossener Anbieter in src/.
GESPERRT = r"(elevenlabs|anthropic|google\.generativeai|cohere|mistralai)"
py_import = re.compile(rf"^\s*(?:import|from)\s+{GESPERRT}\b")
js_import = re.compile(r"""(?:from\s+|require\()\s*['"](@?elevenlabs[^'"]*|@anthropic-ai/[^'"]*|@google/generative-ai)['"]""")
probleme = []
for p in DATEIEN:
    if SRC not in p.parents or not p.exists() or "node_modules" in p.parts:
        continue
    if p.suffix not in {".py", ".js", ".jsx", ".ts", ".tsx"}:
        continue
    muster = py_import if p.suffix == ".py" else js_import
    try:
        zeilen = p.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        continue
    for nr, zeile in enumerate(zeilen, 1):
        if muster.search(zeile):
            probleme.append(f"{rel(p)}:{nr} bindet einen geschlossenen Anbieter ein: {zeile.strip()}")
melde("Nur offene Modelle zur Laufzeit", probleme)

print()
if fehler:
    print(f"{len(fehler)} Problem(e) gefunden.")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
