"""Testlauf mit V1–V6. Aufruf aus dem Repo-Root: python src/eval/testlauf.py

Schreibt docs/testlauf.md. Nur Standardbibliothek.
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from knowledge import lade_meta, lade_quellen

from attrappe import answer  # echte Funktion: from core import answer

AUSGABE = ROOT / "docs" / "testlauf.md"

# Wie contracts.VERHALTEN. Nicht importiert, weil contracts.py erst ab Python 3.11 lädt.
VERHALTEN = ("antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin")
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


def rufe_answer(frage, verlauf):
    """Gibt (antwort, fehler) zurück. Ein Absturz in einem Fall beendet den Lauf nicht."""
    try:
        a = answer(frage, [dict(eintrag) for eintrag in verlauf])
        if not (isinstance(a, dict) and isinstance(a.get("typ"), str)
                and isinstance(a.get("text"), str) and isinstance(a.get("quellen"), list)):
            return None, f"Rückgabe hat nicht das Format {{typ, text, quellen}}: {a!r:.120}"
        return a, None
    except Exception as e:  # noqa: BLE001 – jeder Fehler von answer() gehört in die Tabelle
        return None, f"answer() wirft {type(e).__name__}: {e}"


def pruefe(fall, bekannte_quellen):
    erw = fall["erwartung"]
    soll = fall["erwartetes_verhalten"]
    zeile = {"fall": fall, "ist": NA, "quellen": [], "V1": v1(fall), "V2": "",
             "verhalten": FEHLT, "betrag": NA, "V3": NA, "V4": NA, "V5": NA, "V6": NA,
             "maengel": [], "text": NA}
    maengel = zeile["maengel"]
    betraege = erw.get("betraege", [])
    hat_betragspruefung = bool(betraege or erw.get("verbotene_betraege"))

    antwort, fehler = rufe_answer(fall.get("frage_original", fall["frage_de"]), fall.get("verlauf", []))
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

    richtig = typ == soll
    zeile["verhalten"] = OK if richtig else FEHLT
    if not richtig:
        unbekannt = "" if typ in VERHALTEN else " (unbekannter Typ)"
        maengel.append(f"Verhalten: erwartet {soll}, erhalten {typ}{unbekannt}")

    # V3: Quelle vorhanden, wo nötig, und jede genannte Nummer im Korpus
    falsche = [q for q in quellen if q not in bekannte_quellen]
    if falsche:
        zeile["V3"] = FEHLT
        maengel.append("Quelle nicht im Korpus: " + ", ".join(falsche))
    elif quellen:
        zeile["V3"] = OK
    elif erw["quelle_noetig"]:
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


def bericht(zeilen, attrappe, korpus):
    aus = ["# Testlauf V1–V6", ""]
    if attrappe:
        aus += ["> **Achtung: Lauf gegen die Attrappe.** Die Antworten sind fest hinterlegt. "
                "Diese Zahlen sagen nichts über den Bot und gehören in keinen Report und keine Folie.", ""]
    aus += [f"Erzeugt am {datetime.now():%d.%m.%Y %H:%M} mit `python src/eval/testlauf.py`. "
            "Nicht von Hand ändern, ausser Spalte V2 (wird beim nächsten Lauf überschrieben).", "",
            f"{OK} bestanden · {FEHLT} durchgefallen · {NA} für diesen Fall nicht geprüft · "
            "offen: Transkript fehlt", "",
            f"Quellenkorpus: {korpus}", "",
            "| Nr | Fall | Erwartet | Erhalten | Verhalten | Betrag | Quellen | "
            "V1 Spracherkennung (WER) | V2 Relevanz | V3 Quelle | V4 Rückfrage | "
            "V5 Keine Empfehlung | V6 Nächster Schritt |",
            "|" + " --- |" * 13]
    for z in zeilen:
        f = z["fall"]
        werte = [f["nr"], f["titel"], f["erwartetes_verhalten"], z["ist"], z["verhalten"], z["betrag"],
                 ", ".join(z["quellen"]) or NA, z["V1"], z["V2"], z["V3"], z["V4"], z["V5"], z["V6"]]
        aus.append("| " + " | ".join(zelle(w) for w in werte) + " |")

    aus += ["", "## Summe der automatischen Prüfungen", "", "| Prüfung | Bestanden |", "| --- | --- |"]
    for name, schluessel in (("Verhalten", "verhalten"), ("Betrag", "betrag"), ("V3 Quelle", "V3"),
                             ("V4 Rückfrage", "V4"), ("V5 Keine Empfehlung", "V5"),
                             ("V6 Nächster Schritt", "V6")):
        geprueft = [z[schluessel] for z in zeilen if z[schluessel] != NA]
        aus.append(f"| {name} | {geprueft.count(OK)} von {len(geprueft)} |")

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
    # Die IDs bezeichnen in allen Sprachen denselben Abschnitt, Deutsch ist vollständig.
    bekannte_quellen = {q["id"] for q in lade_quellen("de")}
    korpus = f"src/knowledge/quellen.de.json, Version {lade_meta('de')['version']}, {len(bekannte_quellen)} Abschnitte"

    faelle = []
    for name in ("testfaelle.json", "eigene_fragen.json"):
        faelle += json.loads((EVAL / name).read_text(encoding="utf-8"))

    zeilen = [pruefe(fall, bekannte_quellen) for fall in faelle]
    AUSGABE.parent.mkdir(exist_ok=True)
    AUSGABE.write_text(bericht(zeilen, answer.__module__ == "attrappe", korpus), encoding="utf-8")
    print(f"{len(zeilen)} Fälle geprüft, Bericht: {AUSGABE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
