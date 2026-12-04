"""Ende-zu-Ende-Lauf: jede Aufnahme aus data/ durch transcribe() und dann durch answer().

Aufruf aus dem Repo-Root, in einer Umgebung mit src/voice/requirements.txt und LLM_* aus .env:

    python src/eval/e2e_lauf.py                      Standardmodell von src/voice
    python src/eval/e2e_lauf.py --zusatz large-v3    zusätzlich mit einem zweiten Whisper-Modell
    python src/eval/e2e_lauf.py --zusatz large-v3=/pfad/zum/modell

Schreibt docs/e2e-lauf.md. Geprüft wird mit den Erwartungen aus testfaelle.json und den
Prüfungen aus testlauf.py. Zum Vergleich läuft jede Frage auch getippt: Ist nur die
gesprochene Fassung falsch, liegt es an der Erkennung.
"""

import argparse
import inspect
import json
import platform
import subprocess
import sys
from contextlib import suppress
from datetime import datetime
from statistics import median
from time import perf_counter

import testlauf
from testlauf import EVAL, FEHLT, NA, OK, ROOT, SPRACHEN, lade_meta, lade_quellen, zelle

AUSGABE = ROOT / "docs" / "e2e-lauf.md"
MARKE = "<!-- Ab hier von Hand, bleibt beim nächsten Lauf stehen -->"


def beantworte(fall, answer, korpus):
    """Ein Aufruf von answer(), geprüft wie im Testlauf."""
    roh = {}

    def merkt_sich(*args, **kwargs):
        antwort = answer(*args, **kwargs)
        if isinstance(antwort, dict):
            roh.update(antwort)
        return antwort

    z = testlauf.pruefe(fall, merkt_sich, korpus)
    grund = str(roh.get("grund", ""))
    return {"fall": fall, "typ": z["ist"], "quellen": z["quellen"], "antwort": z["text"],
            "betrag": (roh.get("rechnung") or {}).get("anteil_person"),
            "verhalten": z["verhalten"], "maengel": z["maengel"], "richtig": not z["maengel"],
            "zeit_antwort": z["zeit"],
            # core fängt Ausfälle des Gateways ab und nennt sie nur in «grund».
            "ohne_apertus": grund == "fehler" or ":stichwort:" in grund}


def pruefe_getippt(fall, answer, korpus):
    return beantworte(fall, answer, korpus)


def pruefe_aufnahme(fall, transcribe, answer, korpus):
    start = perf_counter()
    try:
        t = transcribe(str(ROOT / fall["audio"]))
        fehler = None
    except Exception as e:  # noqa: BLE001 – ein Fehler gehört in den Bericht, der Lauf geht weiter
        fehler = f"transcribe() wirft {type(e).__name__}: {e}"
    dauer = perf_counter() - start
    if fehler:
        return {"fall": fall, "erkannt": "", "sprache": NA, "typ": NA, "quellen": [], "antwort": NA,
                "betrag": None, "verhalten": FEHLT, "maengel": [fehler], "richtig": False,
                "zeit_erkennung": dauer, "zeit_antwort": None, "ohne_apertus": False}

    # Gleicher Fall, gleiche Erwartung, nur mit dem, was die Erkennung verstanden hat.
    z = beantworte({**fall, "frage_original": t["text"], "sprache": t["sprache"]}, answer, korpus)
    soll = fall["sprache"].split("-")[0]
    if t["sprache"] != soll:
        z["maengel"].append(f"Sprache: erwartet {soll}, erkannt {t['sprache']}")
        z["richtig"] = False
    return {**z, "fall": fall, "erkannt": t["text"], "sprache": t["sprache"], "zeit_erkennung": dauer}


def liegt_an_erkennung(gesprochen, getippt):
    return getippt["richtig"] and not gesprochen["richtig"]


def sekunden(wert):
    return NA if wert is None else f"{wert:.1f} s"


def zeiten(zeilen):
    gueltig = [z for z in zeilen if z["zeit_antwort"] is not None]
    aus = ["| Schritt | Median | Maximum |", "| --- | --- | --- |"]
    for name, werte in (("Erkennung", [z["zeit_erkennung"] for z in zeilen]),
                        ("Antwort", [z["zeit_antwort"] for z in gueltig]),
                        ("Zusammen", [z["zeit_erkennung"] + z["zeit_antwort"] for z in gueltig])):
        aus.append(f"| {name} | {sekunden(median(werte) if werte else None)} | "
                   f"{sekunden(max(werte, default=None))} |")
    return aus


def abschnitt(modell, zeilen, getippt):
    richtig = sum(z["richtig"] for z in zeilen)
    verhalten = sum(z["verhalten"] == OK for z in zeilen)
    aus = [f"## Whisper `{modell}`", "",
           f"**{richtig} von {len(zeilen)} richtig** (alle Prüfungen). Nur das Verhalten (`typ`) stimmt in "
           f"{verhalten} von {len(zeilen)}.", "", *zeiten(zeilen), "",
           "| Nr | Dialekt | Sprache | Erwartet | Erhalten | Richtig | Betrag | Quellen | Erkennung | Antwort | Erkannter Text |",
           "|" + " --- |" * 11]
    for z in zeilen:
        f = z["fall"]
        werte = [f["nr"], f["dialekt"] or "Französisch", z["sprache"], f["erwartetes_verhalten"], z["typ"],
                 OK if z["richtig"] else FEHLT, NA if z["betrag"] is None else f"CHF {z['betrag']:g}",
                 ", ".join(z["quellen"]) or NA, sekunden(z["zeit_erkennung"]), sekunden(z["zeit_antwort"]),
                 z["erkannt"] or NA]
        aus.append("| " + " | ".join(zelle(w) for w in werte) + " |")

    an_erkennung = [z for z, g in zip(zeilen, getippt) if liegt_an_erkennung(z, g)]
    sonstige = [z for z, g in zip(zeilen, getippt) if not z["richtig"] and not g["richtig"]]
    for titel, liste in (("Erkennungsfehler mit falscher oder ausweichender Antwort", an_erkennung),
                         ("Auch getippt falsch, also nicht der Erkennung anzulasten", sonstige)):
        aus += ["", f"### {titel}", ""]
        for z in liste:
            aus += [f"- **{z['fall']['nr']} – {z['fall']['titel']}**: {zelle('; '.join(z['maengel']))}",
                    f"  - Gefragt: {zelle(z['fall'].get('frage_original', z['fall']['frage_de']))}",
                    f"  - Erkannt: {zelle(z['erkannt']) or NA}",
                    f"  - Antwort: {zelle(z['antwort'])}"]
        if not liste:
            aus.append("Keine.")
    ausfall = [z["fall"]["nr"] for z in zeilen if z["ohne_apertus"]]
    if ausfall:
        aus += ["", f"> **Achtung:** In Frage {', '.join(ausfall)} war Apertus nicht erreichbar oder unbrauchbar, "
                "`answer()` lief im Rückfall. Diese Zeilen sagen nichts über die Erkennung."]
    aus += ["", "### Alle Antworten", ""]
    aus += [f"- **{z['fall']['nr']}**: {zelle(z['antwort'])}" for z in zeilen]
    return aus + [""]


def uebersicht(laeufe, getippt):
    aus = ["| Whisper | Richtig | Falsch wegen Erkennung (Nr) | Erkennung (Median) | Antwort (Median) | Zusammen (Median) |",
           "|" + " --- |" * 6]
    for modell, zeilen in laeufe.items():
        gueltig = [z for z in zeilen if z["zeit_antwort"] is not None]
        nrn = ", ".join(z["fall"]["nr"] for z, g in zip(zeilen, getippt) if liegt_an_erkennung(z, g))
        aus.append(f"| `{modell}` | **{sum(z['richtig'] for z in zeilen)} von {len(zeilen)}** | {nrn or NA} | "
                   f"{sekunden(median(z['zeit_erkennung'] for z in zeilen))} | "
                   f"{sekunden(median([z['zeit_antwort'] for z in gueltig]) if gueltig else None)} | "
                   f"{sekunden(median([z['zeit_erkennung'] + z['zeit_antwort'] for z in gueltig]) if gueltig else None)} |")
    return aus


def mit_notizen(neu, alt):
    """Hängt den Teil des alten Berichts ab der Marke wieder an."""
    _, marke, notizen = alt.partition(MARKE)
    return f"{neu}\n{marke}{notizen}" if marke else neu


def bericht(laeufe, getippt, kopf):
    aus = ["# Ende-zu-Ende-Lauf: Aufnahme bis Antwort", "", *kopf, "", *uebersicht(laeufe, getippt), "",
           f"{OK} alle Prüfungen bestanden · {FEHLT} mindestens eine durchgefallen · {NA} nicht vorhanden", "",
           "«Richtig» heisst: Verhalten, Beträge, Quellen und nächster Schritt stimmen nach den Prüfungen aus "
           "`src/eval/testlauf.py`, und die Sprache ist richtig erkannt.", "",
           f"Vergleich, dieselben Fragen getippt: **{sum(z['richtig'] for z in getippt)} von {len(getippt)} richtig**, "
           f"Antwortzeit Median {sekunden(median(z['zeit_antwort'] for z in getippt))}.", ""]
    for z in getippt:
        if not z["richtig"]:
            aus += [f"- Getippt falsch, **{z['fall']['nr']}**: {zelle('; '.join(z['maengel']))}", ""]
    for modell, zeilen in laeufe.items():
        aus += abschnitt(modell, zeilen, getippt)
    aus += ["## Grenzen", "",
            "- Ein Durchgang pro Aufnahme. `answer()` kann bei gleicher Frage leicht anders formulieren.",
            "- Ob der Text die Frage wirklich beantwortet, prüft die Automatik nicht: «Alle Antworten» von Hand lesen.",
            "- Ohne Mikrofon, Browser und Sprachausgabe. Das Laden des Modells ist nicht in den Zeiten enthalten.", ""]
    return "\n".join(aus)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zusatz", metavar="MODELL", nargs="+", default=[],
                        help="weitere Whisper-Modelle aus dem Hugging-Face-Cache, oder NAME=PFAD")
    args = parser.parse_args()

    answer = testlauf.lade_answer(attrappe=False)
    from core import llm
    from voice import transcribe
    from voice.asr import WhisperASR
    if not llm.konfiguriert():
        sys.exit("LLM_NAME, LLM_BASE_URL oder LLM_API_KEY fehlt, es wäre kein echter Lauf.")

    faelle = [f for f in json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8")) if "audio" in f]
    korpus = {s: {q["id"] for q in lade_quellen(s)} for s in SPRACHEN}
    standard = inspect.signature(WhisperASR).parameters["model"].default
    # Alle Modelle zuerst laden: Fehlt eines, bricht der Lauf ab, bevor Messwerte verloren gehen.
    erkennungen = {standard: transcribe}
    for angabe in args.zusatz:
        modell, _, pfad = angabe.partition("=")
        erkennungen[modell] = WhisperASR(pfad or modell, local_only=True).transcribe

    getippt = [pruefe_getippt(f, answer, korpus) for f in faelle]
    print(f"getippt: {sum(z['richtig'] for z in getippt)} von {len(getippt)} richtig", flush=True)
    laeufe = {}
    for modell, erkenne in erkennungen.items():
        with suppress(Exception):  # Aufwärmen, zählt nicht mit. Fehler zeigen sich im Lauf nochmals.
            erkenne(str(ROOT / faelle[0]["audio"]))
        laeufe[modell] = []
        for f in faelle:
            z = pruefe_aufnahme(f, erkenne, answer, korpus)
            laeufe[modell].append(z)
            # Kein Gesprächsinhalt in der Ausgabe, nur Nummer, Urteil und Zeiten.
            print(f"{modell} {f['nr']}: {OK if z['richtig'] else FEHLT} {z['typ']}, "
                  f"{sekunden(z['zeit_erkennung'])} + {sekunden(z['zeit_antwort'])}", flush=True)

    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    # Lokale Pfade enthalten den Benutzernamen und gehören nicht in den Bericht.
    zusatz = [a.split("=")[0] + "=PFAD" * ("=" in a) for a in args.zusatz]
    befehl = " ".join(["python src/eval/e2e_lauf.py", *(["--zusatz", *zusatz] if zusatz else [])])
    kopf = [f"- Datum: {datetime.now():%d.%m.%Y %H:%M}", f"- Commit: `{commit}`",
            f"- Erkennung: Whisper {', '.join(f'`{m}`' for m in laeufe)} über `src/voice` (CPU, int8). "
            f"Standard in `src/voice` ist `{standard}`.",
            f"- Antwort: `{llm.modellname()}`, Router `{llm.router_modell()}`",
            "- Korpus: " + ", ".join(f"{s} {lade_meta(s)['version']}" for s in SPRACHEN),
            f"- Rechner: {platform.platform()}, {platform.machine()}",
            f"- Befehl: `{befehl}`"]
    alt = AUSGABE.read_text(encoding="utf-8") if AUSGABE.exists() else ""
    AUSGABE.write_text(mit_notizen(bericht(laeufe, getippt, kopf), alt), encoding="utf-8")
    print(f"Bericht: {AUSGABE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
