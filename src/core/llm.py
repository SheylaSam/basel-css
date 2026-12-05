"""Anbindung an Apertus über das Keera-Gateway (OpenAI-kompatibel).

Nur Standardbibliothek. Liest genau LLM_NAME, LLM_BASE_URL, LLM_API_KEY aus
der Umgebung oder aus der Datei .env im Repo-Root (docs/struktur.md, Regel 2).
Inhalte von Gesprächen werden nicht geloggt.
"""

from __future__ import annotations

import collections
import contextlib
import contextvars
import http.client
import statistics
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
    art: str = "anfrage",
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
        start = time.monotonic()
        name = "hört mit" if art == "hoeren" else _kurzname(body["model"])
        try:
            with urllib.request.urlopen(anfrage, timeout=rest) as antwort:
                daten = json.loads(antwort.read().decode("utf-8"))
            inhalt = daten["choices"][0]["message"].get("content") or ""
            tokens = (daten.get("usage") or {}).get("completion_tokens")
            _messen(name, time.monotonic() - start, tokens if isinstance(tokens, int) else None, True, art)
            return _ohne_denken(inhalt)
        except urllib.error.HTTPError as e:
            letzter_fehler = e
            detail = e.read().decode("utf-8", "replace")[:300]
            # Gateway kennt response_format nicht: einmal ohne versuchen (kein Ausfall, nicht mitzählen).
            if e.code == 400 and "response_format" in body and ("response_format" in detail or "json" in detail.lower()):
                _json_modus_abgelehnt = True
                body.pop("response_format")
                continue
            _messen(name, time.monotonic() - start, None, False, art)
            if e.code in (429, 500, 502, 503, 504) and versuch < versuche - 1:
                warte = float(e.headers.get("Retry-After") or 1.5 * (versuch + 1))
                time.sleep(max(0.0, min(warte, 10, _restzeit(timeout) - 1.0)))
                continue
            raise LLMFehler(f"HTTP {e.code}: {detail}") from e
        except (urllib.error.URLError, http.client.HTTPException, OSError, KeyError, IndexError,
                TypeError, UnicodeDecodeError, json.JSONDecodeError) as e:
            # Zeitüberschreitung, weil frist() nur wenig Restbudget liess: Fehler des Aufrufers, nicht von Apertus.
            if not (rest < timeout and _ist_timeout(e)):
                _messen(name, time.monotonic() - start, None, False, art)
            letzter_fehler = e
            if versuch < versuche - 1:
                time.sleep(max(0.0, min(1.0 * (versuch + 1), _restzeit(timeout) - 1.0)))
                continue
    raise LLMFehler(f"Gateway nicht erreichbar: {letzter_fehler!r}")


# Auslastung: jede Anfrage an Apertus mit Modell, Dauer, Tokens und Ergebnis, ohne Inhalte.
# deque.append ist threadsicher; die Oberfläche zeigt daraus «Apertus-Auslastung» (GET /voice/apertus).
_MESSUNGEN: collections.deque = collections.deque(maxlen=300)


def _messen(modell: str, sekunden: float, tokens: int | None, ok: bool, art: str = "anfrage") -> None:
    _MESSUNGEN.append({"t": time.time(), "modell": modell, "s": round(sekunden, 2), "tokens": tokens, "ok": ok, "art": art})


def _ist_timeout(e: BaseException) -> bool:
    return isinstance(e, TimeoutError) or (isinstance(e, urllib.error.URLError) and isinstance(e.reason, TimeoutError))


def _kurzname(modell: str) -> str:
    return "8B" if "8B" in modell else "70B" if "70B" in modell else modell.rsplit("/", 1)[-1]


def auslastung(fenster: float = 300.0) -> dict:
    """Zusammenfassung der Anfragen der letzten `fenster` Sekunden, pro Modell."""
    jetzt = time.time()
    werte = [m for m in list(_MESSUNGEN) if jetzt - m["t"] <= fenster]
    modelle = {}
    for name in sorted({m["modell"] for m in werte}):
        eigene = [m for m in werte if m["modell"] == name]
        gut = [m for m in eigene if m["ok"]]
        raten = [m["tokens"] / m["s"] for m in gut if m["tokens"] and m["s"] > 0]
        modelle[name] = {
            "anfragen": len(eigene),
            "fehler": len(eigene) - len(gut),
            "median_s": round(statistics.median([m["s"] for m in gut]), 2) if gut else None,
            "tokens_pro_s": round(statistics.median(raten), 1) if raten else None,
            "stufe": None,
            "letzte": [{"alter_s": round(jetzt - m["t"]), "s": m["s"], "ok": m["ok"]} for m in eigene[-30:]],
        }
    rang = ["unbekannt", "normal", "langsam", "überlastet"]
    for name, m in modelle.items():
        m["stufe"] = stufe(name, m["median_s"], m["anfragen"], m["fehler"])
    gesamt = max((m["stufe"] for n, m in modelle.items() if n != "hört mit"), key=rang.index, default="unbekannt")
    return {"fenster_s": int(fenster), "stufe": gesamt, "modelle": modelle}


# Ab welcher Median-Dauer (Sekunden) ein Modell als langsam bzw. überlastet gilt.
# Nachts gemessen: 8B ~0,5 s, 70B ~1 s, Mithören ~3 s (Budget im Sprachserver 5 s).
_SCHWELLEN = {"8B": (2.0, 5.0), "70B": (4.0, 10.0), "hört mit": (5.0, 10.0)}


_MIN_ANFRAGEN = 3


def stufe(modell: str, median_s: float | None, anfragen: int, fehler: int) -> str:
    if anfragen >= _MIN_ANFRAGEN and fehler / anfragen >= 0.5:  # ein einzelner Fehler macht nicht rot
        return "überlastet"
    if median_s is None:
        return "unbekannt"
    langsam, ueberlastet = _SCHWELLEN.get(modell, (4.0, 10.0))
    return "normal" if median_s < langsam else "langsam" if median_s < ueberlastet else "überlastet"


def messprobe(modell: str) -> None:
    """Kleine Anfrage nur zum Messen (Dauer, Tokens/s), wenn keine echten Gespräche laufen."""
    with contextlib.suppress(LLMFehler):
        chat([{"role": "user", "content": "Zähle von 1 bis 30, nur Zahlen mit Komma."}],
             max_tokens=60, timeout=20.0, versuche=1, modell=modell, art="probe")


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
