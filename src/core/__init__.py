"""src/core: harte Regeln, Router, Rechenfunktion, Quellenprüfung, Apertus.

Öffentliche Schnittstelle (src/contracts.py):
    from core import answer
    answer(text, verlauf, sprache=None, dialekt=None) -> Antwort

Apertus hört mit, Whisper hilft (docs/stand.md, Entscheid 2):
    from core import verstehen
    verstehen(wav_bytes, whisper_text, sprache) -> {"text", "quelle", "grund"}
"""

from .antwort import answer
from .hoeren import verstehen
from .rechnung import berechne

__all__ = ["answer", "berechne", "verstehen"]
