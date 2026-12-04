"""Verbindliche Schnittstellen zwischen Stimme, Hirn, Wissen und Oberfläche.

Diese Datei ist der Vertrag zwischen den drei Bereichen. Sie enthält nur
Typen und Signaturen, keine Logik. Änderungen nur per Pull Request, dem alle
drei zugestimmt haben (siehe docs/struktur.md).

Nur Standardbibliothek. Import: `from contracts import Antwort, VERHALTEN`
(mit `src/` im Suchpfad).
"""

from typing import Literal, NotRequired, Protocol, TypedDict

# --- Verhalten -------------------------------------------------------------

Verhalten = Literal[
    "antwort",           # Erklärung oder Rechnung, mit Quelle
    "rueckfrage",        # Angaben fehlen, der Bot fragt nach
    "keine_empfehlung",  # Faktoren und nächster Schritt statt Empfehlung
    "uebergabe",         # persönliche Daten oder keine verlässliche Quelle
    "medizin",           # medizinische Frage, Verweis auf die 24h-Beratung
]
VERHALTEN: tuple[str, ...] = (
    "antwort", "rueckfrage", "keine_empfehlung", "uebergabe", "medizin",
)

Sprache = Literal["de", "fr", "it"]
SPRACHEN: tuple[str, ...] = ("de", "fr", "it")


# --- Gespräch --------------------------------------------------------------

class Nachricht(TypedDict):
    """Ein Beitrag im Gesprächsverlauf."""
    rolle: Literal["nutzer", "bot"]
    text: str


class Antwort(TypedDict):
    """Rückgabe von answer(). Die ersten drei Felder sind Pflicht."""
    typ: Verhalten
    text: str            # in der Sprache der Frage, Hochdeutsch bei Dialekt
    quellen: list[str]   # IDs aus src/knowledge/quellen.<sprache>.json
    sprache: NotRequired[Sprache]
    text_dialekt: NotRequired[str]   # nur wenn Dialekt gewählt und geprüft
    dialekt: NotRequired[str]        # z.B. "bs", "zh", "ag"
    rechnung: NotRequired[dict]      # Zwischenschritte der Rechenfunktion


class Transkript(TypedDict):
    """Rückgabe von transcribe()."""
    text: str        # Hochdeutsch, auch bei Dialekt-Audio
    sprache: Sprache


# --- Wissen ----------------------------------------------------------------

class Quelle(TypedDict):
    """Ein Abschnitt im Quellenkorpus."""
    id: str            # "Q01" Gesetz, "E01" Erklärung, "K01" Kontakt, "B01" Beispiel
    thema: str
    typ: Literal["gesetz", "erklaerung", "kontakt", "beispiel"]
    titel: str
    text: str
    wortlaut: bool     # True = wörtlich übernommen, False = zusammengefasst
    herausgeber: str
    stand: str         # ISO-Datum der gelesenen Fassung
    url: str
    lizenz: str        # Schlüssel aus meta.lizenzen der Korpus-Datei
    pruefstatus: NotRequired[Literal["original", "zusammenfassung"]]
    hinweis: NotRequired[str]   # Vorgabe an den Bot, wie der Abschnitt zu nutzen ist
    erlass: NotRequired[str]


# --- Funktionen ------------------------------------------------------------

class Transcribe(Protocol):
    """src/voice: Audio-Datei rein, hochdeutscher Text und Sprache raus."""
    def __call__(self, audio_pfad: str) -> Transkript: ...


class Answer(Protocol):
    """src/core: eine Frage beantworten.

    `verlauf` enthält die bisherigen Nachrichten ohne die aktuelle Frage.
    Die Funktion hält keinen eigenen Zustand: Wer sie aufruft, verwaltet den
    Verlauf pro Sitzung.
    """
    def __call__(
        self,
        text: str,
        verlauf: list[Nachricht],
        sprache: Sprache | None = None,
        dialekt: str | None = None,
    ) -> Antwort: ...


class LadeQuellen(Protocol):
    """src/knowledge: alle Abschnitte einer Sprache."""
    def __call__(self, sprache: Sprache = "de") -> list[Quelle]: ...
