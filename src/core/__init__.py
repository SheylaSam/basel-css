"""src/core: harte Regeln, Router, Rechenfunktion, Quellenprüfung, Apertus.

Öffentliche Schnittstelle (src/contracts.py):
    from core import answer
    answer(text, verlauf, sprache=None, dialekt=None) -> Antwort
"""

from .antwort import answer
from .rechnung import berechne

__all__ = ["answer", "berechne"]
