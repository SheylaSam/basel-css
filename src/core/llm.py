"""Anbindung an Apertus über das Keera-Gateway (OpenAI-kompatibel).

Nur Standardbibliothek. Liest genau LLM_NAME, LLM_BASE_URL, LLM_API_KEY aus
der Umgebung oder aus der Datei .env im Repo-Root (docs/struktur.md, Regel 2).
Inhalte von Gesprächen werden nicht geloggt.
"""

from __future__ import annotations

import contextlib
import contextvars
import http.client
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]


class LLMFehler(RuntimeError):
    """Gateway nicht erreichbar, nicht konfiguriert oder Antwort unbrauchbar."""


def _lade_env() -> None:
    """Liest .env, ohne bereits gesetzte Umgebungsvariablen zu überschreiben."""
    pfad = _ROOT / ".env"
    if not pfad.exists():
        return
    for zeile in pfad.read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if not zeile or zeile.startswith("#") or "=" not in zeile:
            continue
        name, wert = zeile.split("=", 1)
        name, wert = name.strip(), wert.strip().strip('"').strip("'")
        if name in ("LLM_NAME", "LLM_BASE_URL", "LLM_API_KEY") and wert:
            os.environ.setdefault(name, wert)


_lade_env()

# Lehnt das Gateway response_format ab, wird es für den Rest des Prozesses
# weggelassen. Das JSON kommt dann nur über den Prompt.
_json_modus_abgelehnt = False


def konfiguriert() -> bool:
    return all(os.environ.get(n) for n in ("LLM_NAME", "LLM_BASE_URL", "LLM_API_KEY"))


def modellname() -> str:
    return os.environ.get("LLM_NAME", "")


def router_modell() -> str:
    """Schnelles Modell für den Router: dieselbe Familie in 8B, abgeleitet aus LLM_NAME.

    Gemessen am 4.12.2026: 8B-Router mit festen Nachregeln 20/20 im Testlauf,
    1–3 s statt 5–9 s mit 70B. Ist LLM_NAME kein 70B-Modell, gilt LLM_NAME."""
    name = modellname()
    return name.replace("70B", "8B") if "70B" in name else name


_FRIST: contextvars.ContextVar[float | None] = contextvars.ContextVar("llm_frist", default=None)


@contextlib.contextmanager
def frist(sekunden: float):
    """Gesamtbudget für alle chat()-Aufrufe in diesem Block (pro Thread bzw. Kontext)."""
    marke = _FRIST.set(time.monotonic() + sekunden)
    try:
        yield
    finally:
        _FRIST.reset(marke)


def _restzeit(timeout: float) -> float:
    ende = _FRIST.get()
    return timeout if ende is None else min(timeout, ende - time.monotonic())


def chat(
    nachrichten: list[dict],
    *,
    max_tokens: int = 700,
    temperatur: float = 0.0,
    json_modus: bool = False,
    timeout: float = 60.0,
    versuche: int = 3,
    modell: str | None = None,
) -> str:
    """Ein Chat-Completions-Aufruf. Gibt den Text der ersten Antwort zurück."""
    global _json_modus_abgelehnt
    if not konfiguriert():
        raise LLMFehler("LLM_NAME, LLM_BASE_URL oder LLM_API_KEY fehlt (.env)")

    url = os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions"
    body: dict = {
        "model": modell or os.environ["LLM_NAME"],
        "messages": nachrichten,
        "max_tokens": max_tokens,
        "temperature": temperatur,
        "stream": False,
    }
    if json_modus and not _json_modus_abgelehnt:
        body["response_format"] = {"type": "json_object"}

    letzter_fehler: Exception | None = None
    for versuch in range(versuche):
        rest = _restzeit(timeout)
        if rest < 1.0:
            raise LLMFehler("Zeitbudget aufgebraucht")
        anfrage = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {os.environ['LLM_API_KEY']}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(anfrage, timeout=rest) as antwort:
                daten = json.loads(antwort.read().decode("utf-8"))
            inhalt = daten["choices"][0]["message"].get("content") or ""
            return _ohne_denken(inhalt)
        except urllib.error.HTTPError as e:
            letzter_fehler = e
            detail = e.read().decode("utf-8", "replace")[:300]
            # Gateway kennt response_format nicht: einmal ohne versuchen.
            if e.code == 400 and "response_format" in body and ("response_format" in detail or "json" in detail.lower()):
                _json_modus_abgelehnt = True
                body.pop("response_format")
                continue
            if e.code in (429, 500, 502, 503, 504) and versuch < versuche - 1:
                warte = float(e.headers.get("Retry-After") or 1.5 * (versuch + 1))
                time.sleep(max(0.0, min(warte, 10, _restzeit(timeout) - 1.0)))
                continue
            raise LLMFehler(f"HTTP {e.code}: {detail}") from e
        except (urllib.error.URLError, http.client.HTTPException, OSError, KeyError, IndexError,
                TypeError, UnicodeDecodeError, json.JSONDecodeError) as e:
            letzter_fehler = e
            if versuch < versuche - 1:
                time.sleep(max(0.0, min(1.0 * (versuch + 1), _restzeit(timeout) - 1.0)))
                continue
    raise LLMFehler(f"Gateway nicht erreichbar: {letzter_fehler!r}")


def _ohne_denken(text: str) -> str:
    """Entfernt einen allfälligen Denkteil von Apertus (<|inner_prefix|>…<|inner_suffix|>)."""
    if "<|inner_suffix|>" in text:
        text = text.split("<|inner_suffix|>", 1)[1]
    return text.strip()


def json_aus(text: str) -> dict:
    """Erstes JSON-Objekt aus einer Modellantwort, auch mit Codeblock drumherum."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    start = text.find("{")
    if start < 0:
        raise LLMFehler("keine JSON-Antwort")
    tiefe = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        z = text[i]
        if in_string:
            if escape:
                escape = False
            elif z == "\\":
                escape = True
            elif z == '"':
                in_string = False
            continue
        if z == '"':
            in_string = True
        elif z == "{":
            tiefe += 1
        elif z == "}":
            tiefe -= 1
            if tiefe == 0:
                try:
                    return json.loads(text[start : i + 1])
                except json.JSONDecodeError as e:
                    raise LLMFehler(f"JSON kaputt: {e}") from e
    raise LLMFehler("JSON unvollständig")
