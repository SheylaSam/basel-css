"""Sprachausgabe mit OmniVoice (k2-fsa), Satz für Satz.

OmniVoice braucht PyTorch und läuft darum in einer eigenen Python-Umgebung als
Unterprozess (omni_worker.py). Der Sprachserver schickt ihm Satz für Satz,
damit der erste Satz schon spielt, während der nächste entsteht.

Lizenz: Code Apache-2.0, Modellgewichte CC-BY-NC (nur nicht-kommerziell).
"""

import base64
import json
import os
import re
import subprocess
import threading
from pathlib import Path

from .tts import fuers_sprechen

WORKER = Path(__file__).with_name("omni_worker.py")
STIMMEN = Path(__file__).with_name("stimmen") / "omnivoice"

# Fachwörter, die OmniVoice auf Deutsch falsch ausspricht (nach Gehör gewählt).
AUSSPRACHE_DE = {r"\bFranchise\b": "Fransch-iese", r"\bFranchisen\b": "Fransch-iesen"}
WORTE = {
    "fr": {"prozent": "pour cent", "punkt": "point", "franken": "francs"},
    "it": {"prozent": "per cento", "punkt": "punto", "franken": "franchi"},
}
# Kurze Stücke an den nächsten Satz hängen, damit die Stimme nicht abgehackt klingt.
MIN_SATZ = 30


def saetze(text: str) -> list[str]:
    """Teilt an Satzenden, nicht nach Abkürzungen wie «z. B.» oder «Art. 29»."""
    teile = [t.strip() for t in re.split(r"(?<=[.!?:])(?<!\b\w\.)\s+(?=[A-ZÄÖÜÀ-ÝÉÈ«\"„])", text.strip()) if t.strip()]
    zusammen: list[str] = []
    for teil in teile:
        if zusammen and len(zusammen[-1]) < MIN_SATZ:
            zusammen[-1] = f"{zusammen[-1]} {teil}"
        else:
            zusammen.append(teil)
    return zusammen


def zum_sprechen(text: str, sprache: str) -> str:
    """Text so umschreiben, wie man ihn sagt. Ganze Zahlen schreibt der Worker aus."""
    if sprache == "de":
        text = fuers_sprechen(text)
        for muster, ersatz in AUSSPRACHE_DE.items():
            text = re.sub(muster, ersatz, text)
        return text
    worte = WORTE.get(sprache, {})
    # Telefonnummern Ziffer für Ziffer, Gruppen mit Pause.
    text = re.sub(r"\b0\d{2,3}(?: \d{2,3}){1,3}\b", lambda m: ", ".join(" ".join(g) for g in m.group(0).split()), text)
    text = re.sub(r"\bCHF\s*(\d+)(?:[.,](\d{1,2})(?!\d))?",
                  lambda m: f"{m.group(1)} {worte.get('franken', 'CHF')}" + (f" {int(m.group(2).ljust(2, '0'))}" if m.group(2) and int(m.group(2)) else ""),
                  re.sub(r"(?<=\d)['’](?=\d{3})", "", text))
    text = re.sub(r"(\d)\s*%", rf"\1 {worte.get('prozent', '%')}", text)
    text = re.sub(r"\b(?:[a-z0-9-]+\.)+(?:ch|com|org|swiss)\b",
                  lambda m: m.group(0).replace(".", f" {worte.get('punkt', '.')} "), text, flags=re.I)
    return text


class OmniVoiceWorker:
    """Ein Unterprozess für alle Sprachen; das Modell wird nur einmal geladen."""

    def __init__(self, python: str, stimmen: Path = STIMMEN, schritte: int = 8):
        env = {**os.environ, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1"}
        self.prozess = subprocess.Popen(
            [python, "-I", str(WORKER), "--stimmen", str(stimmen), "--schritte", str(schritte)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", bufsize=1, env=env,
        )
        self.lock = threading.Lock()
        bereit = self._lies()
        if not bereit.get("bereit"):
            raise RuntimeError("OmniVoice-Worker meldet sich nicht bereit.")
        self.sprachen: list[str] = bereit["sprachen"]

    def _lies(self) -> dict:
        zeile = self.prozess.stdout.readline()
        if not zeile:
            raise RuntimeError("OmniVoice-Worker ist beendet.")
        return json.loads(zeile)

    def synthesize(self, text: str, sprache: str) -> bytes:
        with self.lock:
            self.prozess.stdin.write(json.dumps({"text": text, "sprache": sprache}) + "\n")
            self.prozess.stdin.flush()
            antwort = self._lies()
        if not antwort.get("ok"):
            raise RuntimeError(f"OmniVoice: {antwort.get('fehler', 'unbekannt')}")
        return base64.b64decode(antwort["wav"])


class OmniVoiceStimme:
    """Eine Stimme pro Sprache, mit derselben Schnittstelle wie PiperTTS plus saetze()."""

    def __init__(self, worker: OmniVoiceWorker, sprache: str):
        self.worker, self.sprache = worker, sprache

    def saetze(self, text: str) -> list[str]:
        return saetze(text)

    def synthesize(self, text: str) -> bytes:
        return self.worker.synthesize(zum_sprechen(text, self.sprache), self.sprache)


def omnivoice_stimmen(python: str, schritte: int = 8) -> dict:
    worker = OmniVoiceWorker(python, schritte=schritte)
    return {sprache: OmniVoiceStimme(worker, sprache) for sprache in worker.sprachen}
