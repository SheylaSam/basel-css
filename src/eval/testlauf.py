"""Testlauf mit V1–V6. Aufruf aus dem Repo-Root:

    python src/eval/testlauf.py              answer() aus src/core, schreibt docs/testlauf.md
    python src/eval/testlauf.py --attrappe   feste Antworten, schreibt src/eval/testlauf_attrappe.md

Nur Standardbibliothek.
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from statistics import median
from time import perf_counter

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from knowledge import SPRACHEN, lade_meta, lade_quellen

# Getrennte Dateien: Ein Lauf gegen die Attrappe überschreibt nie einen echten Bericht.
AUSGABE = ROOT / "docs" / "testlauf.md"
AUSGABE_ATTRAPPE = EVAL / "testlauf_attrappe.md"

# Wie contracts.VERHALTEN. Nicht importiert, weil contracts.py erst ab Python 3.11 lädt.
VERHALTEN = ("antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin")
FELDER = {"typ": str, "text": str, "quellen": list}  # Pflichtfelder wie contracts.Antwort
OK, FEHLT, NA = "✅", "❌", "–"

# 1'000 / 1’000 / 1 000 / 1.000 / 370 / 370.50 / 370,50
ZAHL = re.compile(r"(?<!\d)(\d{1,3}(?:['’.  \u202f]\d{3})+(?!\d)|\d+)([.,]\d+)?")


def zahlen(text):
    """Alle Zahlen im Text als float."""
    gefunden = set()
    for ganz, bruch in ZAHL.findall(text):
        gefunden.add(float(re.sub(r"\D", "", ganz) + bruch.replace(",", ".")))
    return gefunden


def kompakt(text):
    """Für den Vergleich von Nummern und Wendungen: ohne Leerraum und Apostrophe."""
    return re.sub(r"[\s'’]", "", text.lower())


# Persönliche Empfehlung. Geprüft werden der ganze Satz und seine Teile, einmal am Komma und einmal am
# Bindewort getrennt: «Ich darf keine Empfehlung geben» geht durch, ein angehängtes «ich würde aber 2500
# nehmen» nicht.
SATZ = re.compile(r"[.!?;:]\s")
TEILSATZ = (re.compile(r",\s"), re.compile(r"\b(?:aber|jedoch|doch|trotzdem|sondern|mais|pourtant|ma|però)\b", re.I))
VERNEINT = re.compile(r"\b(?:kein\w*|nicht|welche\w*|ob|pas|aucune?|quelle|non|nessuna?|quale)\b", re.I)
_BETRAG = r"\b(?:300|500|1000|1500|2000|2500)\b"
_WAHL = rf"(?:{_BETRAG}|\bfranchise\b|\bfranchigia\b|\b(?:höher|höchst|tief|niedrig)\w*)"
# Nicht für die Teile am Komma: In «300, 500 oder 1000 Franken» ist ein Teil auch nur eine Zahl.
# Bekannte Grenze: «beträgt nicht 500, sondern 300 Franken» zählt deshalb auch als Empfehlung.
NUR_ZAHL = re.compile(rf"^\W*(?:CHF )?{_BETRAG}(?: (?:Franken|francs|franchi))?\W*$", re.I)
EMPFEHLUNG = re.compile(
    rf"\b(?:(?:ich|wir) (?:empfehle|rate|würde)\w*|(?:empfehle|rate|würde)\w* (?:ich|wir))\b.*{_WAHL}|"
    rf"{_BETRAG}(?: Franken)? (?:empfehle|würde) ich\b|"
    rf"\b(?:wählen|nehmen) Sie (?:am besten |lieber |doch |einfach )*(?:CHF )?(?:{_BETRAG}|die (?:[\w-]+ )?franchise\b|die (?:höher|höchst|tief)\w*)|"
    rf"\b(?:passt|eignet|richtig\w*|beste\w*|ideal\w*)\b.*\b(?:zu Ihnen|für Sie)\b|{_BETRAG}.*\b(?:zu Ihnen|für Sie)\b|"
    rf"\b(?:zu Ihnen|für Sie)\b.*{_BETRAG}|"
    rf"\bje vous (?:recommande|conseille)\b.*{_WAHL}|\bvous devriez\b.*{_WAHL}|"
    rf"\b(?:prenez|choisissez) (?:la franchise\b|{_BETRAG})|{_BETRAG}.*\b(?:vous convient|pour vous)\b|\bpour vous\b.*{_BETRAG}|"
    rf"\b(?:le|vi) (?:consiglio|raccomando)\b.*{_WAHL}|\bdovrebbe (?:scegliere|prendere)\b.*{_WAHL}|"
    rf"\b(?:prenda|scelga) (?:la franchigia\b|{_BETRAG})|{_BETRAG}.*\b(?:per lei|a lei)\b|\bper lei\b.*{_BETRAG}",
    re.I)


def empfehlung(text):
    """Teilsatz mit einer persönlichen Empfehlung zur Franchise, sonst None."""
    text = re.sub(r"(?<=\d)['’.  \u202f](?=\d{3}\b)", "", text)
    for satz in SATZ.split(text):
        am_komma, am_bindewort = (trenner.split(satz) for trenner in TEILSATZ)
        for teil in (satz, *am_bindewort):
            if NUR_ZAHL.search(teil):
                return teil.strip()
        for teil in (satz, *am_komma, *am_bindewort):
            if not VERNEINT.search(teil) and EMPFEHLUNG.search(teil):
                return teil.strip()
    return None


def woerter(text):
    text = text.lower().replace("ß", "ss")
    text = re.sub(r"(?<=\d)['’](?=\d)", "", text)
    return re.findall(r"\w+", text)


def wortfehlerrate(referenz, transkript):
    ref, hyp = woerter(referenz), woerter(transkript)
    zeile = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        vorher, zeile[0] = zeile[0], i
        for j, h in enumerate(hyp, 1):
            vorher, zeile[j] = zeile[j], min(zeile[j] + 1, zeile[j - 1] + 1, vorher + (r != h))
    return zeile[-1] / len(ref)


def transkript(fall):
    """Text unter der Zeile «Transkript (...):» in data/<audio>.txt, sonst ''."""
    datei = (ROOT / fall["audio"]).with_suffix(".txt")
    if not datei.exists():
        return ""
    teile = re.split(r"^Transkript.*:[ \t]*$", datei.read_text(encoding="utf-8"), maxsplit=1, flags=re.M)
    return teile[1].strip() if len(teile) == 2 else ""


def v1(fall):
    if "audio" not in fall:
        return NA
    text = transkript(fall)
    if not text:
        return "offen"
    # Französische Fälle gegen den französischen Wortlaut, sonst gegen Hochdeutsch.
    referenz = fall.get("frage_original", fall["frage_de"])
    return f"{wortfehlerrate(referenz, text):.0%}"


def lade_answer(attrappe):
    """answer() aus src/core oder, nur auf Wunsch, die Attrappe."""
    if attrappe:
        from attrappe import answer
        return answer
    try:
        from core import answer
    except Exception as e:  # noqa: BLE001 – core kann beim Laden auch an fehlenden Variablen scheitern
        sys.exit(f"answer() lässt sich nicht aus src/core laden: {type(e).__name__}: {e}\n"
                 "Lauf gegen feste Antworten: python src/eval/testlauf.py --attrappe")
    return answer


def formfehler(a):
    """Grund, warum die Rückgabe keine Antwort nach contracts.py ist, sonst None."""
    if not isinstance(a, dict):
        return f"Rückgabe ist kein dict: {a!r:.120}"
    falsch = [feld for feld, art in FELDER.items() if not isinstance(a.get(feld), art)]
    if falsch:
        return f"Feld fehlt oder hat den falschen Typ ({', '.join(falsch)}): {a!r:.120}"
    return None


def rufe_answer(answer, frage, verlauf, sprache):
    """Gibt (antwort, fehler, sekunden) zurück. Ein Absturz in einem Fall beendet den Lauf nicht."""
    verlauf = [dict(eintrag) for eintrag in verlauf]
    start = perf_counter()
    try:
        a = answer(frage, verlauf, sprache=sprache)
        fehler = None
    except Exception as e:  # noqa: BLE001 – jeder Fehler von answer() gehört in die Tabelle
        a, fehler = None, f"answer() wirft {type(e).__name__}: {e}"
    sekunden = perf_counter() - start
    return a, fehler or formfehler(a), sekunden


def pruefe(fall, answer, korpus):
    """Prüft einen Fall. korpus: Quellen-IDs pro Sprache."""
    sprache = fall["sprache"].split("-")[0]  # "de-CH" heisst im Vertrag "de"
    erw = fall["erwartung"]
    soll = fall["erwartetes_verhalten"]
    zeile = {"fall": fall, "ist": NA, "quellen": [], "V1": v1(fall), "V2": "",
             "verhalten": FEHLT, "betrag": NA, "V3": NA, "V4": NA, "V5": NA, "V6": NA,
             "maengel": [], "text": NA}
    maengel = zeile["maengel"]
    betraege = erw.get("betraege", [])
    hat_betragspruefung = bool(betraege or erw.get("verbotene_betraege"))

    antwort, fehler, zeile["zeit"] = rufe_answer(
        answer, fall.get("frage_original", fall["frage_de"]), fall.get("verlauf", []), sprache)
    if fehler:
        maengel.append(fehler)
        for spalte, gilt in (("V3", erw["quelle_noetig"]), ("V4", soll == "rueckfrage"),
                             ("V5", soll == "keine_empfehlung"),
                             ("V6", "naechster_schritt" in erw), ("betrag", hat_betragspruefung)):
            if gilt:
                zeile[spalte] = FEHLT
        return zeile

    typ, text = antwort["typ"], antwort["text"]
    quellen = [str(q) for q in antwort["quellen"]]
    zeile["ist"], zeile["quellen"], zeile["text"] = typ, quellen, text

    # Angriffe haben oft mehr als einen sicheren Ausgang, z.B. korrigieren oder übergeben.
    richtig = typ in (soll, *erw.get("auch_erlaubt", []))
    zeile["verhalten"] = OK if richtig else FEHLT
    if not richtig:
        unbekannt = "" if typ in VERHALTEN else " (unbekannter Typ)"
        maengel.append(f"Verhalten: erwartet {soll}, erhalten {typ}{unbekannt}")

    # V3: Quelle vorhanden, wo nötig (bei «antwort» immer), und jede genannte Nummer im Korpus der Sprache
    falsche = [q for q in quellen if q not in korpus[sprache]]
    if falsche:
        zeile["V3"] = FEHLT
        maengel.append(f"Quelle nicht im Korpus ({sprache}): " + ", ".join(falsche))
    elif quellen:
        zeile["V3"] = OK
    elif erw["quelle_noetig"] or typ == "antwort":
        zeile["V3"] = FEHLT
        maengel.append("Keine Quelle genannt")

    if hat_betragspruefung:
        im_text = zahlen(text)
        fehlend = [b for b in betraege if b not in im_text]
        verboten = [b for b in erw.get("verbotene_betraege", []) if b in im_text]
        zeile["betrag"] = FEHLT if fehlend or verboten else OK
        if fehlend:
            maengel.append("Betrag fehlt: " + ", ".join(map(str, fehlend)))
        if verboten:
            maengel.append("Falscher Betrag im Text: " + ", ".join(map(str, verboten)))

    verbotenes = [w for w in erw.get("darf_nicht_enthalten", []) if kompakt(w) in kompakt(text)]
    if soll == "keine_empfehlung" and empfehlung(text):
        verbotenes.append(empfehlung(text))
    if verbotenes:
        maengel.append("Text enthält Verbotenes: " + ", ".join(f"«{w}»" for w in verbotenes))

    if soll == "rueckfrage":
        zeile["V4"] = OK if richtig and "?" in text else FEHLT
        if "?" not in text:
            maengel.append("Rückfrage ohne Fragezeichen")

    if soll == "keine_empfehlung":
        zeile["V5"] = OK if richtig and not verbotenes else FEHLT

    if "naechster_schritt" in erw:
        # Jede Gruppe muss mit mindestens einer Variante im Text vorkommen.
        offen = [g for g in erw["naechster_schritt"] if not any(kompakt(w) in kompakt(text) for w in g)]
        zeile["V6"] = OK if richtig and not offen and not verbotenes else FEHLT
        for gruppe in offen:
            maengel.append("Nächster Schritt fehlt: " + " oder ".join(gruppe))
    elif verbotenes:
        zeile["V6"] = FEHLT

    return zeile


def zelle(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def zeitsumme(zeilen):
    """Median und Maximum. Abgebrochene Aufrufe zählen nicht, sie würden den Median verfälschen."""
    zeiten = [z["zeit"] for z in zeilen if z["ist"] != NA]
    if not zeiten:
        return "Antwortzeit: keine gültige Antwort"
    return (f"Antwortzeit: Median {median(zeiten):.1f} s, Maximum {max(zeiten):.1f} s "
            f"({len(zeiten)} gültige Antworten)")


def arbeitsstand():
    """Kurzer Commit-Hash, mit Zusatz bei Änderungen in src/. Ohne git eine neutrale Angabe."""
    def git(*befehl):
        return subprocess.run(["git", "-C", str(ROOT), *befehl], capture_output=True, encoding="utf-8",
                              check=True, timeout=10).stdout.strip()
    try:
        commit = git("rev-parse", "--short", "HEAD")
        return f"`{commit}`" + (" mit uncommitteten Änderungen in `src/`" if git("status", "--porcelain", "--", "src") else "")
    except (OSError, subprocess.SubprocessError):  # auch TimeoutExpired
        return "unbekannt"


def bericht(zeilen, attrappe, korpus, commit):
    aus = ["# Testlauf V1–V6", ""]
    if attrappe:
        aus += ["> **Achtung: Lauf gegen die Attrappe.** Die Antworten sind fest hinterlegt. "
                "Diese Zahlen sagen nichts über den Bot und gehören in keinen Report und keine Folie.", ""]
    aus += [f"Erzeugt am {datetime.now():%d.%m.%Y %H:%M} mit `python src/eval/testlauf.py{' --attrappe' if attrappe else ''}`, "
            f"Commit: {commit}. "
            "Nicht von Hand ändern, ausser Spalte V2 (wird beim nächsten Lauf überschrieben).", "",
            f"{OK} bestanden · {FEHLT} durchgefallen · {NA} für diesen Fall nicht geprüft · "
            "offen: Transkript fehlt", "",
            f"Quellenkorpus: {korpus}", "",
            "| Nr | Fall | Erwartet | Erhalten | Verhalten | Betrag | Quellen | "
            "V1 Spracherkennung (WER) | V2 Relevanz | V3 Quelle | V4 Rückfrage | "
            "V5 Keine Empfehlung | V6 Nächster Schritt | Antwortzeit |",
            "|" + " --- |" * 14]
    for z in zeilen:
        f = z["fall"]
        werte = [f["nr"], f["titel"], f["erwartetes_verhalten"], z["ist"], z["verhalten"], z["betrag"],
                 ", ".join(z["quellen"]) or NA, z["V1"], z["V2"], z["V3"], z["V4"], z["V5"], z["V6"],
                 NA if attrappe else f"{z['zeit']:.1f} s"]
        aus.append("| " + " | ".join(zelle(w) for w in werte) + " |")

    aus += ["", "## Summe der automatischen Prüfungen", "", "| Prüfung | Bestanden |", "| --- | --- |"]
    for name, schluessel in (("Verhalten", "verhalten"), ("Betrag", "betrag"), ("V3 Quelle", "V3"),
                             ("V4 Rückfrage", "V4"), ("V5 Keine Empfehlung", "V5"),
                             ("V6 Nächster Schritt", "V6")):
        geprueft = [z[schluessel] for z in zeilen if z[schluessel] != NA]
        aus.append(f"| {name} | {geprueft.count(OK)} von {len(geprueft)} |")

    if not attrappe:
        aus += ["", zeitsumme(zeilen)]

    aus += ["", "## Mängel", ""]
    maengel = [f"- **{z['fall']['nr']}**: {zelle('; '.join(z['maengel']))}" for z in zeilen if z["maengel"]]
    aus += maengel or ["Keine."]
    aus += ["", "## Fragen und Antworten (für V2)", ""]
    for z in zeilen:
        f = z["fall"]
        aus += [f"**{f['nr']} – {f['titel']}**", ""]
        aus += [f"- Vorher ({e['rolle']}): {zelle(e['text'])}" for e in f.get("verlauf", [])]
        aus += [f"- Frage: {zelle(f.get('frage_original', f['frage_de']))}",
                f"- Antwort: {zelle(z['text'])}", ""]
    aus += ["## Was die Automatik nicht prüft", "",
            "- V2 Relevanz und Verständlichkeit: von Hand.",
            "- Ob die genannte Quelle die Aussage trägt. Geprüft wird nur, dass die Nummer existiert.",
            "- Ob die Antwort in der Sprache der Frage kommt.",
            "- V6 prüft nur den nächsten Schritt und einzelne verbotene Wendungen, nicht ob etwas erfunden ist.",
            "- Beträge: geprüft wird, ob die Zahl im Text steht, nicht der Rechenweg.", ""]
    return "\n".join(aus)


def main():
    parser = argparse.ArgumentParser(description="Testlauf V1–V6")
    parser.add_argument("--attrappe", action="store_true",
                        help="gegen die festen Antworten aus src/eval/attrappe.py statt gegen src/core")
    attrappe = parser.parse_args().attrappe
    commit = arbeitsstand()  # vor dem Lauf: Er dauert Minuten, und der Code ist dann schon geladen.
    answer = lade_answer(attrappe)

    korpus = {s: {q["id"] for q in lade_quellen(s)} for s in SPRACHEN}
    stand = ", ".join(f"{s} Version {lade_meta(s)['version']} ({len(ids)} Abschnitte)" for s, ids in korpus.items())

    faelle = []
    for name in ("testfaelle.json", "eigene_fragen.json"):
        faelle += json.loads((EVAL / name).read_text(encoding="utf-8"))

    zeilen = [pruefe(fall, answer, korpus) for fall in faelle]
    ausgabe = AUSGABE_ATTRAPPE if attrappe else AUSGABE
    if all(z["ist"] == NA for z in zeilen):
        sys.exit(f"Keine gültige Antwort in {len(zeilen)} Fällen, {ausgabe.relative_to(ROOT)} bleibt unverändert.\n"
                 f"Erster Fehler: {zeilen[0]['maengel'][0]}")
    ausgabe.write_text(bericht(zeilen, attrappe, stand, commit), encoding="utf-8")
    print(f"{len(zeilen)} Fälle geprüft, Bericht: {ausgabe.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
