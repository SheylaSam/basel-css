"""Client für den Inferenzserver von Apertus CSS V2 (Clariden, über SSH-Tunnel).

Das feingetunte Modell (LoRA auf swiss-ai/Apertus-v1.5-8B-SFT) läuft als FastAPI auf
einem Compute-Node von CSCS Clariden. Der Mac erreicht es nur über einen Tunnel
(scripts/clariden_tunnel.sh), standardmässig http://127.0.0.1:18800.

Konfiguration über Startargumente des Sprachservers, nicht über Umgebungsvariablen
(docs/struktur.md, Regel 2): --apertus-v2 URL, --apertus-v2-token-datei, --apertus-v2-timeout.

Grundsätze:
- Die GPU arbeitet seriell. Darum geht immer nur eine Generierung gleichzeitig hinaus
  (Semaphore); /health wartet nicht dahinter.
- Wiederholt wird nur, wenn keine Verbindung zustande kam. Ein Timeout wird nicht
  wiederholt, weil der Server dann womöglich noch rechnet.
- Fehler werden als V2Fehler gemeldet. Es gibt hier keinen Ersatzwert und keine
  Mock-Antwort: Wer V2 nicht erreicht, bekommt einen Fehler, nie ein erfundenes Ergebnis.
- Der Token (optional) wird nie geloggt und erscheint in keiner Fehlermeldung.
- Audio wird nur im Speicher gehalten und nicht abgelegt.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import aiohttp

MODEL_ID = "JJukic22/Apertus-CSS-8B-V2"
MAX_AUDIO_BYTES = 15_000_000
# Schutzschalter: Nach einem Timeout pausiert V2 so lange (die GPU rechnet den abgebrochenen
# Aufruf womöglich weiter, der nächste stünde dahinter). Ohne Verbindung (Tunnel zu) kürzer.
PAUSE_NACH_TIMEOUT = 45.0
PAUSE_OHNE_VERBINDUNG = 15.0
# Trainierte Labels des Modells -> Dialektcodes des Core (src/core/dialekt.py). "de" = Hochdeutsch.
LABEL_ZU_CODE = {"de": None, "basel": "bs", "aargau": "ag", "bern": "be", "zuerich": "zh"}
CODE_ZU_LABEL = {code: label for label, code in LABEL_ZU_CODE.items() if code}
# Wallis und Innerschweiz sind nicht trainiert und gelten hier ausdrücklich nicht als unterstützt.
V2_DIALEKTE = frozenset(CODE_ZU_LABEL)


class V2Fehler(Exception):
    """V2 hat nicht geantwortet oder die Antwort passt nicht zum Vertrag. Text ohne Inhalte und Secrets."""

    def __init__(self, art: str, meldung: str):
        super().__init__(meldung)
        self.art = art  # "nicht_konfiguriert", "nicht_erreichbar", "timeout", "http", "antwort", "eingabe"


@dataclass(frozen=True)
class Generierung:
    """Antwort eines generierenden Endpunkts."""

    text: str
    latency_seconds: float | None  # vom Server gemessen
    generated_tokens: int | None
    hit_token_limit: bool
    roundtrip_seconds: float  # lokal gemessen, inklusive Tunnel und Warteschlange


@dataclass
class Status:
    erreichbar: bool | None = None  # None = noch nie geprüft
    modell: str | None = None
    fehler: str | None = None
    geprueft_um: float | None = None
    letzte_latenz: dict = field(default_factory=dict)
    # Schutzschalter: bis dahin keine Aufrufe; danach erst wieder nach erfolgreichem /health.
    pause_bis: float = 0.0
    braucht_pruefung: bool = False

    def pausiert(self) -> bool:
        return self.braucht_pruefung or time.monotonic() < self.pause_bis

    def als_dict(self) -> dict:
        return {
            "configured": True,
            "reachable": self.erreichbar,
            "model": self.modell,
            "error": self.fehler,
            "paused": self.pausiert(),
        }


def label_zu_code(text: str) -> tuple[str | None, bool]:
    """Ausgabe von /dialect -> (Dialektcode oder None für Hochdeutsch, erkannt?).

    Nur die fünf trainierten Labels zählen; alles andere gilt als nicht erkannt.
    Es gibt keine Konfidenz: Der Server liefert keine, und hier wird keine erfunden.
    """
    wort = text.strip().strip(".\"'«»").strip().lower()
    if wort in LABEL_ZU_CODE:
        return LABEL_ZU_CODE[wort], True
    return None, False


def pruefe_wav(audio: bytes) -> None:
    if not isinstance(audio, (bytes, bytearray)) or not audio:
        raise V2Fehler("eingabe", "Leere Aufnahme.")
    if len(audio) > MAX_AUDIO_BYTES:
        raise V2Fehler("eingabe", "Aufnahme grösser als 15 MB.")
    if not (audio[:4] == b"RIFF" and audio[8:12] == b"WAVE"):
        raise V2Fehler("eingabe", "V2 erwartet WAV (RIFF/WAVE).")


def pruefe_url(url: str) -> str:
    """Nur lokaler Tunnel über http, sonst nur https: Der Token darf nie im Klartext ins Netz."""
    teile = urlsplit(url)
    if teile.scheme not in {"http", "https"} or not teile.hostname:
        raise ValueError("--apertus-v2 erwartet eine URL wie http://127.0.0.1:18800")
    if teile.scheme == "http" and teile.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("--apertus-v2 über http nur auf 127.0.0.1 (SSH-Tunnel); sonst https verwenden.")
    if teile.query or teile.fragment or teile.username or teile.password:
        raise ValueError("--apertus-v2 ohne Zugangsdaten, Query oder Fragment angeben.")
    return url.rstrip("/")


def lies_token(pfad: str | Path | None) -> str | None:
    if not pfad:
        return None
    token = Path(pfad).read_text(encoding="utf-8").strip()
    if not token or any(c.isspace() for c in token):
        raise ValueError("Token-Datei ist leer oder enthält Leerraum.")
    return token


class ApertusV2:
    def __init__(self, base_url: str, token: str | None = None, timeout: float = 60.0,
                 connect_timeout: float = 5.0, retries: int = 1, health_timeout: float = 2.5):
        self.base_url = pruefe_url(base_url)
        self._token = token
        self.timeout = timeout
        self.connect_timeout = connect_timeout
        self.health_timeout = health_timeout
        self.retries = max(0, min(retries, 2))
        self.status = Status()
        self._session: aiohttp.ClientSession | None = None
        self._gpu = asyncio.Semaphore(1)

    def __repr__(self) -> str:  # Token nie zeigen
        return f"ApertusV2({self.base_url!r}, token={'gesetzt' if self._token else 'keiner'})"

    def ausfall(self, timeout: bool, meldung: str) -> None:
        """Schutzschalter auslösen: V2 eine Weile überspringen, dann erst nach /health wieder nutzen."""
        self.status.erreichbar = False
        self.status.fehler = meldung
        self.status.pause_bis = time.monotonic() + (PAUSE_NACH_TIMEOUT if timeout else PAUSE_OHNE_VERBINDUNG)
        self.status.braucht_pruefung = True

    @property
    def pausiert(self) -> bool:
        return self.status.pausiert()

    @property
    def pause_vorbei(self) -> bool:
        """Pause abgelaufen, aber noch ohne erfolgreichen Health-Check."""
        return self.status.braucht_pruefung and time.monotonic() >= self.status.pause_bis

    @property
    def beschaeftigt(self) -> bool:
        """Eine Generierung läuft; ein Health-Check könnte dann nur falsch «nicht erreichbar» melden."""
        return self._gpu.locked()

    async def start(self) -> None:
        if self._session is None or self._session.closed:
            # Ein Pool für alle Aufrufe; wenige Verbindungen reichen, der Server rechnet seriell.
            self._session = aiohttp.ClientSession(
                connector=aiohttp.TCPConnector(limit=4, ttl_dns_cache=300),
                headers={"Authorization": f"Bearer {self._token}"} if self._token else None,
            )

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    async def _request(self, methode: str, pfad: str, *, json=None, audio: bytes | None = None,
                       timeout: float | None = None) -> dict:
        await self.start()
        frist = aiohttp.ClientTimeout(total=timeout or self.timeout, sock_connect=self.connect_timeout)
        for versuch in range(self.retries + 1):
            daten = None
            if audio is not None:
                # FormData ist nach einem Versand verbraucht: pro Versuch neu bauen.
                daten = aiohttp.FormData()
                daten.add_field("file", bytes(audio), filename="aufnahme.wav", content_type="audio/wav")
            try:
                async with self._session.request(methode, self.base_url + pfad, json=json, data=daten,
                                                 timeout=frist) as antwort:
                    if antwort.status in {401, 403}:
                        raise V2Fehler("http", "V2 verweigert den Zugriff (Token prüfen).")
                    if antwort.status >= 400:
                        raise V2Fehler("http", f"V2 meldet HTTP {antwort.status} auf {pfad}.")
                    try:
                        inhalt = await antwort.json(content_type=None)
                    except ValueError:
                        raise V2Fehler("antwort", f"V2 lieferte auf {pfad} kein JSON.") from None
                    if not isinstance(inhalt, dict):
                        raise V2Fehler("antwort", f"V2 lieferte auf {pfad} kein Objekt.")
                    return inhalt
            except (aiohttp.ClientConnectorError, aiohttp.ServerDisconnectedError) as fehler:
                if versuch < self.retries:
                    await asyncio.sleep(0.4)
                    continue
                raise V2Fehler("nicht_erreichbar",
                               f"V2 nicht erreichbar unter {self.base_url} (Tunnel offen? Job läuft?).") from fehler
            except asyncio.TimeoutError:
                raise V2Fehler("timeout", f"V2 hat auf {pfad} nicht rechtzeitig geantwortet.") from None
            except aiohttp.ClientError as fehler:
                raise V2Fehler("nicht_erreichbar", f"Verbindung zu V2 abgebrochen ({type(fehler).__name__}).") from None
        raise AssertionError("unerreichbar")

    async def _generiere(self, pfad: str, **kwargs) -> Generierung:
        async with self._gpu:
            start = time.monotonic()
            try:
                inhalt = await self._request("POST", pfad, **kwargs)
            except V2Fehler as fehler:
                if fehler.art in {"nicht_erreichbar", "timeout"}:
                    self.ausfall(fehler.art == "timeout", str(fehler))
                raise
            dauer = time.monotonic() - start
        text = inhalt.get("text")
        if not isinstance(text, str):
            raise V2Fehler("antwort", f"V2-Antwort auf {pfad} ohne Text.")
        latenz = inhalt.get("latency_seconds")
        tokens = inhalt.get("generated_tokens")
        ergebnis = Generierung(
            text=text.strip(),
            latency_seconds=float(latenz) if isinstance(latenz, (int, float)) and not isinstance(latenz, bool) else None,
            generated_tokens=tokens if isinstance(tokens, int) and not isinstance(tokens, bool) else None,
            hit_token_limit=inhalt.get("hit_token_limit") is True,
            roundtrip_seconds=round(dauer, 3),
        )
        self.status.erreichbar = True
        self.status.fehler = None
        self.status.letzte_latenz[pfad.strip("/")] = ergebnis.roundtrip_seconds
        return ergebnis

    # Status

    async def health(self) -> dict:
        try:
            inhalt = await self._request("GET", "/health", timeout=self.health_timeout)
        except V2Fehler as fehler:
            self.status.erreichbar = False
            self.status.fehler = str(fehler)
            self.status.geprueft_um = time.time()
            raise
        self.status.erreichbar = True
        self.status.fehler = None
        self.status.geprueft_um = time.time()
        if time.monotonic() >= self.status.pause_bis:
            self.status.braucht_pruefung = False  # Schutzschalter zurück, V2 wieder benutzen
        return inhalt

    async def model(self) -> dict:
        inhalt = await self._request("GET", "/model", timeout=self.health_timeout)
        for schluessel in ("model", "model_id", "adapter", "name", "id"):
            wert = inhalt.get(schluessel)
            if isinstance(wert, str) and wert:
                self.status.modell = wert[:120]
                break
        return inhalt

    # Audio

    async def transcribe(self, wav: bytes) -> Generierung:
        pruefe_wav(wav)
        return await self._generiere("/transcribe", audio=wav)

    async def normalize(self, wav: bytes) -> Generierung:
        pruefe_wav(wav)
        return await self._generiere("/normalize", audio=wav)

    async def dialect(self, wav: bytes) -> Generierung:
        pruefe_wav(wav)
        return await self._generiere("/dialect", audio=wav)

    # Text

    async def answer(self, question: str, context: str) -> Generierung:
        if not question.strip():
            raise V2Fehler("eingabe", "Leere Frage.")
        return await self._generiere("/answer", json={"question": question, "context": context})

    async def translate(self, text: str, dialect: str) -> Generierung:
        """dialect: Core-Code (bs, ag, be, zh) oder trainiertes Label (basel, aargau, bern, zuerich)."""
        label = CODE_ZU_LABEL.get(dialect, dialect)
        if label not in CODE_ZU_LABEL.values():
            raise V2Fehler("eingabe", "Dieser Dialekt ist in V2 nicht trainiert.")
        if not text.strip():
            raise V2Fehler("eingabe", "Leerer Text.")
        return await self._generiere("/translate", json={"text": text, "dialect": label})
