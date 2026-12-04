"""V1 messen: Spracherkennung aus src/voice auf den zehn Aufnahmen vergleichen.

Aufruf aus dem Repo-Root, Einrichtung siehe src/eval/README.md:

    python src/eval/v1_messen.py                 # fehlende Läufe messen, Bericht schreiben
    python src/eval/v1_messen.py --neu small     # einen Lauf neu messen
    python src/eval/v1_messen.py --nur-bericht   # nur neu auswerten, keine Erkennung

Rohdaten liegen in build/v1-messung.json (nicht im Repo). Der Bericht ist
docs/v1-messung.md: Text oberhalb der Marke bleibt stehen, alles darunter wird ersetzt.
"""

import argparse
import json
import os
import platform
import re
import statistics
import sys
import time
import wave
from datetime import datetime
from functools import partial
from pathlib import Path
from unittest.mock import patch

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[1]
sys.path.insert(0, str(ROOT / "src"))

ROHDATEN = ROOT / "build" / "v1-messung.json"
BERICHT = ROOT / "docs" / "v1-messung.md"
MARKE = "<!-- Ab hier erzeugt von src/eval/v1_messen.py, nicht von Hand ändern -->"

# Kurzname: (Hugging-Face-Repo, feste Revision, Unterordner mit der CTranslate2-Fassung)
MODELLE = {
    "small": ("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120", ""),
    "swiss-german-mit": ("gcoli/whisper-large-v3-swiss-german-mit",
                         "c27284d77cd25492caf2deab96555dd3abad05aa", "ct2"),
    "large-v3": ("Systran/faster-whisper-large-v3", "edaa852ec7e145841d8ffdb056a99866b5f0a478", ""),
    "large-v3-turbo": ("mobiuslabsgmbh/faster-whisper-large-v3-turbo", "0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf", ""),
    "turbo-swiss-german-mit": ("gcoli/whisper-large-v3-turbo-swiss-german-mit",
                               "540fb2e7a9135048963c5de9822579c96f8962e5", "ct2"),
}

# Messläufe: Name: (Modell, Gerät, Sprache vorgeben). «Sprache vorgeben» übernimmt die von
# small erkannte Sprache: Die Schweizerdeutsch-Modelle erkennen Dialekt oft nicht als Deutsch,
# und die Spracherkennung der grossen Modelle kostet Zeit.
LAEUFE = {
    "small": ("small", "cpu", False),
    "large-v3": ("large-v3", "cpu", False),
    "large-v3, Sprache vorgegeben": ("large-v3", "cpu", True),
    "large-v3-turbo": ("large-v3-turbo", "cpu", False),
    "large-v3-turbo, Sprache vorgegeben": ("large-v3-turbo", "cpu", True),
    "swiss-german-mit": ("swiss-german-mit", "cpu", False),
    "swiss-german-mit, Sprache vorgegeben": ("swiss-german-mit", "cpu", True),
    "turbo-swiss-german-mit": ("turbo-swiss-german-mit", "cpu", False),
    "turbo-swiss-german-mit, Sprache vorgegeben": ("turbo-swiss-german-mit", "cpu", True),
    "small, GPU": ("small", "mps", False),
    "large-v3, GPU": ("large-v3", "mps", False),
    "large-v3, Sprache vorgegeben, GPU": ("large-v3", "mps", True),
    "large-v3-turbo, GPU": ("large-v3-turbo", "mps", False),
    "large-v3-turbo, Sprache vorgegeben, GPU": ("large-v3-turbo", "mps", True),
    "swiss-german-mit, Sprache vorgegeben, GPU": ("swiss-german-mit", "mps", True),
    "turbo-swiss-german-mit, Sprache vorgegeben, GPU": ("turbo-swiss-german-mit", "mps", True),
}

# Begriffe, ohne die der Bot die Frage falsch versteht. Ein Treffer im Transkript genügt.
BEGRIFFE = {
    "Franchise": r"\bfranchisen?\b",
    "Selbstbehalt": r"\bselbstbehalte?s?\b",
    "Rechnung": r"\b(?:arzt|doktor)?rechnung(?:en)?\b",
    "Arztrechnung": r"\b(?:arzt|doktor)[ -]?rechnung(?:en)?\b",
    "erreicht": r"\b(?:erreicht|ausgeschöpft|aufgebraucht)\b",
    "Dezember": r"\bdezember\b",
    "Januar": r"\bjanuar\b",
    "empfehlen": r"\bempf(?:ehlen|iehlt|ehlt)\b",
    "CSS": r"\bcss\b",
    "Versichertennummer": r"\bversicherten[ -]?nummern?\b",
    "franchise": r"\bfranchise\b",
    "quote-part": r"\bquotes?[ -]parts?\b",
    "facture": r"\bfactures?\b",
}

# Pro Frage: Begriffe und alle Zahlen aus der Referenz.
SCHLUESSEL = {
    "1": (["Franchise", "Selbstbehalt", "Arztrechnung"], []),
    "2": (["Franchise", "Arztrechnung"], [300, 1000]),
    "3": (["franchise", "quote-part", "facture"], [10]),
    "4": (["franchise", "facture"], [200]),
    "5": (["Franchise", "erreicht", "Selbstbehalt", "Rechnung"], []),
    "6": (["Franchise", "Rechnung", "Dezember", "Januar"], []),
    "7": (["Franchise", "empfehlen"], []),
    "8": (["Franchise", "Selbstbehalt", "Rechnung"], []),
    "9": (["Franchise", "Rechnung"], [300, 1000]),
    "10": (["Rechnung", "CSS", "Versichertennummer"], []),
}

# Ausgeschriebene Zahlen, die in den zehn Fragen vorkommen können.
ZAHLWOERTER = {
    r"dix pour cent": "10 %", r"zehn prozent": "10 %",
    r"drei\s?hundert": "300", r"trois cents?": "300",
    r"zwei\s?hundert": "200", r"deux cents?": "200",
    r"(?:ein)?tausend": "1000", r"mille": "1000",
}


def normal(text):
    """Kleinschreibung, ss statt ß, Zahlen als Ziffern: 1’000 → 1000, zehn Prozent → 10 %.

    Gleicht mehr an als woerter() in testlauf.py, siehe docs/v1-messung.md, «Wogegen gemessen wurde».
    """
    text = text.lower().replace("ß", "ss").replace("’", "'")
    for wort, ziffer in ZAHLWOERTER.items():
        text = re.sub(rf"\b{wort}\b", ziffer, text)
    text = re.sub(r"(?<=\d)['.](?=\d{3}\b)", "", text)
    # Leerraum trennt Tausender nur nach einer einzelnen Ziffer: 1 000 → 1000, aber 300 500 bleibt.
    text = re.sub(r"(?<!\d)(\d)[ \u00a0\u202f](?=\d{3}\b)", r"\1", text)
    return re.sub(r"\s*%", " prozent", text)


def wortfehlerrate(referenz, transkript):
    ref, hyp = re.findall(r"\w+", normal(referenz)), re.findall(r"\w+", normal(transkript))
    zeile = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        vorher, zeile[0] = zeile[0], i
        for j, h in enumerate(hyp, 1):
            vorher, zeile[j] = zeile[j], min(zeile[j] + 1, zeile[j - 1] + 1, vorher + (r != h))
    return zeile[-1] / len(ref)


def schluesselpruefung(nr, transkript):
    """Gibt (angekommen, insgesamt, fehlend, zusätzliche Zahlen) zurück."""
    begriffe, zahlen = SCHLUESSEL[nr]
    text = normal(transkript)
    gefunden = {int(z) for z in re.findall(r"\d+", text)}
    fehlend = [b for b in begriffe if not re.search(BEGRIFFE[b], text)]
    fehlend += [str(z) for z in zahlen if z not in gefunden]
    insgesamt = len(begriffe) + len(zahlen)
    return insgesamt - len(fehlend), insgesamt, fehlend, sorted(gefunden - set(zahlen))


def miss(name, faelle, sprachen):
    """Ein Modell über src/voice laden und alle Aufnahmen erkennen lassen."""
    import faster_whisper
    from huggingface_hub import snapshot_download

    from voice.asr import WhisperASR

    modell, geraet, sprache_vorgeben = LAEUFE[name]
    repo, revision, ordner = MODELLE[modell]
    pfad = Path(snapshot_download(repo, revision=revision, allow_patterns=f"{ordner}/*" if ordner else None))
    pfad = pfad / ordner
    start = time.monotonic()
    if geraet == "cpu":
        erkennung = WhisperASR(str(pfad), local_only=True)
    else:
        # src/voice legt CPU/int8 fest. Nur für die Messung wird das Gerät beim Laden ersetzt.
        original = faster_whisper.WhisperModel
        with patch("faster_whisper.WhisperModel",
                   lambda *a, **k: original(*a, **{**k, "device": geraet, "compute_type": "float16"})):
            erkennung = WhisperASR(str(pfad), local_only=True)
    transkribiere = erkennung.model.transcribe
    ergebnis = {
        "ladezeit": time.monotonic() - start,
        "groesse": sum(p.stat().st_size for p in pfad.iterdir() if p.is_file()),
        "datum": f"{datetime.now():%d.%m.%Y %H:%M}", "last": os.getloadavg()[0] if hasattr(os, "getloadavg") else None, "dateien": {},
    }
    for fall in faelle:
        if sprache_vorgeben:
            erkennung.model.transcribe = partial(transkribiere, language=sprachen[fall["nr"]])
        start = time.monotonic()
        try:
            zeile = dict(erkennung.transcribe(str(ROOT / fall["audio"])))
        except Exception as e:  # noqa: BLE001 – ein Fehler gehört in den Bericht, der Lauf geht weiter
            zeile = {"fehler": f"{type(e).__name__}: {e}"}
        zeile["sekunden"] = time.monotonic() - start
        ergebnis["dateien"][fall["nr"]] = zeile
        print(f"{name} {fall['nr']}: {zeile['sekunden']:.1f} s", flush=True)
    return ergebnis


def auswerten(fall, zeile):
    text = zeile.get("text", "")
    # Französische Fälle gegen den französischen Wortlaut, sonst gegen Hochdeutsch.
    referenz = fall.get("frage_original", fall["frage_de"])
    da, insgesamt, fehlend, zusatz = schluesselpruefung(fall["nr"], text)
    return {**zeile, "wer": wortfehlerrate(referenz, text), "da": da, "insgesamt": insgesamt,
            "fehlend": fehlend, "zusatz": zusatz}


def dauer(fall):
    """Länge in Sekunden, None bei fehlender Aufnahme (den Fehler hält miss() in den Rohdaten fest)."""
    try:
        with wave.open(str(ROOT / fall["audio"])) as w:
            return w.getnframes() / w.getframerate()
    except FileNotFoundError:
        return None


def tabelle(kopf, zeilen):
    def zelle(w):
        return str(w).replace("|", "\\|").replace("\n", " ")
    return ["| " + " | ".join(kopf) + " |", "|" + " --- |" * len(kopf),
            *("| " + " | ".join(map(zelle, z)) + " |" for z in zeilen), ""]


def summe(werte):
    """Schlüsselinhalte und mittlere WER einer Gruppe von Aufnahmen."""
    return (f"{sum(w['da'] for w in werte)} von {sum(w['insgesamt'] for w in werte)}",
            f"{statistics.mean(w['wer'] for w in werte):.0%}")


def bericht(faelle, roh):
    gemessen = [m for m in LAEUFE if m in roh]
    auf_cpu = [m for m in gemessen if LAEUFE[m][1] == "cpu"]
    werte = {m: {f["nr"]: auswerten(f, roh[m]["dateien"][f["nr"]]) for f in faelle} for m in gemessen}
    laenge = {f["nr"]: dauer(f) for f in faelle}
    audio = sum(s for s in laenge.values() if s)

    aus = ["## Messwerte", "", "### Pro Modell", ""]
    zeilen = []
    for m in LAEUFE:
        if m not in roh:
            zeilen.append([m] + ["nicht gemessen"] * 7)
            continue
        w = list(werte[m].values())
        sek = [x["sekunden"] for x in w]
        zeilen.append([m, *summe(w), f"{sum(x['da'] == x['insgesamt'] and not x['zusatz'] for x in w)} von {len(w)}",
                       f"{statistics.median(sek):.1f} s (höchstens {max(sek):.1f} s)",
                       f"{sum(werte[m][n]['sekunden'] for n in laenge if laenge[n]) / audio:.2f}" if audio else "–", f"{roh[m]['ladezeit']:.1f} s",
                       f"{roh[m]['groesse'] / 1e9:.1f} GB"])
    aus += tabelle(["Modell", "Schlüsselinhalte", "WER (Mittel)", "Fragen ohne Schlüsselfehler",
                    "Laufzeit pro Frage (Median)", "Laufzeit / Audiolänge", "Laden", "Download"], zeilen)

    aus += ["### Pro Dialekt und Sprache", "", "Schlüsselinhalte, in Klammern die mittlere WER.", ""]
    gruppen = {}
    for f in faelle:
        gruppen.setdefault(f["dialekt"] or "Französisch", []).append(f["nr"])
    aus += tabelle(["Modell", *(f"{g} (Fragen {', '.join(nrn)})" for g, nrn in gruppen.items())],
                   [[m, *("{} ({})".format(*summe([werte[m][n] for n in nrn])) for nrn in gruppen.values())]
                    for m in auf_cpu])

    aus += ["### Pro Aufnahme", ""]
    for f in faelle:
        begriffe, zahlen = SCHLUESSEL[f["nr"]]
        sekunden = laenge[f["nr"]]
        aus += [f"#### Frage {f['nr']} – {f['dialekt'] or 'Französisch'} "
                + (f"({sekunden:.0f} s)" if sekunden else "(Aufnahme fehlt)"), "",
                f"Referenz: {f.get('frage_original', f['frage_de'])}", "",
                "Geprüft: " + ", ".join(begriffe + [str(z) for z in zahlen]), ""]
        zeilen = []
        for m in auf_cpu:
            w = werte[m][f["nr"]]
            mangel = ["fehlt: " + ", ".join(w["fehlend"])] if w["fehlend"] else []
            mangel += ["zusätzliche Zahl: " + ", ".join(map(str, w["zusatz"]))] if w["zusatz"] else []
            zeilen.append([m, f"{'❌' if mangel else '✅'} {w['da']} von {w['insgesamt']}"
                           + (f" ({'; '.join(mangel)})" if mangel else ""),
                           w.get("sprache", "–"), f"{w['wer']:.0%}", f"{w['sekunden']:.1f} s",
                           w.get("text") or w["fehler"]])
        aus += tabelle(["Modell", "Schlüsselinhalte", "Sprache", "WER", "Laufzeit", "Transkript"], zeilen)

    aus += ["### Messumgebung", "",
            f"{platform.platform()}, {platform.machine()}, Python {platform.python_version()}. "
            "Erkennung über `voice.asr.WhisperASR` (CPU, int8, 4 Threads, Beam 5). "
            "GPU-Läufe: gleiche Klasse, Gerät `mps` mit float16.", ""]
    aus += tabelle(["Modell", "Hugging Face", "Revision"],
                   [[m, f"`{repo}`" + (f", Ordner `{ordner}/`" if ordner else ""), f"`{rev[:10]}`"]
                    for m, (repo, rev, ordner) in MODELLE.items()])
    aus += tabelle(["Lauf", "Gemessen am", "Systemlast beim Start"],
                   [[m, roh[m]["datum"], "–" if roh[m]["last"] is None else f"{roh[m]['last']:.1f}"] for m in gemessen])
    return "\n".join(aus)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--neu", nargs="+", choices=LAEUFE, default=[], help="diese Läufe neu messen")
    parser.add_argument("--nur-bericht", action="store_true", help="keine Erkennung, nur auswerten")
    args = parser.parse_args()

    faelle = [f for f in json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8")) if "audio" in f]
    roh = json.loads(ROHDATEN.read_text(encoding="utf-8")) if ROHDATEN.exists() else {}
    if not args.nur_bericht:
        for name in args.neu or [m for m in LAEUFE if m not in roh]:
            # small läuft zuerst und liefert die Sprache für die Läufe mit Vorgabe.
            sprachen = {nr: z.get("sprache") for nr, z in roh.get("small", {"dateien": {}})["dateien"].items()}
            roh[name] = miss(name, faelle, sprachen)
            ROHDATEN.parent.mkdir(exist_ok=True)
            ROHDATEN.write_text(json.dumps(roh, ensure_ascii=False, indent=2), encoding="utf-8")
    if not roh:
        parser.error("Keine Messwerte vorhanden, zuerst ohne --nur-bericht laufen lassen.")

    alt = BERICHT.read_text(encoding="utf-8") if BERICHT.exists() else "# V1: Spracherkennung im Vergleich\n\n"
    BERICHT.write_text(alt.split(MARKE)[0] + MARKE + "\n\n" + bericht(faelle, roh), encoding="utf-8")
    print(f"Bericht: {BERICHT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
