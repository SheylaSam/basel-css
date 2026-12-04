"""Dialektfassung messen: Zahlen, Fachbegriffe, Unterschied je Dialekt, Blindprobe.

Aufruf aus dem Repo-Root, mit LLM_NAME, LLM_BASE_URL und LLM_API_KEY in der Umgebung:

    python3.12 src/eval/dialekt_messen.py                                   # Etikett main, src dieses Repos
    python3.12 src/eval/dialekt_messen.py --etikett NAME --src PFAD/src     # anderen Stand von core messen
    python3.12 src/eval/dialekt_messen.py --nur-bericht                     # nur neu auswerten, kein Netz

Teil 1: die acht deutschen Testfälle mit dem Dialekt der Aufnahme, daneben ohne Dialekt für die Zeit.
Teil 2: die hochdeutsche Antwort auf Fall 2 in allen acht Dialekten, paarweise Abstände.
Teil 3: Blindprobe, Apertus ordnet jede Fassung aus Teil 2 einem Dialekt zu.

Rohdaten liegen in build/dialekt-messung.json (nicht im Repo), ein Eintrag pro Etikett mit
dem Commit des gemessenen src. Der Bericht ist docs/dialekt-messung.md: Text oberhalb der
Marke bleibt stehen, alles darunter wird ersetzt. Auf der Konsole stehen keine Antworttexte.
"""

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[1]

ROHDATEN = ROOT / "build" / "dialekt-messung.json"
BERICHT = ROOT / "docs" / "dialekt-messung.md"
MARKE = "<!-- Ab hier erzeugt von src/eval/dialekt_messen.py, nicht von Hand ändern -->"

# Dialekt der Aufnahme in testfaelle.json → Code in core.dialekt.DIALEKTE
DIALEKT_CODE = {"Basel": "bs", "Bern": "be", "Wallis": "vs", "Innerschweiz": "lu"}

# Fall mit Rechnung 1'000 und Franchise 300: Ausgangstext für Teil 2
AUSGANGSFALL = "2"

# Wahlmöglichkeiten der Blindprobe. Eigene Namen, damit die Probe nicht an den
# Beschreibungen in core hängt, die ein Branch ändern kann.
NAMEN = {"bs": "Baseldeutsch", "zh": "Zürichdeutsch", "ag": "Aargauerdeutsch", "be": "Berndeutsch",
         "lu": "Luzernerdeutsch", "sg": "St. Gallerdeutsch", "gr": "Bündnerdeutsch", "vs": "Walliserdeutsch"}
KONTROLLE = "hochdeutsch"
KONTROLLE_NAME = "Hochdeutsch"

# Fachbegriffe, die core laut Prompt unverändert lassen soll. Endungen (Prämien) zählen mit.
BEGRIFFE = ("Franchise", "Selbstbehalt", "Prämie", "Grundversicherung", "Kundenservice-Center")

# Warum keine Fassung entstand. None: answer() hat umschreiben() gar nicht aufgerufen,
# z.B. bei einer festen Antwort nach einer harten Regel.
GRUENDE = {"Zeitbudget": "Zeitbudget von answer() aufgebraucht", "Gateway": "Gateway-Fehler",
           "verworfen": "von umschreiben() verworfen", "Ausnahme": "Ausnahme in umschreiben()",
           None: "umschreiben() nicht aufgerufen"}

GRENZE = "Ein Modell beurteilt hier die Ausgabe desselben Modells. Das ersetzt kein Urteil von Muttersprachlern."

_ZAHL = re.compile(r"\d[\d'’]*(?:[.,]\d+)?")


# --- Prüfungen ---------------------------------------------------------------------

def _zahlen(text):
    """Zahlen als Liste, Tausendertrenner entfernt: 1’000 und 1'000 → 1000, 2,5 → 2.5."""
    return sorted(z.replace("’", "").replace("'", "").replace(",", ".") for z in _ZAHL.findall(text))


def zahlen_gleich(a: str, b: str) -> bool:
    return _zahlen(a) == _zahlen(b)


def _begriffe(text):
    return {b for b in BEGRIFFE if re.search(rf"\b{re.escape(b)}", text, re.I)}


def begriffe_gleich(a: str, b: str) -> bool:
    """Dieselben Fachbegriffe kommen vor, in unveränderter Schreibweise."""
    return _begriffe(a) == _begriffe(b)


def abstand(a: str, b: str) -> float:
    """1 minus Jaccard-Übereinstimmung der kleingeschriebenen Wörter: 0 gleich, 1 nichts gemeinsam."""
    wa, wb = set(re.findall(r"\w+", a.lower())), set(re.findall(r"\w+", b.lower()))
    if not wa | wb:
        return 0.0
    return 1 - len(wa & wb) / len(wa | wb)


# --- Messung -----------------------------------------------------------------------

def messen(faelle, answer, umschreiben, codes, urteil, schritte=None):
    """Alle drei Teile. schritte: Liste, in die ein Beobachter von umschreiben() je Aufruf
    {"sekunden", "grund"} anhängt; ohne Beobachter bleiben diese Felder leer."""
    schritte = [] if schritte is None else schritte
    roh = {"teil1": [], "teil2": {}, "teil3": []}
    ohne = {}

    for fall in (f for f in faelle if f["sprache"].startswith("de")):
        code = DIALEKT_CODE[fall["dialekt"]]
        start = time.monotonic()
        ohne[fall["nr"]] = answer(fall["frage_de"], [], sprache="de")
        sekunden_ohne = time.monotonic() - start
        vorher = len(schritte)
        start = time.monotonic()
        a = answer(fall["frage_de"], [], sprache="de", dialekt=code)
        sekunden_mit = time.monotonic() - start
        schritt = schritte[-1] if len(schritte) > vorher else {}
        roh["teil1"].append({
            "nr": fall["nr"], "dialekt": fall["dialekt"], "code": code, "typ": a.get("typ"),
            "text": a.get("text", ""), "text_dialekt": a.get("text_dialekt"),
            "sekunden_mit": sekunden_mit, "sekunden_ohne": sekunden_ohne,
            "sekunden_dialekt": schritt.get("sekunden"), "grund_dialekt": schritt.get("grund")})
        print(f"Teil 1, Fall {fall['nr']} ({code}): {sekunden_ohne:.1f} s ohne, {sekunden_mit:.1f} s mit Dialekt, "
              f"Dialektfassung {'ja' if a.get('text_dialekt') else 'nein'}", flush=True)

    ausgang = ohne.get(AUSGANGSFALL) or answer(
        next(f for f in faelle if f["nr"] == AUSGANGSFALL)["frage_de"], [], sprache="de")
    roh["teil2"] = {"ausgang": ausgang.get("text", ""), "typ": ausgang.get("typ"), "fassungen": {}}
    for code in codes:
        vorher = len(schritte)
        start = time.monotonic()
        text = umschreiben(roh["teil2"]["ausgang"], code)
        sekunden = time.monotonic() - start
        grund = schritte[-1]["grund"] if len(schritte) > vorher else None
        roh["teil2"]["fassungen"][code] = {"text": text, "sekunden": sekunden, "grund": grund}
        print(f"Teil 2, {code}: {sekunden:.1f} s, Fassung {'ja' if text else 'nein'}", flush=True)

    proben = [(c, f["text"]) for c, f in roh["teil2"]["fassungen"].items() if f["text"]]
    for fassung, text in proben + [(KONTROLLE, roh["teil2"]["ausgang"])]:
        start = time.monotonic()
        zeile = {"fassung": fassung, **urteil(text), "sekunden": time.monotonic() - start}
        roh["teil3"].append(zeile)
        print(f"Teil 3, {fassung}: {zeile.get('urteil') or zeile.get('fehler')}", flush=True)
    return roh


class _KeineUmleitung(urllib.request.HTTPRedirectHandler):
    """Sonst ginge der Authorization-Header an das Ziel der Umleitung."""

    def redirect_request(self, *args):
        return None


def blindprobe(text):
    """Apertus (LLM_NAME) wählt per json_schema-enum einen Dialekt oder Hochdeutsch.

    core.llm.chat kennt nur json_object, darum ein eigener Aufruf. Ein einziges Feld,
    die alphabetische Reihenfolge der Ausgabe (docs/apertus-probe.md) spielt keine Rolle."""
    wahl = [*NAMEN.values(), KONTROLLE_NAME]
    body = {
        "model": os.environ["LLM_NAME"],
        "messages": [
            {"role": "system", "content": "Du bestimmst, in welcher Mundart der Deutschschweiz oder ob auf "
                                          "Hochdeutsch ein Text geschrieben ist. Wähle genau einen Wert."},
            {"role": "user", "content": text},
        ],
        "temperature": 0, "max_tokens": 50, "stream": False,
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "dialekt", "strict": True,
            "schema": {"type": "object", "properties": {"dialekt": {"type": "string", "enum": wahl}},
                       "required": ["dialekt"], "additionalProperties": False}}},
    }
    oeffner = urllib.request.build_opener(_KeineUmleitung)
    fehler = None
    for versuch in range(3):
        anfrage = urllib.request.Request(
            os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}", "Content-Type": "application/json"})
        try:
            with oeffner.open(anfrage, timeout=60) as antwort:
                inhalt = json.loads(antwort.read().decode("utf-8"))["choices"][0]["message"].get("content") or ""
            gewaehlt = json.loads(inhalt).get("dialekt")
            return {"urteil": gewaehlt} if gewaehlt in wahl else {"urteil": None, "fehler": "Wert ausserhalb der Liste"}
        except urllib.error.HTTPError as e:
            fehler = f"HTTP {e.code}"
            if e.code not in (429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as e:
            fehler = type(e).__name__
        time.sleep(2 * (versuch + 1))
    return {"urteil": None, "fehler": fehler}


def commit_von(src):
    """Kurzer Commit des gemessenen src, mit «+lokal», wenn src/core uncommittete Änderungen hat."""
    def git(*args):
        return subprocess.run(["git", "-C", str(src), *args], capture_output=True, text=True).stdout.strip()
    commit = git("rev-parse", "--short", "HEAD") or "unbekannt"
    return commit + ("+lokal" if git("status", "--porcelain", "--", "core") else "")


def beobachter(original, llm, schritte):
    """umschreiben() mit Zeit und Grund, falls keine Fassung herauskommt; hängt je Aufruf
    {"sekunden", "grund"} an schritte an. llm ist das Modul core.llm des gemessenen Stands."""

    def beobachtet(text, code):
        fehler = []
        chat = llm.chat

        def chat_merkt(*args, **kwargs):
            try:
                return chat(*args, **kwargs)
            except llm.LLMFehler as e:
                fehler.append("Zeitbudget" if "Zeitbudget" in str(e) else "Gateway")
                raise

        start, grund = time.monotonic(), "Ausnahme"
        try:
            with patch.object(llm, "chat", chat_merkt):
                aus = original(text, code)
            grund = "ok" if aus else (fehler[-1] if fehler else "verworfen")
            return aus
        finally:
            # Auch eine andere Ausnahme als LLMFehler wird festgehalten, answer() fängt sie ab.
            schritte.append({"sekunden": time.monotonic() - start, "grund": grund})

    return beobachtet


def miss(src):
    """core aus src laden und alle drei Teile gegen den echten Endpunkt messen."""
    sys.path.insert(0, str(src))
    import core
    from core import dialekt, llm

    if Path(core.__file__).resolve().parent != (src / "core").resolve():
        sys.exit(f"core kommt aus {Path(core.__file__).parent}, nicht aus {src}.")
    if not llm.konfiguriert():
        sys.exit("LLM_NAME, LLM_BASE_URL oder LLM_API_KEY fehlt.")

    schritte = []
    beobachtet = beobachter(dialekt.umschreiben, llm, schritte)

    faelle = json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8"))
    kopf = {"commit": commit_von(src), "datum": f"{datetime.now():%d.%m.%Y %H:%M}", "modell": llm.modellname()}
    # answer() holt umschreiben bei jedem Aufruf aus core.dialekt, darum greift der Beobachter dort.
    with patch.object(dialekt, "umschreiben", beobachtet):
        return {**kopf, **messen(faelle, core.answer, beobachtet, list(dialekt.DIALEKTE), blindprobe, schritte)}


# --- Bericht -----------------------------------------------------------------------

def tabelle(kopf, zeilen):
    def zelle(w):
        return str(w).replace("|", "\\|").replace("\n", "<br>")
    return ["| " + " | ".join(kopf) + " |", "|" + " --- |" * len(kopf),
            *("| " + " | ".join(map(zelle, z)) + " |" for z in zeilen), ""]


def _sek(x):
    return "–" if x is None else f"{x:.1f} s"


def _ja(b):
    return "ja" if b else "nein"


def _median(werte):
    werte = [w for w in werte if w is not None]
    return statistics.median(werte) if werte else None


def _paare(fassungen):
    """Paarweise Abstände der vorhandenen Fassungen: {(a, b): abstand}."""
    da = [c for c, f in fassungen.items() if f["text"]]
    return {(a, b): abstand(fassungen[a]["text"], fassungen[b]["text"])
            for i, a in enumerate(da) for b in da[i + 1:]}


def _je_dialekt(e):
    """Median des Abstands jeder Fassung zu den übrigen vorhandenen Fassungen: {code: wert oder None}."""
    paare = _paare(e["teil2"]["fassungen"])
    return {c: _median([d for (a, b), d in paare.items() if c in (a, b)]) for c in e["teil2"]["fassungen"]}


def _kennzahlen(e):
    t1 = e["teil1"]
    mit = [z for z in t1 if z["text_dialekt"]]
    fassungen = e["teil2"]["fassungen"]
    paare = _paare(fassungen)
    urteile = {z["fassung"]: z.get("urteil") for z in e["teil3"]}
    return {
        "vorhanden": f"{len(mit)} von {len(t1)}",
        "zahlen": f"{sum(zahlen_gleich(z['text'], z['text_dialekt']) for z in mit)} von {len(mit)}",
        "begriffe": f"{sum(begriffe_gleich(z['text'], z['text_dialekt']) for z in mit)} von {len(mit)}",
        "schritt": _sek(_median(z["sekunden_dialekt"] for z in t1)),
        "schritt_n": sum(z["sekunden_dialekt"] is not None for z in t1),
        "teil2": f"{sum(bool(f['text']) for f in fassungen.values())} von {len(fassungen)}",
        "null": sum(d == 0 for d in paare.values()),
        "paar_median": "–" if not paare else f"{statistics.median(paare.values()):.2f}",
        # Nenner: alle angefragten Fassungen. Eine fehlende Fassung gilt als nicht erkannt.
        "blind": f"{sum(urteile.get(c) == NAMEN.get(c) for c in fassungen)} von {len(fassungen)}",
    }


def _teil1(e):
    t1 = e["teil1"]
    mit = [z for z in t1 if z["text_dialekt"]]
    k = _kennzahlen(e)
    ohne_fassung = [z for z in t1 if not z["text_dialekt"]]
    gruende = {}
    for z in ohne_fassung:
        g = GRUENDE.get(z["grund_dialekt"], "Grund nicht erfasst")
        gruende[g] = gruende.get(g, 0) + 1
    aus = ["#### Teil 1: eigener Dialekt je Testfall", "",
           "`answer(frage_de, [], sprache=\"de\", dialekt=Code)` für die acht deutschen Testfälle, Code nach dem "
           "Dialekt der Aufnahme. Zahlen, Begriffe und Abstand vergleichen `text` und `text_dialekt` derselben Antwort.",
           "",
           f"- Dialektfassung vorhanden: {k['vorhanden']}"
           + (" (keine Dialektfassung: " + ", ".join(f"{n}× {g}" for g, n in gruende.items()) + ")"
              if gruende else ""),
           f"- Zahlen gleich: {k['zahlen']}. Begriffe gleich: {k['begriffe']}.",
           f"- Zeit pro Aufruf (Median): mit Dialekt {_sek(_median(z['sekunden_mit'] for z in t1))}, "
           f"ohne {_sek(_median(z['sekunden_ohne'] for z in t1))}. Dialektschritt allein (nur Aufrufe, in denen answer() "
           f"umschreiben() aufrief, {k['schritt_n']} von {len(t1)}): Median {k['schritt']}, "
           f"höchstens {_sek(max((z['sekunden_dialekt'] for z in t1 if z['sekunden_dialekt'] is not None), default=None))}.",
           ""]
    zeilen = []
    for z in t1:
        da = bool(z["text_dialekt"])
        zeilen.append([
            z["nr"], f"{z['dialekt']} (`{z['code']}`)", z["typ"] or "–",
            "ja" if da else "keine Dialektfassung (" + GRUENDE.get(z["grund_dialekt"], "Grund nicht erfasst") + ")",
            _ja(zahlen_gleich(z["text"], z["text_dialekt"])) if da else "–",
            _ja(begriffe_gleich(z["text"], z["text_dialekt"])) if da else "–",
            f"{abstand(z['text'], z['text_dialekt']):.2f}" if da else "–",
            _sek(z["sekunden_mit"]), _sek(z["sekunden_ohne"]), _sek(z["sekunden_dialekt"])])
    aus += tabelle(["Fall", "Dialekt", "Typ", "Dialektfassung", "Zahlen gleich", "Begriffe gleich",
                    "Abstand zum Hochdeutschen", "Zeit mit Dialekt", "Zeit ohne", "Dialektschritt"], zeilen)
    if not mit:
        aus += ["Keine Dialektfassung, Zahlen und Begriffe nicht prüfbar.", ""]
    return aus


def _teil2(e):
    t2 = e["teil2"]
    fassungen = t2["fassungen"]
    codes = list(fassungen)
    paare = _paare(fassungen)
    aus = ["#### Teil 2: ein Text in acht Dialekten", "",
           f"Hochdeutsche Antwort auf Fall {AUSGANGSFALL} (Typ `{t2.get('typ')}`), dann `umschreiben(text, code)` "
           "für jeden Code. Abstand: 1 minus Jaccard-Übereinstimmung der kleingeschriebenen Wörter, "
           "0 heisst gleicher Wortschatz, 1 heisst kein gemeinsames Wort.", "",
           f"- Fassungen vorhanden: {_kennzahlen(e)['teil2']}", ""]
    zeilen = []
    for c, f in fassungen.items():
        da = bool(f["text"])
        zeilen.append([f"{NAMEN.get(c, c)} (`{c}`)",
                       "ja" if da else "keine (" + GRUENDE.get(f.get("grund"), "Grund nicht erfasst") + ")",
                       _ja(zahlen_gleich(t2["ausgang"], f["text"])) if da else "–",
                       _ja(begriffe_gleich(t2["ausgang"], f["text"])) if da else "–",
                       f"{abstand(t2['ausgang'], f['text']):.2f}" if da else "–", _sek(f["sekunden"])])
    aus += tabelle(["Dialekt", "Fassung", "Zahlen gleich", "Begriffe gleich", "Abstand zum Hochdeutschen", "Zeit"],
                   zeilen)

    aus += ["Paarweise Abstände zwischen den Dialekten:", ""]
    zeilen = []
    for a in codes:
        zeile = [f"`{a}`"]
        for b in codes:
            d = paare.get((a, b), paare.get((b, a)))
            zeile.append("·" if a == b else "–" if d is None else f"{d:.2f}")
        zeilen.append(zeile)
    aus += tabelle(["", *(f"`{c}`" for c in codes)], zeilen)
    null = [(a, b) for (a, b), d in paare.items() if d == 0]
    aus += [f"- Mangel: Abstand 0 zwischen {a} und {b}, die beiden Fassungen haben denselben Wortschatz."
            for a, b in null] or ["- Kein Paar mit Abstand 0."]
    if paare:
        (a, b), d = min(paare.items(), key=lambda p: p[1])
        aus += [f"- Abstand zwischen zwei Dialekten: Median {statistics.median(paare.values()):.2f}, "
                f"kleinster {d:.2f} ({a} und {b}), grösster {max(paare.values()):.2f}."]
    return aus + [""]


def _teil3(e):
    kontrolle = [z for z in e["teil3"] if z["fassung"] == KONTROLLE]
    aus = ["#### Teil 3: Blindprobe", "",
           f"Apertus (`{e.get('modell') or 'LLM_NAME'}`) bekommt jede Fassung aus Teil 2 ohne Angabe des Dialekts "
           "und wählt per `json_schema`-`enum` einen der acht Dialekte oder Hochdeutsch. "
           "Kontrolle: der hochdeutsche Ausgangstext.", "", GRENZE, "",
           f"- Richtig erkannt: {_kennzahlen(e)['blind']}"]
    for z in kontrolle:
        aus += [f"- Kontrolle Hochdeutsch: erkannt als {z.get('urteil') or 'Fehler: ' + str(z.get('fehler'))}"]
    aus += [""]
    geprueft = {z["fassung"]: z for z in e["teil3"]}
    zeilen = []
    for c in [*e["teil2"]["fassungen"], KONTROLLE]:
        z = geprueft.get(c)
        name = f"{NAMEN.get(c, KONTROLLE_NAME)} (`{c}`)"
        if z is None:
            zeilen.append([name, "keine Fassung, nicht erkannt", "nein", "–"])
            continue
        zeilen.append([name, z.get("urteil") or f"Fehler: {z.get('fehler')}",
                       _ja(z.get("urteil") == NAMEN.get(c, KONTROLLE_NAME)), _sek(z.get("sekunden"))])
    return aus + tabelle(["Fassung", "Urteil Apertus", "richtig", "Zeit"], zeilen)


def _gegenlesen(e):
    aus = ["#### Zum Gegenlesen", "",
           "Alle Fassungen wörtlich. Die letzte Spalte ist für das Urteil von Muttersprachlern frei gelassen.", "",
           "Teil 1, Antwort und Dialektfassung desselben Aufrufs:", ""]
    aus += tabelle(["Fall", "Dialekt", "Hochdeutsch", "Dialektfassung", "Urteil Muttersprachler"],
                   [[z["nr"], z["code"], z["text"], z["text_dialekt"] or "keine Dialektfassung", ""]
                    for z in e["teil1"]])
    aus += [f"Teil 2, Ausgangstext (Fall {AUSGANGSFALL}):", "", "> " + e["teil2"]["ausgang"].replace("\n", "\n> "), ""]
    aus += tabelle(["Dialekt", "Fassung", "Urteil Muttersprachler"],
                   [[f"{NAMEN.get(c, c)} (`{c}`)", f["text"] or "keine Fassung", ""]
                    for c, f in e["teil2"]["fassungen"].items()])
    return aus


def bericht(roh):
    aus = ["## Messwerte", "", "### Überblick", ""]
    zeilen = []
    for etikett, e in roh.items():
        k = _kennzahlen(e)
        zeilen.append([etikett, f"`{e['commit']}`", e["datum"], k["vorhanden"], k["zahlen"], k["begriffe"],
                       k["schritt"], k["teil2"], k["null"], k["paar_median"], k["blind"]])
    aus += tabelle(["Etikett", "Commit", "Gemessen am", "Teil 1: Dialektfassung", "Zahlen gleich",
                    "Begriffe gleich", "Dialektschritt (Median)", "Teil 2: Fassungen", "Paare mit Abstand 0",
                    "Abstand zwischen Dialekten (Median)", "Blindprobe richtig"], zeilen)
    aus += ["Abstand je Dialekt zu den übrigen Fassungen aus Teil 2 (Median über die Zeile der Matrix):", ""]
    je = {etikett: _je_dialekt(e) for etikett, e in roh.items()}
    codes = list(dict.fromkeys(c for werte in je.values() for c in werte))
    aus += tabelle(["Dialekt", *roh],
                   [[f"{NAMEN.get(c, c)} (`{c}`)",
                     *("–" if je[t].get(c) is None else f"{je[t][c]:.2f}" for t in roh)] for c in codes])
    for etikett, e in roh.items():
        aus += [f"### {etikett} (`{e['commit']}`)", "",
                f"Gemessen am {e['datum']} mit `core` aus Commit `{e['commit']}`, Modell `{e.get('modell')}`.", ""]
        aus += _teil1(e) + _teil2(e) + _teil3(e) + _gegenlesen(e)
    return "\n".join(aus)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--etikett", default="main", help="Name des Messlaufs im Bericht (Standard: main)")
    parser.add_argument("--src", type=Path, default=ROOT / "src", help="src, aus dem core geladen wird")
    parser.add_argument("--nur-bericht", action="store_true", help="kein Netz, nur aus den Rohdaten auswerten")
    args = parser.parse_args()

    roh = json.loads(ROHDATEN.read_text(encoding="utf-8")) if ROHDATEN.exists() else {}
    if not args.nur_bericht:
        roh[args.etikett] = miss(args.src.resolve())
        ROHDATEN.parent.mkdir(exist_ok=True)
        ROHDATEN.write_text(json.dumps(roh, ensure_ascii=False, indent=2), encoding="utf-8")
    if not roh:
        parser.error("Keine Messwerte vorhanden, zuerst ohne --nur-bericht laufen lassen.")

    alt = BERICHT.read_text(encoding="utf-8") if BERICHT.exists() else "# Dialektfassung: Messung\n\n"
    BERICHT.write_text(alt.split(MARKE)[0] + MARKE + "\n\n" + bericht(roh) + "\n", encoding="utf-8")
    print(f"Bericht: {BERICHT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
