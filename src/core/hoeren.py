"""Apertus hört mit, Whisper hilft (Variante 1, Entscheid 2 in docs/stand.md).

Apertus bekommt die Aufnahme und das Transkript von Whisper und korrigiert nur Hörfehler
(«Franschiesen» → «Franchise»). Allein erfindet Apertus bei Mundart flüssige, falsche Fragen
(docs/apertus-audio.md: 11 von 34 Schlüsselinhalten). Darum gilt das Whisper-Transkript, sobald
Apertus inhaltlich davon abweicht:

- eine Zahl, die Whisper nicht gehört hat (Beträge entscheiden über die Rechnung),
- eine heikle Absicht fällt weg, die Whisper gehört hat (Empfehlung, Versichertennummer/Nachschauen,
  Notfall, Medizin): sonst greifen die Schutzregeln in answer() nicht,
- die Länge weicht stark ab, die Antwort ist leer, das Modell fällt aus oder ist zu langsam.

    from core.hoeren import verstehen
    r = verstehen(wav_bytes, whisper_text, sprache="de")
    r["text"]    # was an answer() geht
    r["quelle"]  # "apertus" oder "whisper"
    r["grund"]   # warum Whisper gilt, sonst None
"""
from __future__ import annotations

import base64
import re

from . import llm, regeln
from .router import _RE, tausender

HOEREN_FRIST = 8.0  # Sekunden für den Apertus-Aufruf, danach gilt Whisper
HOEREN_TOKENS = 220
HOEREN_MAX_BYTES = 20_000_000  # grösser: gar nicht erst ans Gateway, Whisper gilt
MIN_UEBERLAPP = 0.5  # Anteil der Whisper-Wörter, die in der Apertus-Fassung wiederkommen müssen

_ANWEISUNG = {
    "de": ("Eine Person stellt einer Krankenversicherung eine Frage, oft auf Schweizerdeutsch. "
           "Unten steht das Transkript einer automatischen Spracherkennung. Es kann Hörfehler enthalten, "
           "zum Beispiel «Franschiesen» statt «Franchise» oder «Streihel» statt «dreihundert».\n"
           "Höre die Aufnahme und schreibe die Frage auf Hochdeutsch auf. Korrigiere nur Hörfehler. "
           "Lass nichts weg, füge nichts hinzu, beantworte die Frage nicht. "
           "Zahlen nur, wenn sie in der Aufnahme gesagt werden. Gib nur die Frage aus.\n\n"
           "Transkript der Spracherkennung: "),
    "fr": ("Une personne pose une question à une assurance maladie. Ci-dessous la transcription d'une "
           "reconnaissance vocale automatique, qui peut contenir des erreurs d'écoute.\n"
           "Écoute l'enregistrement et écris la question en français. Corrige seulement les erreurs d'écoute. "
           "N'omets rien, n'ajoute rien, ne réponds pas. Donne seulement la question.\n\n"
           "Transcription : "),
    "it": ("Una persona pone una domanda a un'assicurazione malattia. Qui sotto la trascrizione di un "
           "riconoscimento vocale automatico, che può contenere errori di ascolto.\n"
           "Ascolta la registrazione e scrivi la domanda in italiano. Correggi solo gli errori di ascolto. "
           "Non omettere nulla, non aggiungere nulla, non rispondere. Dai solo la domanda.\n\n"
           "Trascrizione: "),
}

# Absichten, die eine Schutzregel auslösen. Hat Whisper sie gehört, muss Apertus sie behalten.
_HEIKEL = {
    "empfehlung": _RE["empfehlung"],
    "eigene_daten": re.compile(_RE["eigene"].pattern + r"|versichert\w*nummer|nummer|numéro|numero|"
                               r"nachschauen|nachsehen|vérifier|controllare", re.I),
    "medizin": _RE["medizin"],
}


def _zahlen(text: str) -> set[str]:
    return {re.sub(r"[^\d]", "", z).lstrip("0") or "0"
            for z in re.findall(r"\d[\d'’ .]*\d|\d", tausender(text))}


_WAEHRUNG = r"(?:franken|fr\.|chf|francs?|franchi)\b"


def _verstuemmelte_betraege(whisper: str) -> int:
    """Stellen, an denen Whisper vor «Franken» ein Wort statt einer Zahl gehört hat («Streihel-Franken»)."""
    return sum(1 for w in re.findall(rf"(\S+?)[- ]{_WAEHRUNG}", tausender(whisper), re.I)
               if not re.search(r"\d", w) and w.lower() not in ("die", "der", "den", "des", "de", "des", "di", "einige", "paar", "ein"))


def _betraege_mit_waehrung(text: str) -> set[str]:
    return {re.sub(r"[^\d]", "", z).lstrip("0") or "0"
            for z in re.findall(rf"(\d[\d'’ .]*\d|\d)\s*{_WAEHRUNG}", tausender(text), re.I)}


def _woerter(text: str) -> int:
    return len(re.findall(r"\w+", text))


def _ueberlapp(whisper: str, apertus: str) -> float:
    """Anteil der Whisper-Wörter (ab 3 Buchstaben), deren Anfang (3 Zeichen) in der Apertus-Fassung vorkommt.
    Grob genug für Hörfehler («Franschiesen» → «Franchise»), streng genug gegen eine andere Frage."""
    w = [x.lower() for x in re.findall(r"\w{3,}", whisper)]
    a = {x.lower()[:3] for x in re.findall(r"\w{3,}", apertus)}
    return sum(1 for x in w if x[:3] in a) / len(w) if w else 1.0


def abweichung(whisper: str, apertus: str) -> str | None:
    """Grund, warum das Whisper-Transkript gilt, oder None, wenn die Apertus-Fassung übernommen wird."""
    if not apertus.strip():
        return "leer"
    neu = _zahlen(apertus) - _zahlen(whisper)
    # Eine neue Zahl gilt nur als Betrag an einer Stelle, die Whisper verstümmelt hat («Streihel-Franken» → 300 Franken).
    if neu and not (neu <= _betraege_mit_waehrung(apertus) and len(neu) <= _verstuemmelte_betraege(whisper)):
        return "neue Zahl " + ", ".join(sorted(neu))
    fehlt = _zahlen(whisper) - _zahlen(apertus)
    if fehlt:
        return "Zahl fehlt " + ", ".join(sorted(fehlt))
    for name, muster in _HEIKEL.items():
        if muster.search(whisper) and not muster.search(apertus):
            return "Absicht fehlt: " + name
    if regeln.pruefe(whisper) and not regeln.pruefe(apertus):
        return "harte Regel fehlt"
    lw, la = _woerter(whisper), _woerter(apertus)
    if lw >= 6 and not 0.6 <= la / lw <= 1.7:
        return f"Länge {la} statt {lw} Wörter"
    if lw < 6 and la > max(8, 2 * lw):
        return f"Länge {la} statt {lw} Wörter"
    if _ueberlapp(whisper, apertus) < MIN_UEBERLAPP:
        return "anderer Inhalt"
    return None


def verstehen(audio: bytes, whisper: str, sprache: str | None = None) -> dict:
    """Frage für answer(): Apertus-Fassung, wenn sie zum Whisper-Transkript passt, sonst Whisper."""
    s = sprache if sprache in _ANWEISUNG else "de"
    if not whisper.strip() or not audio:
        return {"text": whisper, "quelle": "whisper", "grund": "keine Aufnahme"}
    if not llm.konfiguriert():
        return {"text": whisper, "quelle": "whisper", "grund": "kein Modell"}
    # Schutzregeln zuerst auf dem Whisper-Text: Nummern, Notfall und eigene Daten gehen nie ans Gateway
    # (docs/struktur.md §4 Regel 4).
    if regeln.pruefe(whisper) or _HEIKEL["eigene_daten"].search(whisper):
        return {"text": whisper, "quelle": "whisper", "grund": "geschützte Angabe, Audio bleibt lokal"}
    if not audio.startswith(b"RIFF") or len(audio) > HOEREN_MAX_BYTES:
        return {"text": whisper, "quelle": "whisper", "grund": "Audio kein WAV oder zu gross"}
    teil = {"type": "input_audio", "input_audio": {"data": base64.b64encode(audio).decode(), "format": "wav"}}
    nachricht = [{"role": "user", "content": [{"type": "text", "text": _ANWEISUNG[s] + whisper.strip()}, teil]}]
    try:
        apertus = llm.chat(nachricht, max_tokens=HOEREN_TOKENS, temperatur=0.0, timeout=HOEREN_FRIST, versuche=1, art="hoeren")
    except llm.LLMFehler as e:
        return {"text": whisper, "quelle": "whisper", "grund": "Modell nicht erreichbar"}
    apertus = re.sub(r"^\s*(?:transkript|frage|transcription|question|trascrizione|domanda)\s*:\s*", "", apertus, flags=re.I)
    apertus = apertus.strip().strip("«»\"").strip()
    grund = abweichung(whisper, apertus)
    if grund:
        return {"text": whisper, "quelle": "whisper", "grund": grund, "apertus": apertus}
    return {"text": apertus, "quelle": "apertus", "grund": None, "whisper": whisper}
