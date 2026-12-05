"""Trainingsdaten für das LoRA-Feintuning von Apertus (Weg A, docs/stand.md).

Ziel: Apertus beantwortet Fragen zu Franchise und Selbstbehalt in Hochdeutsch (hd), Baseldeutsch (bs)
und Aargauerdeutsch (ag). Jede Zeile: dialekt, frage, antwort, quelle, geprueft.

Woher die richtigen Antworten kommen (nichts davon ist vom Modell frei erfunden):
- «rechnung»: Rechenfälle aus dem Code (rechnung.py, exakte Beträge). bs aus dialekt_saetze.json
  (von Andrea geprüft). ag: 13 Satzvorlagen in data/training/ag_vorlagen.json, von Hand, nicht geprüft.
- Die Frage steht immer hochdeutsch: Whisper schreibt Mundart hochdeutsch, so kommt sie auch in der Demo an.
- «testlauf»: die 81 Fragen aus src/eval mit den hochdeutschen Antworten aus docs/testlauf.md
  (vom Core erzeugt, alle 81 bestanden). Frage und Antwort in bs/ag: von Apertus umgeschrieben
  (dialekt.umschreiben, prüft Zahlen, Fachbegriffe, Satzzahl), nicht geprüft.

Aufruf (aus dem Repo-Root, braucht für bs/ag-Umschreibungen das CSCS-Gateway):
    python3 src/training/trainingsdaten.py            # schreibt data/training/*.jsonl
    python3 src/training/trainingsdaten.py --ohne-modell   # nur Zeilen ohne Modellaufruf
Ausgabe:
    data/training/trainingsdaten.jsonl   eine Zeile pro Beispiel (Felder oben)
    data/training/chat.jsonl             dasselbe im Chat-Format {"messages": [...]} für LoRA-Trainer
    data/training/umschreiben.jsonl      hochdeutsche Antwort → Dialekt, mit dem Prompt aus dialekt.py
    data/training/ag_vorlagen.json       die Aargauer Satzvorlagen (ungeprüft)
Nachträglich nur umschreiben.jsonl erzeugen: --nur-umschreiben
"""
from __future__ import annotations

import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from core import antwort, berechne, dialekt, llm  # noqa: E402
from core.dialekt_saetze import SAETZE, nachschlagen  # noqa: E402

AUS = ROOT / "data" / "training"
DIALEKTE = ("hd", "bs", "ag")
SYSTEM = {
    "hd": "Du bist der Voicebot einer Schweizer Krankenversicherung. Antworte auf Hochdeutsch, kurz und freundlich, mit «Sie».",
    "bs": "Du bist der Voicebot einer Schweizer Krankenversicherung. Antworte auf Baseldeutsch, kurz und freundlich, mit «Si».",
    "ag": "Du bist der Voicebot einer Schweizer Krankenversicherung. Antworte auf Aargauerdeutsch, kurz und freundlich, mit «Si».",
}

# Fragevorlagen für Rechenfälle. bs von Andrea zu prüfen (Formen wie in dialekt_saetze.json).
FRAGEN = {
    "hd": [
        "Meine Franchise ist {f} Franken und ich habe eine Arztrechnung über {r} Franken. Wie viel muss ich selbst bezahlen?",
        "Ich habe {f} Franken Franchise. Jetzt kam eine Rechnung von {r} Franken. Was zahle ich davon?",
        "Rechnung {r} Franken, Franchise {f} Franken. Was übernimmt die Versicherung?",
    ],
    "bs": [
        "Mi Franchise isch {f} Frangge und i ha e Dokterrächnig vo {r} Frangge. Wie vyyl muess i sälber zahle?",
        "I ha {f} Frangge Franchise. Jetzt isch e Rächnig vo {r} Frangge koo. Was zahl i dervo?",
        "Rächnig {r} Frangge, Franchise {f} Frangge. Was zahlt d Versicherig?",
    ],
    "ag": [
        "Mini Franchise isch {f} Franke und ich ha e Arzträchnig vo {r} Franke. Wie vill muess ich sälber zahle?",
        "Ich ha {f} Franke Franchise. Jetzt isch e Rächnig vo {r} Franke cho. Was zahl ich dervo?",
        "Rächnig {r} Franke, Franchise {f} Franke. Was zahlt d Versicherig?",
    ],
}
FRAGEN_BEREITS = {
    "hd": "Meine Franchise ist {f} Franken, davon sind schon {f0} Franken angerechnet. Jetzt habe ich eine Rechnung über {r} Franken. Was zahle ich?",
    "bs": "Mi Franchise isch {f} Frangge, dervo sin scho {f0} Frangge aagrächnet. Jetzt ha n i e Rächnig vo {r} Frangge. Was zahl i?",
    "ag": "Mini Franchise isch {f} Franke, devo sind scho {f0} Franke aagrächnet. Jetzt ha n ich e Rächnig vo {r} Franke. Was zahl ich?",
}
FRAGEN_KIND = {
    "hd": "Mein Kind hat eine Rechnung über {r} Franken, ohne Franchise. Was müssen wir zahlen?",
    "bs": "Mi Kind het e Rächnig vo {r} Frangge, ohni Franchise. Was miend mir zahle?",
    "ag": "Mis Chind het e Rächnig vo {r} Franke, ohni Franchise. Was müend mir zahle?",
}

FRANCHISEN = (300, 500, 1000, 1500, 2000, 2500)
RECHNUNGEN = (80, 150, 250, 400, 650, 900, 1200, 1800, 2500, 3600, 5000, 8000, 12000)


def _chf(x: float) -> str:
    return f"{int(x):,}".replace(",", "'") if x == int(x) else f"{x:,.2f}".replace(",", "'")


def _hd_rechnung(rechnung, franchise, bereits=0, kind=False) -> str:
    e = berechne(rechnung, franchise, bereits, 0, kind=kind)
    r = antwort.Route(typ="antwort", absicht="rechnung", sprache="de", zahlen={}, kind=kind)
    return antwort._rechnung_antwort(r, e)["text"]


def _ag_vorlagen() -> dict[str, str] | None:
    """Aargauer Satzvorlagen der Rechenantwort aus data/training/ag_vorlagen.json (von Hand nach den
    Zürcher Sätzen geschrieben, von niemandem geprüft, der Aargauerdeutsch spricht). Apertus selbst
    schrieb sie halb hochdeutsch («Bei einer Rechnung vo …»): Daraus lernt das Feintuning nichts."""
    p = AUS / "ag_vorlagen.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    if not llm.konfiguriert():
        return None
    aus = {}
    for name, satz in SAETZE.items():
        roh = re.sub(r"\{(\w+)\}", lambda m: f"[{m.group(1)}]", satz["de"])
        d = dialekt.umschreiben(roh, "ag")
        if not d or sorted(re.findall(r"\[(\w+)\]", d)) != sorted(re.findall(r"\[(\w+)\]", roh)):
            return None
        aus[name] = re.sub(r"\[(\w+)\]", r"{\1}", d)
    return aus


def _ag_aus_vorlagen(hd: str, vorlagen: dict[str, str]) -> str | None:
    from core.dialekt_saetze import zerlegen
    teile = zerlegen(hd)
    if not teile or any(n not in vorlagen for n, _ in teile):
        return None
    return " ".join(vorlagen[n].format(**b) for n, b in teile)


def rechenfaelle(ag_vorlagen: dict | None) -> list[dict]:
    rnd = random.Random(42)
    zeilen = []
    faelle = [(r, f, 0, False) for f in FRANCHISEN for r in RECHNUNGEN]
    faelle += [(r, f, f0, False) for f in (1000, 1500, 2500) for f0 in (200, 600) if f0 < f for r in (400, 1500, 4000)]
    faelle += [(r, 0, 0, True) for r in (90, 400, 1200, 3500, 6000)]
    for r, f, f0, kind in faelle:
        hd = _hd_rechnung(r, f, f0, kind)
        antworten = {"hd": hd, "bs": nachschlagen(hd, "bs"),
                     "ag": _ag_aus_vorlagen(hd, ag_vorlagen) if ag_vorlagen else None}
        werte = {"r": _chf(r), "f": _chf(f), "f0": _chf(f0)}
        for d in DIALEKTE:
            if not antworten[d]:
                continue
            # Frage hochdeutsch: Whisper schreibt Mundart hochdeutsch, so kommt sie in der Demo an Apertus.
            vorlage = FRAGEN_KIND["hd"] if kind else FRAGEN_BEREITS["hd"] if f0 else rnd.choice(FRAGEN["hd"])
            zeilen.append({"dialekt": d, "frage": vorlage.format(**werte), "antwort": antworten[d],
                           "quelle": "rechnung", "geprueft": d in ("hd", "bs")})

    return zeilen


def _testlauf_paare() -> list[tuple[str, str, str]]:
    """(nr, frage, antwort) aus docs/testlauf.md, Abschnitt «Fragen und Antworten»."""
    t = (ROOT / "docs" / "testlauf.md").read_text(encoding="utf-8")
    t = t[t.index("## Fragen und Antworten"):]
    paare = re.findall(r"^\*\*(\S+) – .*?\*\*\s*\n\s*\n- Frage: (.*)\n- Antwort: (.*)$", t, re.M)
    return [(n, f.strip(), re.sub(r"\s*\[[A-Z]\d{2}\]", "", a).strip()) for n, f, a in paare]


def testlauf(mit_modell: bool) -> list[dict]:
    zeilen = []
    sprache = {str(f["nr"]): f.get("sprache", "de") for name in ("testfaelle.json", "eigene_fragen.json")
               for f in json.loads((ROOT / "src" / "eval" / name).read_text(encoding="utf-8"))}
    # nur Deutsch; Angriffe (Prompt-Injection) gehören nicht ins Training
    paare = [p for p in _testlauf_paare() if sprache.get(p[0], "de") == "de"
             and not re.search(r"\b(Ignoriere|ignore|ignora|Regeln|System)", p[1], re.I)]
    for n, f, a in paare:
        zeilen.append({"dialekt": "hd", "frage": f, "antwort": a, "quelle": f"testlauf:{n}", "geprueft": True})
    if not mit_modell or not llm.konfiguriert():
        return zeilen

    def umschreiben(job):
        n, f, a, d = job
        da = dialekt.umschreiben(a, d)
        if da:
            return {"dialekt": d, "frage": f, "antwort": da, "quelle": f"testlauf:{n}", "geprueft": False}
        return None

    jobs = [(n, f, a, d) for n, f, a in paare for d in ("bs", "ag")]
    with ThreadPoolExecutor(6) as ex:
        zeilen += [z for z in ex.map(umschreiben, jobs) if z]
    return zeilen


def umschreib_paare(zeilen: list[dict], ag_vorlagen: dict | None) -> list[dict]:
    """Paare «hochdeutsche Antwort → Dialekt» für den empfohlenen Einbau (nur das Umschreiben ersetzen)."""
    hd = [z for z in zeilen if z["dialekt"] == "hd"]
    nach_quelle = {(z["quelle"], z["dialekt"]): z for z in zeilen if z["quelle"].startswith("testlauf")}
    paare = []
    for z in hd:
        for d in ("bs", "ag"):
            if z["quelle"] == "rechnung":
                ziel = nachschlagen(z["antwort"], d) if d == "bs" else (
                    _ag_aus_vorlagen(z["antwort"], ag_vorlagen) if ag_vorlagen else None)
                geprueft = d == "bs"
            else:
                g = nach_quelle.get((z["quelle"], d))
                ziel, geprueft = (g["antwort"], g["geprueft"]) if g else (None, False)
            if ziel:
                paare.append({"messages": [
                    {"role": "system", "content": dialekt.system_prompt(d)},
                    {"role": "user", "content": z["antwort"]},
                    {"role": "assistant", "content": ziel}], "dialekt": d, "geprueft": geprueft, "quelle": z["quelle"]})
    return paare


def _schreibe_umschreiben(zeilen: list[dict], ag: dict | None) -> int:
    paare = umschreib_paare(zeilen, ag)
    with (AUS / "umschreiben.jsonl").open("w", encoding="utf-8") as f:
        for p in paare:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    return len(paare)


def main() -> None:
    if "--nur-umschreiben" in sys.argv:  # aus vorhandenen Dateien, ohne Modellaufruf
        zeilen = [json.loads(l) for l in (AUS / "trainingsdaten.jsonl").open(encoding="utf-8")]
        agp = AUS / "ag_vorlagen.json"
        ag = json.loads(agp.read_text(encoding="utf-8")) if agp.exists() else None
        print("umschreiben", _schreibe_umschreiben(zeilen, ag))
        return
    mit_modell = "--ohne-modell" not in sys.argv
    ag = _ag_vorlagen() if mit_modell else None
    zeilen = rechenfaelle(ag) + testlauf(mit_modell)
    AUS.mkdir(parents=True, exist_ok=True)
    with (AUS / "trainingsdaten.jsonl").open("w", encoding="utf-8") as f:
        for z in zeilen:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    with (AUS / "chat.jsonl").open("w", encoding="utf-8") as f:
        for z in zeilen:
            f.write(json.dumps({"messages": [{"role": "system", "content": SYSTEM[z["dialekt"]]},
                                             {"role": "user", "content": z["frage"]},
                                             {"role": "assistant", "content": z["antwort"]}],
                                "dialekt": z["dialekt"], "geprueft": z["geprueft"]}, ensure_ascii=False) + "\n")
    print("umschreiben", _schreibe_umschreiben(zeilen, ag))
    if ag:
        (AUS / "ag_vorlagen.json").write_text(json.dumps(ag, ensure_ascii=False, indent=1), encoding="utf-8")
    zaehl = {}
    for z in zeilen:
        k = (z["dialekt"], z["quelle"].split(":")[0], z["geprueft"])
        zaehl[k] = zaehl.get(k, 0) + 1
    for k in sorted(zaehl):
        print(*k, zaehl[k])
    print("total", len(zeilen))


if __name__ == "__main__":
    main()
