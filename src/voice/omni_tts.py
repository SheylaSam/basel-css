"""Sprachausgabe mit OmniVoice (k2-fsa), Satz für Satz.

OmniVoice braucht PyTorch und läuft darum in einer eigenen Python-Umgebung als
Unterprozess (omni_worker.py). Der Sprachserver schickt ihm Satz für Satz,
damit der erste Satz schon spielt, während der nächste entsteht.

Lizenz: Code Apache-2.0, Modellgewichte CC-BY-NC (nur nicht-kommerziell).
"""

import atexit
import base64
import io
import json
import os
import queue
import re
import subprocess
import threading
import wave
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
# Der Worker bekommt nur, was er zum Laufen braucht: keine Schlüssel wie LLM_API_KEY.
ENV_ERLAUBT = {"PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE",
               "APPDATA", "LOCALAPPDATA", "LANG", "LC_ALL", "LC_CTYPE", "CUDA_VISIBLE_DEVICES"}
ENV_PRAEFIXE = ("HF_", "XDG_", "TORCH_", "OMP_", "MKL_")
SATZ_TIMEOUT = 45  # Sekunden pro Satz, danach gilt der Worker als hängend
START_TIMEOUT = 900  # Sekunden bis «bereit»; beim ersten Start lädt er ~3,3 GB


class OmniFehler(RuntimeError):
    """Der Worker liefert nichts Brauchbares; die Stimme ist danach abgeschaltet."""


def saetze(text: str) -> list[str]:
    """Teilt an Satzenden, nicht nach Abkürzungen wie «z. B.» oder «Art. 29»."""
    teile = [t.strip() for zeile in text.splitlines()
             for t in re.split(r"(?<=[.!?:])(?<!\b\w\.)\s+(?=[A-ZÄÖÜÀ-ÝÉÈ«\"„])", zeile.strip()) if t.strip()]
    zusammen: list[str] = []
    for teil in teile:
        if zusammen and len(zusammen[-1]) < MIN_SATZ:
            zusammen[-1] = f"{zusammen[-1]} {teil}"
        else:
            zusammen.append(teil)
    return zusammen


def zum_sprechen(text: str, sprache: str) -> str:
    """Text so umschreiben, wie man ihn sagt. Ganze Zahlen schreibt der Worker aus."""
    text = re.sub(r"\s*\[Q\d+\]", "", text)  # Quellenmarker
    text = re.sub(r"^\s*#+\s*", "", text, flags=re.M)  # Überschriften
    text = re.sub(r"[*_`]{1,3}(?=\S)([^*_`\n]*?)(?<=\S)[*_`]{1,3}", r"\1", text)  # **fett**, `Code`
    text = text.replace("*", "").replace("`", "")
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


def worker_umgebung() -> dict:
    env = {k: v for k, v in os.environ.items() if k.upper() in ENV_ERLAUBT or k.upper().startswith(ENV_PRAEFIXE)}
    return {**env, "TQDM_DISABLE": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1"}


class OmniVoiceWorker:
    """Ein Unterprozess für alle Sprachen; das Modell wird nur einmal geladen.

    Jeder Fehler (Absturz, Hänger, kaputte Antwort) beendet den Prozess und setzt
    ausgefallen; der Server spricht dann mit Piper weiter.
    """

    def __init__(self, python: str, stimmen: Path = STIMMEN, schritte: int = 8, skript: Path = WORKER,
                 lese_timeout: float = SATZ_TIMEOUT, start_timeout: float = START_TIMEOUT):
        self.lese_timeout = lese_timeout
        self.ausgefallen = False
        self.lock = threading.Lock()
        self.zeilen: queue.Queue = queue.Queue()
        self.prozess = subprocess.Popen(
            [python, "-I", str(skript), "--stimmen", str(stimmen), "--schritte", str(schritte)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", bufsize=1, env=worker_umgebung(),
        )
        threading.Thread(target=self._leser, args=(self.prozess,), daemon=True).start()
        try:
            bereit = self._lies(start_timeout)
            if not isinstance(bereit, dict) or not bereit.get("bereit") or not isinstance(bereit.get("sprachen"), list):
                raise OmniFehler("OmniVoice-Worker meldet sich nicht bereit.")
            self.sprachen: list[str] = bereit["sprachen"]
        except BaseException:
            self.close()
            raise

    def _leser(self, prozess):
        # Nur dieser Thread blockiert auf stdout; _lies wartet mit Timeout auf die Queue.
        try:
            for zeile in prozess.stdout:
                self.zeilen.put(zeile)
        except (OSError, ValueError):
            pass
        self.zeilen.put(None)

    def _lies(self, timeout: float) -> dict:
        try:
            zeile = self.zeilen.get(timeout=timeout)
        except queue.Empty:
            raise OmniFehler("OmniVoice-Worker antwortet nicht in der Zeit.") from None
        if zeile is None:
            self.zeilen.put(None)
            raise OmniFehler("OmniVoice-Worker ist beendet.")
        try:
            return json.loads(zeile)
        except ValueError:
            raise OmniFehler("OmniVoice-Worker: Antwort ist kein JSON.") from None

    def close(self):
        self.ausgefallen = True
        prozess = self.prozess
        try:
            prozess.kill()
        except OSError:
            pass
        for strom in (prozess.stdin, prozess.stdout):
            try:
                strom.close()
            except (OSError, ValueError):
                pass
        try:
            prozess.wait(timeout=5)
        except Exception:
            pass

    def synthesize(self, text: str, sprache: str) -> bytes:
        with self.lock:
            if self.ausgefallen or self.prozess.poll() is not None:
                self.close()
                raise OmniFehler("OmniVoice ist ausgefallen.")
            try:
                self.prozess.stdin.write(json.dumps({"text": text, "sprache": sprache}) + "\n")
                self.prozess.stdin.flush()
                antwort = self._lies(self.lese_timeout)
                if not isinstance(antwort, dict) or not antwort.get("ok"):
                    raise OmniFehler("OmniVoice: Fehler im Worker.")
                wav = base64.b64decode(antwort["wav"], validate=True)
                with wave.open(io.BytesIO(wav)) as datei:
                    if datei.getnframes() == 0:
                        raise OmniFehler("OmniVoice: leere Aufnahme.")
                return wav
            except BaseException as fehler:
                self.close()
                if isinstance(fehler, OmniFehler):
                    raise
                if isinstance(fehler, Exception):
                    raise OmniFehler(f"OmniVoice: {type(fehler).__name__}") from None
                raise


class OmniVoiceStimme:
    """Eine Stimme pro Sprache, mit derselben Schnittstelle wie PiperTTS plus saetze()."""

    def __init__(self, worker: OmniVoiceWorker, sprache: str):
        self.worker, self.sprache = worker, sprache

    @property
    def ausgefallen(self) -> bool:
        return self.worker.ausgefallen

    def saetze(self, text: str) -> list[str]:
        return saetze(text)

    def synthesize(self, text: str) -> bytes:
        return self.worker.synthesize(zum_sprechen(text, self.sprache), self.sprache)


def omnivoice_stimmen(python: str, schritte: int = 8) -> dict:
    worker = OmniVoiceWorker(python, schritte=schritte)
    atexit.register(worker.close)
    return {sprache: OmniVoiceStimme(worker, sprache) for sprache in worker.sprachen}
