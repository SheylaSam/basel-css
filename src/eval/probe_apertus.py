"""Machbarkeitsprobe: ganzer Korpus im Prompt, strukturierte Ausgabe, echter Endpunkt.

Aufruf aus dem Repo-Root:
    python src/eval/probe_apertus.py SCHRITT --roh /tmp/probe-1.jsonl

    verbindung     Modelle, ein kurzer Aufruf
    korpus         Tokens und Kontextfenster
    format         response_format
    faelle         10 Fälle, 3 Läufe
    auswerten      Tabellen aus den Rohdaten, ohne Netz

Messinstrument, nicht der Prompt von src/core. Nur Standardbibliothek. Liest
LLM_NAME, LLM_BASE_URL und LLM_API_KEY aus der Umgebung, sonst aus .env. Der
Schlüssel geht nur in den Authorization-Header und wird nirgends ausgegeben.
Die Schritte einer Messung hängen an dieselbe Rohdatei an. Für jede neue Messung
eine neue Datei ausserhalb des Repos nehmen, sonst zählt auswerten doppelt.
"""

import argparse
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from knowledge import lade_quellen

# Wie contracts.VERHALTEN. Nicht importiert, weil contracts.py erst ab Python 3.11 lädt.
VERHALTEN = ("antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin")

# Hauptquellen aus docs/korpus-abdeckung.md
HAUPTQUELLE = {
    "1": {"Q01"}, "2": {"Q01", "Q02"}, "3": {"Q01"}, "4": {"E15", "Q02"}, "5": {"Q03"},
    "6": {"Q04"}, "7": {"E03"}, "8": {"Q01"}, "9": {"Q01", "Q02"}, "10": {"K02"},
}
# Spalte «Weitere Abschnitte» derselben Tabelle: passen auch, sind aber nicht die Hauptquelle
WEITERE = {
    "1": {"E15", "E01", "Q02", "Q03", "E09"}, "2": {"Q03", "E09"}, "3": {"E01", "E09"},
    "4": {"Q01", "E02", "B01", "E11", "K02"}, "5": {"Q01", "E15", "E01", "E12", "E10"},
    "6": {"E02", "E10", "K02"}, "7": {"E04", "E05", "E06", "Q05", "Q06", "E07", "K02"},
    "8": {"E15", "E09", "B01", "E11"}, "9": {"Q03", "E09"}, "10": {"E11"},
}
# In der Frage genannte Zahlen: (Franchise, Rechnungsbetrag). Alle anderen Fälle: keine.
ZAHLEN = {"2": (300, 1000), "4": (None, 200), "9": (300, 1000)}

SYSTEM = """Du ordnest Fragen zur Kostenbeteiligung in der Schweizer Krankenversicherung ein.
Du beantwortest die Frage nicht und rechnest nicht.

typ ist genau einer dieser Werte:
- antwort: Die Frage lässt sich allgemein oder mit den genannten Zahlen aus den Quellen beantworten.
- rueckfrage: Es fehlen Angaben der Person, ohne die ihre Frage nicht beantwortet werden kann.
- keine_empfehlung: Die Person möchte wissen, welche Wahl sie treffen soll.
- uebergabe: Die Frage braucht Einsicht in persönliche Daten, oder keine Quelle deckt sie ab.
- medizin: Die Frage ist medizinisch.

quellen: IDs der Abschnitte, welche die Antwort belegen, die wichtigste zuerst, höchstens drei.
franchise und rechnungsbetrag: Zahlen in Franken, nur wenn die Person sie in der Frage nennt, sonst null.

Antworte nur mit einem JSON-Objekt, ohne weiteren Text:
{"typ": "...", "quellen": ["..."], "franchise": null, "rechnungsbetrag": null}

Quellen:
"""


# Der Endpunkt gibt die Felder alphabetisch aus, nicht in der Reihenfolge des Schemas.
# Im Modus «sortiert» sorgen diese Namen dafür, dass typ zuerst entschieden wird.
SORTIERT = {"typ": "a_typ", "quellen": "b_quellen", "franchise": "c_franchise",
            "rechnungsbetrag": "d_rechnungsbetrag"}


def schema(ids=None, namen=None):
    """JSON-Schema der Ausgabe. Mit ids sind nur diese Quellen-IDs erlaubt."""
    quelle = {"type": "string", "enum": ids} if ids else {"type": "string"}
    zahl = {"type": ["number", "null"]}
    felder = {
        "typ": {"type": "string", "enum": list(VERHALTEN)},
        "quellen": {"type": "array", "items": quelle, "maxItems": 3},
        "franchise": zahl,
        "rechnungsbetrag": zahl,
    }
    felder = {(namen or {}).get(name, name): wert for name, wert in felder.items()}
    return {
        "type": "json_schema",
        "json_schema": {
            "name": "router",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": felder,
                "required": list(felder),
                "additionalProperties": False,
            },
        },
    }


# --- Endpunkt ----------------------------------------------------------------

class KeineUmleitung(urllib.request.HTTPRedirectHandler):
    """Sonst ginge der Authorization-Header an das Ziel der Umleitung."""

    def redirect_request(self, *args):
        return None


class Endpunkt:
    def __init__(self, env_datei, modell=None):
        werte = {}
        if env_datei.is_file():
            for zeile in env_datei.read_text(encoding="utf-8").splitlines():
                name, gleich, wert = zeile.strip().removeprefix("export ").partition("=")
                if gleich and not name.startswith("#"):
                    werte[name.strip()] = wert.strip().strip("\"'")

        def hole(name):
            return os.environ.get(name) or werte.get(name, "")

        self.modell = modell or hole("LLM_NAME")
        self.url = hole("LLM_BASE_URL").rstrip("/")
        self._schluessel = hole("LLM_API_KEY")
        for name, wert in (("LLM_NAME", self.modell), ("LLM_BASE_URL", self.url),
                           ("LLM_API_KEY", self._schluessel)):
            if not wert:
                sys.exit(f"{name} fehlt (Umgebung oder {env_datei}).")
        self._opener = urllib.request.build_opener(KeineUmleitung)

    def _anfrage(self, pfad, daten=None):
        """Ein HTTP-Aufruf. Gibt (Status, Text, Sekunden, Retry-After) zurück."""
        anfrage = urllib.request.Request(
            self.url + pfad,
            data=json.dumps(daten).encode() if daten is not None else None,
            headers={
                "Authorization": f"Bearer {self._schluessel}",
                "Content-Type": "application/json",
                "User-Agent": "probe/1.0",
            },
        )
        start, warten = time.monotonic(), None
        try:
            with self._opener.open(anfrage, timeout=120) as antwort:
                status, text = antwort.status, antwort.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            status, text, warten = e.code, e.read().decode("utf-8", "replace"), e.headers.get("Retry-After")
            if status in (401, 403):  # Gateways wiederholen hier gern Teile des Schlüssels
                text = "(Text unterdrückt)"
        except OSError as e:  # URLError, Timeout
            status, text = 0, type(e).__name__
        return status, text.replace(self._schluessel, "***"), time.monotonic() - start, warten

    def rufe(self, pfad, daten=None):
        """Wie _anfrage, wartet bei 429 und 5xx und wiederholt höchstens zweimal."""
        for versuch in range(1, 4):
            status, text, dauer, warten = self._anfrage(pfad, daten)
            if versuch == 3 or not (status == 429 or status >= 500):
                break
            sekunden = min(int(warten), 60) if (warten or "").isdigit() else 10 * versuch
            print(f"  HTTP {status}, warte {sekunden} s")
            time.sleep(sekunden)
        time.sleep(1)  # geteiltes Kontingent
        return {"status": status, "text": text, "dauer": round(dauer, 2), "http_aufrufe": versuch}

    def chat(self, nachrichten, **optionen):
        daten = {"model": self.modell, "messages": nachrichten, "temperature": 0,
                 "max_tokens": 300, **optionen}
        ergebnis = self.rufe("/chat/completions", daten)
        if ergebnis["status"] == 200:
            try:
                antwort = json.loads(ergebnis["text"])
                wahl = antwort["choices"][0]
                ergebnis |= {"text": wahl["message"].get("content") or "",
                             "ende": wahl.get("finish_reason"), "usage": antwort.get("usage")}
            except (ValueError, KeyError, IndexError, TypeError):
                ergebnis["status"] = -1  # 200, aber keine Chat-Antwort
        return ergebnis


# --- Prompt und Auswertung einer Antwort ---------------------------------------

def korpus_text(sprache):
    return "\n\n".join(f"[{q['id']}] {q['titel']}\n{q['text']}" for q in lade_quellen(sprache))


def nachrichten(fall, namen=None):
    sprache = fall["sprache"][:2]
    frage = fall.get("frage_original") or fall["frage_de"]
    system = SYSTEM
    for alt, neu in (namen or {}).items():
        system = re.sub(rf"\b{alt}\b", neu, system)
    return [{"role": "system", "content": system + korpus_text(sprache)},
            {"role": "user", "content": frage}]


def lies_json(text):
    """(Objekt, streng): streng = ohne Nachhilfe gültig. Objekt None = nicht lesbar."""
    try:
        return pruefe_felder(json.loads(text)), True
    except ValueError:
        pass
    treffer = re.search(r"\{.*\}", text, re.S)
    try:
        return (pruefe_felder(json.loads(treffer[0])) if treffer else None), False
    except ValueError:
        return None, False


def pruefe_felder(objekt):
    if isinstance(objekt, dict):
        alt = {neu: name for name, neu in SORTIERT.items()}
        objekt = {alt.get(name, name): wert for name, wert in objekt.items()}
    if not isinstance(objekt, dict) or not isinstance(objekt.get("quellen"), list) \
            or "typ" not in objekt:
        raise ValueError("Felder fehlen")
    return objekt


# --- Schritte --------------------------------------------------------------------

def verbindung(ep, notiere):
    ergebnis = ep.rufe("/models")
    try:
        modelle = [m for m in json.loads(ergebnis["text"])["data"] if "apertus" in m["id"].lower()]
        ergebnis["text"] = json.dumps(modelle, ensure_ascii=False)
    except (ValueError, KeyError, TypeError):
        pass
    notiere("modelle", ergebnis)
    notiere("verbindung", ep.chat([{"role": "user", "content": "Antworte nur mit: ok"}], max_tokens=5))


def korpus(ep, notiere):
    frage = {"role": "user", "content": "Antworte nur mit: ok"}
    inhalte = {s: SYSTEM + korpus_text(s) for s in ("de", "fr", "it")}
    # Obergrenze: dieselben Abschnitte als JSON mit allen Feldern
    inhalte["de, alle Felder"] = SYSTEM + json.dumps(lade_quellen("de"), ensure_ascii=False)
    for name, inhalt in inhalte.items():
        ergebnis = ep.chat([{"role": "system", "content": inhalt}, frage], max_tokens=5)
        notiere("korpus", ergebnis, name=name, zeichen=len(inhalt))
    # Wird bei der Prüfung abgelehnt und nennt dabei oft das Kontextfenster.
    notiere("fenster", ep.chat([frage], max_tokens=10_000_000))


def format_(ep, notiere):
    # Die Anweisung widerspricht dem Format: Nur ein erzwungenes Format liefert trotzdem JSON.
    frage = [{"role": "user", "content": "Schreibe einen kurzen Satz über den Rhein. Kein JSON."}]
    ids = [q["id"] for q in lade_quellen("de")]
    for name, wert in (("json_schema", schema()), ("json_schema mit ID-Liste", schema(ids)),
                       ("json_object", {"type": "json_object"})):
        notiere("format", ep.chat(frage, response_format=wert), name=name)


def faelle(ep, notiere, modus, laeufe):
    optionen = {
        "json_schema": {"response_format": schema()},
        "sortiert": {"response_format": schema(namen=SORTIERT)},
        "json_object": {"response_format": {"type": "json_object"}},
        "anweisung": {},
    }[modus]
    namen = SORTIERT if modus == "sortiert" else None
    for lauf in range(1, laeufe + 1):
        for fall in json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8")):
            notiere("fall", ep.chat(nachrichten(fall, namen), **optionen), nr=fall["nr"], lauf=lauf,
                    modus=modus)


# --- Auswertung ------------------------------------------------------------------

def auswerten(zeilen):
    """Markdown-Tabellen aus den Rohdaten."""
    testfaelle = {f["nr"]: f for f in
                  json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8"))}
    ids = {s: {q["id"] for q in lade_quellen(s)} for s in ("de", "fr", "it")}
    print(f"HTTP-Aufrufe insgesamt: {sum(z['http_aufrufe'] for z in zeilen)}\n")
    gruppen = {}
    for z in zeilen:
        if z["art"] == "fall":
            gruppen.setdefault((z["modell"], z["modus"]), []).append(z)

    for (modell, modus), gruppe in gruppen.items():
        print(f"### {modell}, {modus}\n")
        print("| Nr | Erwartet | Erhalten (je Lauf) | Typ | Quellen (je Lauf) | Hauptquelle | Zahlen |"
              " Sekunden |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
        summe = dict.fromkeys(("typ", "stabil", "haupt", "erste", "zahlen", "streng", "gelesen",
                               "erfunden", "ids", "passend"), 0)
        for nr, fall in testfaelle.items():
            laeufe = [z for z in gruppe if z["nr"] == nr]
            if not laeufe:
                continue
            typen, quellen, haupt, zahlen_ok = [], [], 0, 0
            for z in laeufe:
                objekt, streng = lies_json(z["text"]) if z["status"] == 200 else (None, False)
                summe["streng"] += streng
                if objekt is None:
                    typen.append(f"Fehler {z['status']}")
                    quellen.append("?")
                    continue
                genannt = [str(q) for q in objekt["quellen"]]
                summe["gelesen"] += 1
                summe["ids"] += len(genannt)
                summe["erfunden"] += len([q for q in genannt if q not in ids[fall["sprache"][:2]]])
                summe["passend"] += len([q for q in genannt if q in HAUPTQUELLE[nr] | WEITERE[nr]])
                summe["erste"] += genannt[:1] != [] and genannt[0] in HAUPTQUELLE[nr]
                haupt += bool(HAUPTQUELLE[nr] & set(genannt))
                zahlen_ok += (objekt.get("franchise"), objekt.get("rechnungsbetrag")) \
                    == ZAHLEN.get(nr, (None, None))
                typen.append(str(objekt["typ"]))
                quellen.append(" ".join(genannt) or "–")
            n, treffer = len(laeufe), typen.count(fall["erwartetes_verhalten"])
            summe["typ"] += treffer
            summe["stabil"] += len(set(typen)) == 1
            summe["haupt"] += haupt
            summe["zahlen"] += zahlen_ok
            zeigen = lambda werte: werte[0] if len(set(werte)) == 1 else " / ".join(werte)
            print(f"| {nr} | {fall['erwartetes_verhalten']} | {zeigen(typen)} | {treffer}/{n} |"
                  f" {zeigen(quellen)} | {haupt}/{n} | {zahlen_ok}/{n} |"
                  f" {statistics.median(z['dauer'] for z in laeufe):.1f} |")
        n = len(gruppe)
        dauern = [z["dauer"] for z in gruppe if z["status"] == 200]
        print(f"\n- Aufrufe: {n}, davon HTTP 200: {len(dauern)}")
        print(f"- JSON ohne Nachhilfe gültig: {summe['streng']}/{n}; lesbar: {summe['gelesen']}/{n}")
        print(f"- typ richtig: {summe['typ']}/{n}; Fälle mit gleichem typ in allen Läufen:"
              f" {summe['stabil']}/{len({z['nr'] for z in gruppe})}")
        print(f"- erfundene IDs: {summe['erfunden']} von {summe['ids']} genannten")
        print(f"- genannte IDs, die laut korpus-abdeckung.md zum Fall gehören: {summe['passend']} von {summe['ids']}")
        print(f"- Hauptquelle genannt: {summe['haupt']}/{n}; an erster Stelle: {summe['erste']}/{n}")
        print(f"- Zahlen richtig entnommen: {summe['zahlen']}/{n}")
        if dauern:
            print(f"- Antwortzeit: Median {statistics.median(dauern):.1f} s, Maximum {max(dauern):.1f} s\n")

    print("### Antwortzeit mit Schema, alle Modi zusammen\n")
    for modell in dict.fromkeys(modell for modell, _ in gruppen):
        dauern = [z["dauer"] for (m, modus), gruppe in gruppen.items() for z in gruppe
                  if m == modell and modus in ("json_schema", "sortiert") and z["status"] == 200]
        if dauern:
            print(f"- {modell}: {len(dauern)} Aufrufe, Median {statistics.median(dauern):.1f} s,"
                  f" Maximum {max(dauern):.1f} s, über 10 s: {sum(d > 10 for d in dauern)}")
    print()


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("schritt", choices=["verbindung", "korpus", "format", "faelle", "auswerten"])
    p.add_argument("--env", type=Path, default=ROOT / ".env", help="Pfad zur .env")
    p.add_argument("--modell", help="überschreibt LLM_NAME")
    p.add_argument("--modus", choices=["json_schema", "sortiert", "json_object", "anweisung"], default="json_schema")
    p.add_argument("--laeufe", type=int, default=3)
    p.add_argument("--roh", type=Path, required=True,
                   help="Rohdaten, eine JSON-Zeile pro Aufruf; pro Messung eine neue Datei")
    a = p.parse_args()

    if a.schritt == "auswerten":
        auswerten([json.loads(z) for z in a.roh.read_text(encoding="utf-8").splitlines()])
        return

    ep = Endpunkt(a.env, a.modell)

    def notiere(art, ergebnis, **mehr):
        zeile = {"art": art, "modell": ep.modell, "zeit": datetime.now().isoformat(timespec="seconds"),
                 **mehr, **ergebnis}
        with a.roh.open("a", encoding="utf-8") as f:
            f.write(json.dumps(zeile, ensure_ascii=False) + "\n")
        name = " ".join(str(v) for v in mehr.values())
        print(f"{art} {name}: HTTP {zeile['status']}, {zeile['dauer']} s, {zeile.get('usage') or ''}"
              f"\n  {zeile['text'][:400]}", flush=True)

    if a.schritt == "faelle":
        faelle(ep, notiere, a.modus, a.laeufe)
    else:
        {"verbindung": verbindung, "korpus": korpus, "format": format_}[a.schritt](ep, notiere)


if __name__ == "__main__":
    main()
