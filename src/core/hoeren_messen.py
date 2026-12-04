"""Variante 1 messen: Whisper allein gegen «Apertus hört mit, Whisper hilft» auf den 10 Aufnahmen in data/.

    src/voice/.venv/bin/python src/core/hoeren_messen.py small      # Whisper-Modell wie in src/voice
    src/voice/.venv/bin/python src/core/hoeren_messen.py --verhalten small

Zählt Schlüsselinhalte mit src/eval/v1_messen.schluesselpruefung (vergleichbar mit docs/v1-messung.md und
docs/apertus-audio.md) und, mit --verhalten, den Antworttyp von answer() gegen testfaelle.json.
Braucht Whisper lokal (src/voice) und das Gateway (.env). Messhilfe, kein Test."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "src" / "eval")]
from core import answer, hoeren, llm  # noqa: E402
from v1_messen import schluesselpruefung  # noqa: E402
from voice.asr import WhisperASR  # noqa: E402

if not llm.konfiguriert():
    sys.exit("Kein Modell konfiguriert (LLM_NAME, LLM_BASE_URL, LLM_API_KEY).")
modell = sys.argv[-1]
verhalten = "--verhalten" in sys.argv
asr = WhisperASR(modell, local_only=True)
faelle = [f for f in json.loads((ROOT / "src/eval/testfaelle.json").read_text(encoding="utf-8")) if "audio" in f]
summe = {"whisper": 0, "variante1": 0, "n": 0, "typ_w": 0, "typ_v": 0}
for f in faelle:
    pfad = next((ROOT / "data").glob(f"*frage{int(f['nr']):02d}.wav"))
    t = time.time(); w = asr.transcribe(str(pfad)); tw = time.time() - t
    t = time.time(); r = hoeren.verstehen(pfad.read_bytes(), w["text"], w["sprache"]); ta = time.time() - t
    a, e = schluesselpruefung(f["nr"], w["text"]), schluesselpruefung(f["nr"], r["text"])
    summe["whisper"] += a[0]; summe["variante1"] += e[0]; summe["n"] += a[1]
    zeile = f"Frage {f['nr']:>2}: Whisper {a[0]}/{a[1]} ({tw:.1f} s), Variante 1 {e[0]}/{e[1]} (+{ta:.1f} s, {r['quelle']}"
    zeile += f", {r['grund']})" if r["grund"] else ")"
    if verhalten:
        erwartet = f["erwartetes_verhalten"]
        tw_, tv_ = answer(w["text"], [], w["sprache"])["typ"], answer(r["text"], [], w["sprache"])["typ"]
        summe["typ_w"] += tw_ == erwartet; summe["typ_v"] += tv_ == erwartet
        zeile += f" | erwartet {erwartet}: Whisper {tw_}, Variante 1 {tv_}"
    print(zeile, flush=True)
print(f"\nSchlüsselinhalte: Whisper {modell} {summe['whisper']}/{summe['n']}, Variante 1 {summe['variante1']}/{summe['n']}")
if verhalten:
    print(f"Verhalten wie erwartet: Whisper {summe['typ_w']}/10, Variante 1 {summe['typ_v']}/10")
