"""Baut css_training_dataset_v1 (Weg A, LoRA-Feintuning Apertus) nach Josips Datensatz-Prompt.

Variante 3 (Entscheid Andrea, Sa 5.12.2026): Hochdeutsch (de), Baseldeutsch (basel), Aargauerdeutsch (aargau),
ergänzt um Berndeutsch (bern) und Zürichdeutsch (zuerich), die Josip und Sheyla prüfen können.
Inhalt: src/training/familien_*.py (100 Fragenfamilien, 5 Varianten). Wissensbasis: src/knowledge/quellen.de.json.

    python3 src/training/css_dataset.py          # schreibt data/css_training_dataset_v1/

Ohne Modellaufruf, ohne Netz, deterministisch (Seed 42). Die 81 Evaluationsfragen (src/eval) dienen
nur der Überschneidungsprüfung, nie als Vorlage oder Trainingsmaterial.
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(Path(__file__).resolve().parent)]

from core import berechne  # noqa: E402
from familien_pilot import FAMILIEN as _PILOT  # noqa: E402
from familien_pilot_be_zh import ERGAENZUNG  # noqa: E402


def _alle_familien() -> list[dict]:
    """Pilot (mit Bern/Zürich ergänzt) plus alle Dateien familien_NN.py im selben Ordner."""
    import importlib
    aus = []
    for f in _PILOT:
        e = ERGAENZUNG.get(f["id"], {})
        aus.append({**f, "frage": {**f["frage"], **e.get("frage", {})}, "antwort": {**f["antwort"], **e.get("antwort", {})}})
    for p in sorted(Path(__file__).resolve().parent.glob("familien_[0-9]*.py")):
        aus += importlib.import_module(p.stem).FAMILIEN
    return aus


FAMILIEN = _alle_familien()

AUS = ROOT / "data" / "css_training_dataset_v1"
VERSION = "1.0"
SEED = 42
VARIANTEN = {
    "de": {"language": "de", "name": "Schweizer Hochdeutsch", "anrede": "Sie"},
    "basel": {"language": "gsw", "name": "Baseldeutsch", "anrede": "Si"},
    "aargau": {"language": "gsw", "name": "Aargauerdeutsch", "anrede": "Si"},
    "bern": {"language": "gsw", "name": "Berndeutsch", "anrede": "Dir"},
    "zuerich": {"language": "gsw", "name": "Zürichdeutsch", "anrede": "Si"},
}
DIALEKTE = [v for v in VARIANTEN if v != "de"]
# Formen, die nur in einem der Dialekte vorkommen (für Task C und die Prüfung «fremde Merkmale»).
MERKMALE = {
    "basel": re.compile(r"\b(Frangge|Joor|nit|kai|kaini|ibernimmt|kaa|hän|vyyl|iber|numme|kunnt|nimm|Kinder)\b"),
    "aargau": re.compile(r"\b(Johr|ned|Kaländerjohr|Johreswächsel)\b"),
    "bern": re.compile(r"\b(Dir|Öich|Öie|Öiere|nid|auso|viu|säuber|Ching|chöit|heit|sy|geit|jitz|Selbstbehaut|Spitau|zahlet)\b"),
    "zuerich": re.compile(r"\b(nöd|dänn|wänn|gaht|staht|nüüt|Choste|Chöste|Chostebeteiligung)\b"),
}
# Hochdeutsche Formen, die in einer Mundart-Antwort nicht vorkommen sollten («Jahr» ist in Bern und Zürich Mundart).
_HD = r"nicht|einer|einen|keine|keinen|haben|zahlen Sie|Rechnung|Franken|ich bin|Ihnen"
HOCHDEUTSCH = {d: re.compile(rf"\b({_HD}{'' if d in ('bern', 'zuerich') else '|Jahr'})\b") for d in ("basel", "aargau", "bern", "zuerich")}
HOCHDEUTSCH["zuerich"] = re.compile(r"\b(nicht|einer|einen|keine|keinen|haben|zahlen Sie|Rechnung|Franken)\b")  # «ich bin» ist Zürichdeutsch
# Dokumentierte muttersprachliche Freigaben (nur Sprache, nicht Fachinhalt).
DIALEKT_FREIGABE = {
    "basel": {"von": "Andrea (spricht Baseldeutsch)", "am": "2026-12-05", "umfang": "Pilot, 20 Fragen und Antworten",
              "familien": [f"css_{i:04d}" for i in range(1, 21)],
              "korrekturen": ["css_0001 Frage: «wider» → «widr»"]},
}
SPLIT_ANTEILE = (("train", 0.8), ("validation", 0.1), ("test", 0.1))


# --- Quellen ---------------------------------------------------------------

def quellen() -> tuple[dict, dict]:
    d = json.loads((ROOT / "src/knowledge/quellen.de.json").read_text(encoding="utf-8"))
    return {q["id"]: q for q in d["quellen"]}, d["meta"]


def kontext(ids: list[str], q: dict) -> str:
    return "\n".join(f"[{i}] {q[i]['titel']}: {q[i]['text']}" for i in ids)


# --- TTS-Text ----------------------------------------------------------------

_EINER = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf",
          "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"]
_ZEHNER = ["", "", "zwanzig", "dreissig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"]


def zahlwort(n: int) -> str:
    if n < 20:
        return _EINER[n]
    if n < 100:
        e, z = n % 10, n // 10
        return (("ein" if e == 1 else _EINER[e]) + "und" if e else "") + _ZEHNER[z]
    if n < 1000:
        h, r = divmod(n, 100)
        return ("ein" if h == 1 else _EINER[h]) + "hundert" + (zahlwort(r) if r else "")
    if n < 1_000_000:
        t, r = divmod(n, 1000)
        return ("ein" if t == 1 else zahlwort(t)) + "tausend" + (zahlwort(r) if r else "")
    return str(n)


def tts_text(text: str) -> str:
    """Zahlen, Nummern und Abkürzungen ausgeschrieben, so wie sie gesprochen werden (Hochdeutsche Zahlwörter)."""
    t = text
    # Telefonnummern und Notruf Ziffer für Ziffer
    t = re.sub(r"\b0\d{2,3}(?: \d{2,3}){2,3}\b", lambda m: ", ".join(" ".join(_EINER[int(c)] for c in g) for g in m.group(0).split()), t)
    t = re.sub(r"\b144\b", "eins vier vier", t)
    t = re.sub(r"\b1\. Januar\b", "ersten Januar", t)
    t = re.sub(r"\bmyCSS\b", "my C S S", t)
    t = re.sub(r"\bCSS\b", "C S S", t)
    t = re.sub(r"\bKI\b", "K I", t)
    t = re.sub(r"\d[\d']*", lambda m: zahlwort(int(m.group(0).replace("'", ""))), t)
    return t.replace("«", "").replace("»", "")


# --- Prüfungen -----------------------------------------------------------------

def _zahlen(text: str) -> set[str]:
    """Zahlen ohne Tausendertrenner («1 000», «1'000» → 1000); «1.» in «1. Januar» zählt nicht (Dialekt: «erschte»)."""
    text = re.sub(r"(?<=\d)[ \u202f\u00a0'’](?=\d{3}\b)", "", text)
    text = re.sub(r"\b1\. Januar", "Januar", text)
    return set(re.findall(r"\d+", text))


def pruefe_familie(f: dict, q: dict) -> list[str]:
    fehler = [f"Quelle {i} fehlt im Korpus" for i in f["quellen"] if i not in q]
    erlaubt = set().union(*(_zahlen(q[i]["text"]) for i in f["quellen"] if i in q))
    erlaubt |= {str(x) for x in f.get("abgeleitet", [])}  # aus Quellen gerechnet, z.B. 4 Tage × 15 Franken
    if r := f.get("rechnung"):
        e = berechne(r["rechnung"], r["franchise"], r["bereits"], r["selbstbehalt_bereits"], kind=r.get("kind", False))
        for k, soll in r["erwartet"].items():
            if round(getattr(e, k)) != soll:
                fehler.append(f"Rechnung: {k} ist {getattr(e, k)}, nicht {soll}")
        erlaubt |= {str(round(x)) for x in (e.rechnung, e.anteil_franchise, e.rest_nach_franchise, e.anteil_selbstbehalt,
                                              e.anteil_person, e.anteil_versicherung, e.rechnung * 0.1)}
    for v in VARIANTEN:
        if not f["frage"].get(v) or not f["antwort"].get(v):
            fehler.append(f"{v}: Frage oder Antwort fehlt")
            continue
        fremd = _zahlen(f["antwort"][v]) - erlaubt - _zahlen(f["frage"][v])
        if fremd:
            fehler.append(f"{v}: Zahl ohne Beleg {sorted(fremd)}")
        if _zahlen(f["antwort"][v]) != _zahlen(f["antwort"]["de"]) and v != "de":
            fehler.append(f"{v}: andere Zahlen als Hochdeutsch")
    for v in DIALEKTE:
        text = f["antwort"].get(v, "")
        hd = HOCHDEUTSCH[v].findall(text)
        if hd:
            fehler.append(f"{v}: hochdeutsche Formen {sorted(set(hd))}")
        eigen = len(MERKMALE[v].findall(text))
        for andere in DIALEKTE:
            if andere != v and len(MERKMALE[andere].findall(text)) > eigen:
                fehler.append(f"{v}: mehr Merkmale von {andere} als vom eigenen Dialekt")
    return fehler


def _woerter(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", text)}


def leakage(familien: list[dict]) -> dict:
    evals = []
    for name in ("testfaelle.json", "eigene_fragen.json"):
        p = ROOT / "src/eval" / name
        if p.exists():
            evals += [(str(e["nr"]), e["frage_de"]) for e in json.loads(p.read_text(encoding="utf-8"))]
    if not evals:
        return {"status": "ausstehend", "grund": "Evaluationsdaten nicht gefunden"}
    zeilen, schwelle = [], 0.35
    for f in familien:
        a = _woerter(f["frage"]["de"])
        best = max(((len(a & _woerter(t)) / len(a | _woerter(t)) if a | _woerter(t) else 0, nr) for nr, t in evals))
        zeilen.append({"semantic_group_id": f["id"], "naechste_eval_frage": best[1], "jaccard": round(best[0], 3),
                       "markiert": best[0] >= schwelle})
    return {"status": "geprüft", "methode": f"Wort-Jaccard (Wörter ab 4 Buchstaben), Schwelle {schwelle}",
            "eval_fragen": len(evals), "familien": zeilen,
            "markiert": [z["semantic_group_id"] for z in zeilen if z["markiert"]],
            "hinweis": "Grobe automatische Prüfung. Thematische Nähe ist bei 21 Korpusabschnitten unvermeidbar; "
                       "geprüft wird, dass keine Evaluationsfrage als Vorlage diente."}


# --- Splits --------------------------------------------------------------------

def splits(ids: list[str]) -> dict[str, str]:
    ids = sorted(ids)
    random.Random(SEED).shuffle(ids)
    n, aus, start = len(ids), {}, 0
    for i, (name, anteil) in enumerate(SPLIT_ANTEILE):
        ende = n if i == len(SPLIT_ANTEILE) - 1 else start + max(1, round(n * anteil))
        for x in ids[start:ende]:
            aus[x] = name
        start = ende
    return aus


# --- Bauen ---------------------------------------------------------------------

def dialoge(familien, q, split) -> list[dict]:
    zeilen = []
    for f in familien:
        for v, info in VARIANTEN.items():
            zeilen.append({
                "id": f"{f['id']}_{v}", "semantic_group_id": f["id"], "dataset_version": VERSION,
                "language": info["language"], "dialect": v, "topic": f["topic"], "difficulty": f["difficulty"],
                "customer_style": f["style"], "safety_case": f.get("sicherheit"), "synthetic": True,
                "question_text": f["frage"][v], "answer_text": f["antwort"][v],
                "transcript": f["frage"][v], "normalized_text_de": f["frage"]["de"],
                "normalized_answer_de": f["antwort"]["de"], "tts_text": tts_text(f["frage"][v]),
                "tts_answer_text": tts_text(f["antwort"][v]),
                "source_ids": f["quellen"], "source_context": kontext(f["quellen"], q),
                "source_urls": [q[i].get("url") for i in f["quellen"] if q[i].get("url")],
                "source_licenses": sorted({q[i].get("lizenz") for i in f["quellen"] if q[i].get("lizenz")}),
                "voice_id": None, "audio_path": None, "speaking_style": "natural",
                "dialect_verified": f["id"] in DIALEKT_FREIGABE.get(v, {}).get("familien", []), "facts_verified": False, "audio_verified": False, "quality_verified": False,
                "split": split[f["id"]],
            })
    return zeilen


def _user_qa(d: dict, frage: str) -> str:
    name = VARIANTEN[d["dialect"]]["name"]
    return (f"Antworte auf {name}, kurz und freundlich, mit «{VARIANTEN[d['dialect']]['anrede']}». "
            f"Verwende ausschliesslich den Kontext.\n\nKontext:\n{d['source_context']}\n\nFrage: {frage}")


def sft_text(dlg: list[dict]) -> list[dict]:
    aus = []
    hd = {d["semantic_group_id"]: d for d in dlg if d["dialect"] == "de"}

    def zeile(d, task, suffix, user, assistant, **extra):
        aus.append({"id": f"{d['id']}_{suffix}", "task": task, "modality": "text", "language": d["language"],
                    "dialect": d["dialect"], "semantic_group_id": d["semantic_group_id"], "source_ids": d["source_ids"],
                    "split": d["split"], "dialect_verified": d["dialect_verified"], **extra,
                    "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]})

    for d in dlg:
        # Task D: quellengebundene Antwort, Frage in der Variante
        zeile(d, "grounded_qa", "qa", _user_qa(d, d["question_text"]), d["answer_text"])
        if d["dialect"] == "de":
            continue
        name = VARIANTEN[d["dialect"]]["name"]
        # Task D', wie in der Demo: Whisper liefert die Frage hochdeutsch, die Antwort kommt im Dialekt
        zeile(d, "grounded_qa", "qa_hdfrage", _user_qa(d, d["normalized_text_de"]), d["answer_text"], input_language="de")
        # Task A: Dialektübersetzung der Kundenfrage
        zeile(d, "dialect_translation", "translate", f"Übersetze diese Kundenfrage auf {name}:\n{d['normalized_text_de']}",
              d["question_text"])
        # Task B: Normalisierung (Frage und Antwort)
        zeile(d, "text_normalization", "norm_q", f"Schreibe diesen schweizerdeutschen Text auf Hochdeutsch:\n{d['question_text']}",
              d["normalized_text_de"])
        zeile(d, "text_normalization", "norm_a", f"Schreibe diesen schweizerdeutschen Text auf Hochdeutsch:\n{d['answer_text']}",
              hd[d["semantic_group_id"]]["answer_text"])
        # Task C: Dialektklassifikation, nur bei eindeutigen Merkmalen
        for teil, text in (("q", d["question_text"]), ("a", d["answer_text"])):
            eigen = len(MERKMALE[d["dialect"]].findall(text))
            fremd = sum(len(MERKMALE[a].findall(text)) for a in DIALEKTE if a != d["dialect"])
            if eigen >= 2 and fremd == 0:
                zeile(d, "text_dialect_classification", f"classify_{teil}",
                      f"Aus welcher Region stammt dieser schweizerdeutsche Text? Antworte nur mit dem Label ({', '.join(DIALEKTE)}).\n{text}",
                      d["dialect"])
    return aus


def audio_pending(dlg: list[dict]) -> list[dict]:
    aus = []
    for d in dlg:
        pfad = f"datasets/audio/synthetic/{d['dialect']}/{d['id']}_v01.wav"
        for task, text, ziel in (
            ("audio_transcription", "Transkribiere die Aufnahme wörtlich.", d["transcript"]),
            ("audio_dialect_classification", f"Aus welcher Region stammt die Sprecherin oder der Sprecher? Antworte nur mit dem Label ({', '.join(VARIANTEN)}).", d["dialect"]),
            ("audio_normalization", "Schreibe die gesprochene Frage auf Hochdeutsch auf.", d["normalized_text_de"]),
            ("audio_grounded_qa", f"Beantworte die gesprochene Kundenfrage in derselben Sprache bzw. demselben Dialekt. Verwende ausschliesslich den folgenden Quellenkontext:\n{d['source_context']}", d["answer_text"]),
        ):
            aus.append({"id": f"{d['id']}_{task}_v01", "task": task, "modality": "audio", "language": d["language"],
                        "dialect": d["dialect"], "semantic_group_id": d["semantic_group_id"], "source_ids": d["source_ids"],
                        "split": d["split"], "audio_verified": False, "status": "pending_audio",
                        "messages": [{"role": "user", "content": [{"type": "text", "text": text}, {"type": "audio", "path": pfad}]},
                                     {"role": "assistant", "content": ziel}]})
    return aus


def _jsonl(pfad: Path, zeilen: list[dict]) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with pfad.open("w", encoding="utf-8") as f:
        for z in zeilen:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")


def _csv(pfad: Path, zeilen: list[dict], felder: list[str]) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with pfad.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder)
        w.writeheader()
        for z in zeilen:
            w.writerow({k: z.get(k) if z.get(k) is not None else "" for k in felder})


def main() -> None:
    q, meta = quellen()
    familien = FAMILIEN
    befunde = {f["id"]: pruefe_familie(f, q) for f in familien}
    ok = [f for f in familien if not befunde[f["id"]]]
    abgelehnt = [f for f in familien if befunde[f["id"]]]
    split = splits([f["id"] for f in ok])
    dlg = dialoge(ok, q, split)
    sft = sft_text(dlg)
    audio = audio_pending(dlg)
    leak = leakage(familien)

    # Verzeichnis
    _jsonl(AUS / "dialogues/all_dialogues.jsonl", dlg)
    for v in VARIANTEN:
        _jsonl(AUS / f"dialogues/{v}.jsonl", [d for d in dlg if d["dialect"] == v])
    for s, _ in SPLIT_ANTEILE:
        _jsonl(AUS / f"sft/text/{s}.jsonl", [z for z in sft if z["split"] == s])
        _jsonl(AUS / f"sft/audio_pending/{s}.jsonl",
               [z for z in audio if z["split"] == s and z["task"] != "audio_dialect_classification"])
    # Nur geprüfte Dialekte (und Hochdeutsch) zum Trainieren; train.jsonl enthält auch ungeprüfte Mundart.
    _jsonl(AUS / "sft/text/train_verified.jsonl",
           [z for z in sft if z["split"] == "train" and (z["dialect"] == "de" or z["dialect_verified"])])
    # Task F: eine Stimme pro Dialekt, das Modell würde die Stimme statt den Dialekt lernen (siehe README).
    _jsonl(AUS / "sft/audio_pending/task_f_nicht_trainieren.jsonl",
           [z for z in audio if z["task"] == "audio_dialect_classification"])

    for d in dlg:
        d["audio_path_question"] = f"datasets/audio/synthetic/{d['dialect']}/{d['id']}_v01.wav"
        d["audio_path_answer"] = f"datasets/audio/synthetic/{d['dialect']}/{d['id']}_answer_v01.wav"
    _csv(AUS / "elevenlabs/questions.csv", [{**d, "text": d["tts_text"], "audio_path": d["audio_path_question"]} for d in dlg],
         ["id", "semantic_group_id", "language", "dialect", "speaking_style", "voice_id", "text", "audio_path", "split"])
    _csv(AUS / "elevenlabs/answers.csv", [{**d, "text": d["tts_answer_text"], "audio_path": d["audio_path_answer"]} for d in dlg],
         ["id", "semantic_group_id", "language", "dialect", "speaking_style", "voice_id", "text", "audio_path", "split"])
    (AUS / "elevenlabs/voice_config.json").write_text(json.dumps({
        "status": "nicht freigegeben",
        "hinweis": "Keine Voice IDs erfunden. Vor jeder Vertonung klären: Nutzungsrechte der ElevenLabs-Ausgabe für "
                   "Modelltraining, Hackathon-Regeln (souverän, nur Apertus zur Laufzeit), ElevenLabs ist kein Schweizer Dienst.",
        "stimmen_pro_dialekt": 3,
        "dialekte": {v: [{"slot": i + 1, "voice_id": None, "geschlecht": None, "alter": None, "tempo": None,
                          "verwendung": "test" if i == 2 else "train"} for i in range(3)] for v in VARIANTEN},
        "regel": "Slot 3 jedes Dialekts nur für Test-Audio, damit keine Stimme in Training und Test vorkommt (Speaker Leakage).",
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    _jsonl(AUS / "elevenlabs/audio_manifest.jsonl",
           [{"id": f"{d['id']}_{k}", "dialogue_id": d["id"], "audio_path": p, "kind": k, "voice_id": None, "audio_verified": False, "split": d["split"]}
            for d in dlg for k, p in (("question", d["audio_path_question"]), ("answer", d["audio_path_answer"]))])

    # Qualität
    _jsonl(AUS / "quality/rejected_examples.jsonl", [{"semantic_group_id": f["id"], "gruende": befunde[f["id"]]} for f in abgelehnt])
    _jsonl(AUS / "quality/pending_review.jsonl",
           [{"id": d["id"], "dialect": d["dialect"],
             "pruefen": ["fachlich"] + (["dialekt"] if d["dialect"] != "de" and not d["dialect_verified"] else []),
             "pruefer": {"de": "Sheyla oder Andrea", "basel": "Andrea", "aargau": "offen, niemand im Team",
                         "bern": "Josip", "zuerich": "Sheyla"}[d["dialect"]],
             "question_text": d["question_text"], "answer_text": d["answer_text"]} for d in dlg])
    (AUS / "quality/leakage_report.json").write_text(json.dumps({
        "eval_ueberschneidung": leak,
        "split_integritaet": {"familien_pro_split": Counter(split.values()),
                              "gruppe_in_mehreren_splits": [g for g in {z["semantic_group_id"] for z in sft + audio}
                                                            if len({z["split"] for z in sft + audio if z["semantic_group_id"] == g}) > 1]},
        "exakte_duplikate": [t for t, n in Counter(d["question_text"] for d in dlg).items() if n > 1],
        "speaker_leakage": "ausstehend: noch keine Audiodateien; Regel in elevenlabs/voice_config.json",
        "audio_leakage": "ausstehend: noch keine Audiodateien",
    }, ensure_ascii=False, indent=1, default=dict), encoding="utf-8")
    (AUS / "quality/review_report.json").write_text(json.dumps({
        "stufen": {
            "automatisch": "durchgeführt: Quellen-IDs, Rechnung nachgerechnet, Zahlen belegt, gleiche Zahlen in allen Varianten, "
                           "hochdeutsche Formen in Mundart, Dialektmerkmale, Duplikate, Split-Integrität, Überschneidung mit Eval",
            "ki_gestuetzt": "Inhalte von Claude geschrieben; keine unabhängige KI-Prüfung durchgeführt",
            "menschlich": "Basel Pilot sprachlich freigegeben (siehe dialekt_freigabe); fachlich ausstehend (Sheyla oder Andrea); Bern (Josip), Zürich (Sheyla) ausstehend; Aargau offen",
        },
        "dialekt_freigabe": DIALEKT_FREIGABE,
        "gewichtung": {"fachliche_korrektheit": 0.30, "dialektauthentizitaet": 0.25, "natuerlichkeit": 0.15,
                       "quellenbindung": 0.15, "instruction_following": 0.10, "kundenfreundlichkeit": 0.05},
        "familien": [{"semantic_group_id": f["id"], "topic": f["topic"], "automatisch_bestanden": not befunde[f["id"]],
                      "befunde": befunde[f["id"]], "bewertung": None, "quality_verified": False} for f in familien],
        "offene_fragen": [
            "Aargauerdeutsch: niemand im Team spricht es; die Texte sind nicht muttersprachlich geprüft.",
            "Lizenzen: CSS- und Bundes-Webinhalte sind im Korpus nur zusammengefasst; Antworten geben diese Zusammenfassungen sinngemäss wieder.",
            "Audio: ElevenLabs nicht verwendet (voice_id leer, Ordner elevenlabs/ nur Vorlage); Vertonung lokal mit Piper (audio_piper.py), Stimmen CC BY-NC 4.0.",
            "Umfang: 100 Familien in 5 Varianten; sprachlich geprüft nur Basel css_0001–0020.",
        ],
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    # Manifeste
    (AUS / "source_manifest.json").write_text(json.dumps({
        "korpus": "src/knowledge/quellen.de.json", "version": meta.get("version"), "abgerufen": meta.get("abgerufen"),
        "lizenzen": meta.get("lizenzen"),
        "verwendet": [{"id": i, "titel": q[i]["titel"], "typ": q[i].get("typ"), "url": q[i].get("url"), "lizenz": q[i].get("lizenz")}
                      for i in sorted({i for f in ok for i in f["quellen"]})],
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    (AUS / "dataset_manifest.json").write_text(json.dumps({
        "name": "css_training_dataset_v1", "version": VERSION, "generator": "src/training/css_dataset.py",
        "inhalt": "src/training/familien_*.py (100 Fragenfamilien, von Claude geschrieben, 5.12.2026)", "seed": SEED,
        "herkunft": "synthetisch, quellengebunden an src/knowledge/quellen.de.json; keine echten Kundendaten; "
                    "Evaluationsfragen nur zur Überschneidungsprüfung",
        "lizenzstatus": "eigene Formulierungen, aber jede SFT-Zeile enthält den Quelltext (source_context) aus dem Korpus: "
                        "Datensatz nicht weitergeben. Quellen siehe source_manifest.json. Audio lokal mit Piper erzeugbar "
                        "(SwissDial-Stimmen CC BY-NC 4.0, nur Hackathon-Training); WAV-Dateien nicht im Repo.",
        "training": "Nur sft/text/train_verified.jsonl verwenden (dialect_verified true oder de). train.jsonl enthält ungeprüfte "
                    "Dialekte. Audio Task F (audio_dialect_classification) nicht trainieren: sft/audio_pending/task_f_nicht_trainieren.jsonl.",
        "qualitaetsstatus": "automatisch geprüft, menschliche Prüfung ausstehend (quality_verified false)",
        "familien": len(familien), "familien_aufgenommen": len(ok), "familien_abgelehnt": len(abgelehnt),
        "dialoge": len(dlg),
        "sprachverteilung": Counter(d["language"] for d in dlg), "dialektverteilung": Counter(d["dialect"] for d in dlg),
        "themenverteilung": Counter(f["topic"] for f in ok),
        "taskverteilung_text": Counter(z["task"] for z in sft), "taskverteilung_audio_pending": Counter(z["task"] for z in audio),
        "splitverteilung_familien": Counter(split.values()),
        "splitverteilung_text": Counter(z["split"] for z in sft),
    }, ensure_ascii=False, indent=1, default=dict), encoding="utf-8")

    print(f"Familien {len(ok)}/{len(familien)} aufgenommen, Dialoge {len(dlg)}, SFT-Text {len(sft)}, Audio-Vorlagen {len(audio)}")
    for f in abgelehnt:
        print("ABGELEHNT", f["id"], befunde[f["id"]])
    print("Eval-Überschneidung markiert:", leak.get("markiert"))
    print("Splits:", dict(Counter(split.values())))


if __name__ == "__main__":
    main()
