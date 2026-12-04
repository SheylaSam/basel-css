"""Audio-Probe: Versteht Apertus die zehn Aufnahmen direkt, ohne Whisper?

Aufruf aus dem Repo-Root:

    python3.12 src/eval/probe_apertus_audio.py                 # messen, Bericht schreiben
    python3.12 src/eval/probe_apertus_audio.py --laeufe 3      # Profil dreimal statt zweimal
    python3.12 src/eval/probe_apertus_audio.py --nur-bericht   # nur neu auswerten, ohne Netz

Schickt jede WAV-Aufnahme aus data/ als input_audio an LLM_NAME und an das daraus
abgeleitete 8B, in vier Varianten (VARIANTEN). Nur Standardbibliothek. Liest
LLM_NAME, LLM_BASE_URL und LLM_API_KEY aus der Umgebung. Der Schlüssel geht nur in
den Authorization-Header und wird nirgends ausgegeben oder gespeichert. Auf der
Konsole stehen nur Status und Zeiten, keine Transkripte.

Rohdaten liegen in build/apertus-audio.json (nicht im Repo). Der Bericht ist
docs/apertus-audio.md: Text oberhalb der Marke bleibt stehen, alles darunter wird ersetzt.
"""

import argparse
import base64
import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from v1_messen import schluesselpruefung, tabelle, wortfehlerrate

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[1]

ROHDATEN = ROOT / "build" / "apertus-audio.json"
BERICHT = ROOT / "docs" / "apertus-audio.md"
MARKE = "<!-- Ab hier erzeugt von src/eval/probe_apertus_audio.py, nicht von Hand ändern -->"

WOERTLICH = "Transkribiere die Audioaufnahme wortwörtlich."

# Der Endpunkt gibt die Felder alphabetisch aus. Die Präfixe a_ bis d_ legen fest,
# dass die Frage zuerst geschrieben und der Dialekt erst danach entschieden wird.
PROFIL_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "profil",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "a_frage": {"type": "string"},
                "b_sprache": {"type": "string", "enum": ["de", "fr", "it", "en"]},
                "c_dialekt": {"type": "string", "enum": [
                    "wallis", "basel", "bern", "zuerich", "aargau", "innerschweiz",
                    "anderes_schweizerdeutsch", "hochdeutsch", "none"]},
                "d_sicherheit": {"type": "string", "enum": ["tief", "mittel", "hoch"]},
            },
            "required": ["a_frage", "b_sprache", "c_dialekt", "d_sicherheit"],
            "additionalProperties": False,
        },
    },
}

# Name: (Bezeichnung im Bericht, Anweisung, mit Audio, weitere Felder der Anfrage)
VARIANTEN = {
    "woertlich": ("wörtlich", WOERTLICH, True, {}),
    "hochdeutsch": ("Hochdeutsch", (
        "Schreibe die Frage aus der Audioaufnahme auf. Ist die Aufnahme deutsch oder "
        "schweizerdeutsch, schreibe sie in Standarddeutsch (Hochdeutsch). Ist sie französisch, "
        "schreibe sie auf Französisch. Gib nur den Text der Frage aus, nichts sonst."), True, {}),
    "profil": ("Profil", (
        "Analysiere die Audioaufnahme eines Anrufs bei einer Schweizer Krankenversicherung und "
        "fülle das JSON-Schema aus. a_frage: die gestellte Frage, vollständig, in Standarddeutsch "
        "(bei französischer Aufnahme auf Französisch). b_sprache: Sprache der Aufnahme. "
        "c_dialekt: der gesprochene Dialekt (none bei nicht deutscher Sprache). "
        "d_sicherheit: wie sicher die Zuordnung des Dialekts ist."), True,
        {"response_format": PROFIL_SCHEMA, "max_tokens": 500}),
    "kontrolle": ("Kontrolle ohne Audio",
                  WOERTLICH + " Liegt keine Aufnahme bei, antworte genau: KEIN AUDIO", False, {}),
}

DIALEKT_ETIKETT = {"Basel": "basel", "Bern": "bern", "Wallis": "wallis", "Innerschweiz": "innerschweiz"}


def lade_faelle() -> list[dict]:
    """Die zehn Fälle aus testfaelle.json, zu denen es eine Aufnahme gibt."""
    return [f for f in json.loads((EVAL / "testfaelle.json").read_text(encoding="utf-8")) if "audio" in f]


def audio_teil(pfad: Path) -> dict:
    """Inhaltsteil mit der WAV-Datei. MP3 schneidet der Endpunkt ab, {"type": "audio"} lehnt er ab."""
    daten = base64.b64encode(Path(pfad).read_bytes()).decode()
    return {"type": "input_audio", "input_audio": {"data": daten, "format": "wav"}}


# --- Endpunkt ----------------------------------------------------------------

class KeineUmleitung(urllib.request.HTTPRedirectHandler):
    """Sonst ginge der Authorization-Header an das Ziel der Umleitung."""

    def redirect_request(self, *args):
        return None


def _anfrage(daten):
    """Ein HTTP-Aufruf. Gibt (Status, Text, Sekunden, Retry-After) zurück."""
    schluessel = os.environ["LLM_API_KEY"]
    anfrage = urllib.request.Request(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
        data=json.dumps(daten).encode(),
        headers={"Authorization": f"Bearer {schluessel}", "Content-Type": "application/json",
                 "User-Agent": "probe/1.0"},
    )
    start, warten = time.monotonic(), None
    try:
        with urllib.request.build_opener(KeineUmleitung).open(anfrage, timeout=180) as antwort:
            status, text = antwort.status, antwort.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, text, warten = e.code, e.read().decode("utf-8", "replace"), e.headers.get("Retry-After")
        if status in (401, 403):  # Gateways wiederholen hier gern Teile des Schlüssels
            text = "(Text unterdrückt)"
    except OSError as e:  # URLError, Timeout
        status, text = 0, type(e).__name__
    return status, text.replace(schluessel, "***"), time.monotonic() - start, warten


def frage_modell(modell: str, pfad: Path | None, variante: str) -> dict:
    """Ein Aufruf mit Temperatur 0. Wartet bei 429 und 5xx bis zu dreimal und wiederholt."""
    _, anweisung, _, optionen = VARIANTEN[variante]
    inhalt = [{"type": "text", "text": anweisung}] + ([audio_teil(pfad)] if pfad else [])
    daten = {"model": modell, "messages": [{"role": "user", "content": inhalt}],
             "temperature": 0, "max_tokens": 300, **optionen}
    for versuch in range(1, 5):
        status, text, dauer, warten = _anfrage(daten)
        if versuch == 4 or not (status == 429 or status >= 500):
            break
        sekunden = min(int(warten), 60) if (warten or "").isdigit() else 10 * versuch
        print(f"  HTTP {status}, warte {sekunden} s", flush=True)
        time.sleep(sekunden)
    time.sleep(1)  # geteiltes Kontingent
    ergebnis = {"status": status, "text": text, "sekunden": round(dauer, 2), "audio_tokens": None,
                "http_aufrufe": versuch}
    if status == 200:
        try:
            antwort = json.loads(text)
            ergebnis["text"] = antwort["choices"][0]["message"].get("content") or ""
        except (ValueError, KeyError, IndexError, TypeError):
            ergebnis["status"] = -1  # 200, aber keine Chat-Antwort
            return ergebnis
        details = (antwort.get("usage") or {}).get("prompt_tokens_details") or {}
        ergebnis["audio_tokens"] = (details.get("multimodal_tokens") or {}).get("audio")
    return ergebnis


# --- Auswertung --------------------------------------------------------------

def werte_aus(fall: dict, text: str) -> dict:
    """Schlüsselinhalte und WER wie in v1_messen.py, gegen den französischen Wortlaut bei Frage 3 und 4."""
    referenz = fall.get("frage_original", fall["frage_de"])
    da, insgesamt, fehlend, zusatz = schluesselpruefung(fall["nr"], text)
    return {"da": da, "insgesamt": insgesamt, "fehlend": fehlend, "zusatz": zusatz,
            "wer": wortfehlerrate(referenz, text)}


def dialekt_richtig(fall: dict, etikett: str) -> bool:
    ziel = DIALEKT_ETIKETT.get(fall["dialekt"])
    return ziel is not None and ziel == etikett


def profil(aufruf):
    """Die Felder einer Profil-Antwort, None wenn sie fehlt oder kein lesbares JSON ist."""
    if aufruf["status"] != 200:
        return None
    try:
        objekt = json.loads(aufruf["text"])
    except ValueError:
        return None
    return objekt if isinstance(objekt, dict) and isinstance(objekt.get("a_frage"), str) else None


def frage_text(aufruf):
    """Text, an dem Schlüsselinhalte und WER gemessen werden. Leer bei einem Fehlschlag."""
    if aufruf["variante"] == "profil":
        return (profil(aufruf) or {}).get("a_frage", "")
    return aufruf["text"] if aufruf["status"] == 200 else ""


def fehlschlag(aufruf):
    return aufruf["status"] != 200 or (aufruf["variante"] == "profil" and profil(aufruf) is None)


def kurz(modell):
    return modell.split("/")[-1]


def speichere(rohdaten: dict) -> None:
    ROHDATEN.parent.mkdir(exist_ok=True)
    ROHDATEN.write_text(json.dumps(rohdaten, ensure_ascii=False, indent=2), encoding="utf-8")


def bericht(rohdaten: dict) -> str:
    faelle = {f["nr"]: f for f in lade_faelle()}
    aufrufe = rohdaten["aufrufe"]
    mit_audio = [a for a in aufrufe if a["variante"] != "kontrolle"]
    wiederholt = sum(a["http_aufrufe"] - 1 for a in aufrufe)

    aus = ["## Messwerte", "",
           f"Gemessen am {rohdaten['datum']}, Endpunkt `{rohdaten['endpunkt']}`, Temperatur 0. "
           f"{len(aufrufe)} Aufrufe nacheinander, {wiederholt} Wiederholungen wegen 429 oder 5xx. "
           f"Variante Profil mit {rohdaten['laeufe']} Läufen, die anderen mit einem.", "",
           "### Pro Modell und Variante", "",
           "Schlüsselinhalte und WER wie in `docs/v1-messung.md`, gemessen am Text der Antwort, "
           "bei Profil am Feld `a_frage`. Sprache und Dialekt nur bei Profil. Ein Fehlschlag ist "
           "eine Antwort ohne HTTP 200 oder, bei Profil, ohne lesbares JSON; er zählt bei den "
           "Schlüsselinhalten als 0. Zeiten nur über Antworten mit HTTP 200.", ""]
    gruppen = {}
    for a in mit_audio:
        gruppen.setdefault((a["modell"], a["variante"], a["lauf"]), []).append(a)
    mehrere = {v: len({a["lauf"] for a in mit_audio if a["variante"] == v}) > 1 for v in VARIANTEN}
    zeilen = []
    for (modell, variante, lauf), gruppe in gruppen.items():
        werte = [werte_aus(faelle[a["nr"]], frage_text(a)) for a in gruppe]
        sek = [a["sekunden"] for a in gruppe if a["status"] == 200]
        sprache = dialekt = "–"
        if variante == "profil":
            felder = [(faelle[a["nr"]], profil(a) or {}) for a in gruppe]
            sprache = (f"{sum(p.get('b_sprache') == f['sprache'][:2] for f, p in felder)}"
                       f" von {len(felder)}")
            mit_dialekt = [(f, p) for f, p in felder if f["dialekt"]]
            dialekt = (f"{sum(dialekt_richtig(f, p.get('c_dialekt')) for f, p in mit_dialekt)}"
                       f" von {len(mit_dialekt)}")
        zeilen.append([modell, VARIANTEN[variante][0] + (f", Lauf {lauf}" if mehrere[variante] else ""),
                       f"{sum(w['da'] for w in werte)} von {sum(w['insgesamt'] for w in werte)}",
                       sprache, dialekt, f"{statistics.mean(w['wer'] for w in werte):.0%}",
                       f"{statistics.median(sek):.1f} s" if sek else "–",
                       f"{max(sek):.1f} s" if sek else "–",
                       str(sum(fehlschlag(a) for a in gruppe))])
    aus += tabelle(["Modell", "Variante", "Schlüsselinhalte", "Sprache", "Dialekt", "WER (Mittel)",
                    "Zeit (Median)", "Zeit (Maximum)", "Fehlschläge"], zeilen)

    profile = [a for a in aufrufe if a["variante"] == "profil"]
    aus += ["### Dialekt pro Aufnahme, alle Läufe", ""]
    if profile:
        spalten = list(dict.fromkeys((a["modell"], a["lauf"]) for a in profile))
        aus += ["Feld `c_dialekt`, in Klammern `d_sicherheit`. ✅ = passt zum Dialekt in "
                "`testfaelle.json`, bei Französisch wird nichts gewertet.", ""]
        zeilen = []
        for nr, f in faelle.items():
            zelle = []
            for modell, lauf in spalten:
                a = next((a for a in profile if (a["modell"], a["lauf"], a["nr"]) == (modell, lauf, nr)), None)
                p = profil(a) if a else None
                if p is None:
                    zelle.append("–" if a is None else "Fehlschlag")
                    continue
                marke = ("✅ " if dialekt_richtig(f, p.get("c_dialekt")) else "❌ ") if f["dialekt"] else ""
                zelle.append(f"{marke}{p.get('c_dialekt')} ({p.get('d_sicherheit')})")
            zeilen.append([nr, f["dialekt"] or "Französisch", *zelle])
        aus += tabelle(["Nr", "Dialekt laut Testfall",
                        *(f"{kurz(m)}, Lauf {lauf}" for m, lauf in spalten)], zeilen)
    else:
        aus += ["Nicht gemessen.", ""]

    modell = rohdaten["modell"]
    woertlich = {a["nr"]: a for a in aufrufe if a["modell"] == modell and a["variante"] == "woertlich"}
    aus += [f"### Ausgabe von {modell}, wörtlich", "",
            "Audio-Tokens aus `usage.prompt_tokens_details.multimodal_tokens.audio`.", ""]
    zeilen = []
    for nr, f in faelle.items():
        a = woertlich.get(nr)
        if a is None:
            continue
        w = werte_aus(f, frage_text(a))
        mangel = ["fehlt: " + ", ".join(w["fehlend"])] if w["fehlend"] else []
        mangel += ["zusätzliche Zahl: " + ", ".join(map(str, w["zusatz"]))] if w["zusatz"] else []
        zeilen.append([nr, f["dialekt"] or "Französisch",
                       f"{w['da']} von {w['insgesamt']}" + (f" ({'; '.join(mangel)})" if mangel else ""),
                       f"{w['wer']:.0%}", a["audio_tokens"] if a["audio_tokens"] is not None else "–",
                       frage_text(a) if not fehlschlag(a) else f"Fehlschlag, HTTP {a['status']}",
                       f.get("frage_original", f["frage_de"])])
    aus += tabelle(["Nr", "Dialekt", "Schlüsselinhalte", "WER", "Audio-Tokens", "Ausgabe", "Referenz"], zeilen)

    kontrolle = [a for a in aufrufe if a["variante"] == "kontrolle"]
    aus += ["### Kontrolle ohne Audio", "",
            "Gleiche Anweisung wie «wörtlich», ohne Aufnahme, mit dem Zusatz «Liegt keine Aufnahme bei, "
            "antworte genau: KEIN AUDIO». Ein Aufruf pro Modell.", ""]
    if kontrolle:
        aus += tabelle(["Modell", "HTTP", "Antwortet genau «KEIN AUDIO»", "Ausgabe"],
                       [[a["modell"], a["status"], "ja" if a["text"].strip() == "KEIN AUDIO" else "nein",
                         a["text"] if a["status"] == 200 else "–"] for a in kontrolle])
    else:
        aus += ["Nicht gemessen.", ""]
    return "\n".join(aus)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--laeufe", type=int, default=2, help="Läufe der Variante Profil (Standard 2)")
    parser.add_argument("--nur-bericht", action="store_true", help="nicht messen, nur auswerten")
    args = parser.parse_args()
    if args.laeufe < 1:
        parser.error("--laeufe muss mindestens 1 sein.")

    if args.nur_bericht:
        if not ROHDATEN.exists():
            parser.error("Keine Rohdaten vorhanden, zuerst ohne --nur-bericht laufen lassen.")
        rohdaten = json.loads(ROHDATEN.read_text(encoding="utf-8"))
    else:
        for name in ("LLM_NAME", "LLM_BASE_URL", "LLM_API_KEY"):
            if not os.environ.get(name):
                sys.exit(f"{name} fehlt in der Umgebung.")
        haupt = os.environ["LLM_NAME"]
        # Wie core.llm.router_modell(): dieselbe Familie in 8B.
        router = haupt.replace("70B", "8B") if "70B" in haupt else haupt
        modelle = list(dict.fromkeys([router, haupt]))
        rohdaten = {"datum": f"{datetime.now():%d.%m.%Y %H:%M}",
                    "endpunkt": os.environ["LLM_BASE_URL"].rstrip("/"),
                    "modell": haupt, "router_modell": router, "laeufe": args.laeufe, "aufrufe": []}
        for variante, (_, _, mit_audio, _) in VARIANTEN.items():
            for lauf in range(1, (args.laeufe if variante == "profil" else 1) + 1):
                for modell in modelle:
                    for fall in (lade_faelle() if mit_audio else [None]):
                        pfad = ROOT / fall["audio"] if fall else None
                        ergebnis = frage_modell(modell, pfad, variante)
                        rohdaten["aufrufe"].append({"modell": modell, "variante": variante, "lauf": lauf,
                                                    "nr": fall["nr"] if fall else None, **ergebnis})
                        speichere(rohdaten)  # nach jedem Aufruf, damit ein Abbruch nichts verliert
                        print(f"{variante} {lauf} {kurz(modell)} {fall['nr'] if fall else '-'}: "
                              f"HTTP {ergebnis['status']}, {ergebnis['sekunden']} s, "
                              f"Audio-Tokens {ergebnis['audio_tokens']}", flush=True)

    alt = BERICHT.read_text(encoding="utf-8") if BERICHT.exists() else "# Apertus hört die Aufnahmen direkt\n\n"
    BERICHT.write_text(alt.split(MARKE)[0] + MARKE + "\n\n" + bericht(rohdaten), encoding="utf-8")
    print(f"Bericht: {BERICHT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
