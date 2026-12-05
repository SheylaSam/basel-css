"""Implements contracts.Transcribe; all audio decoding stays in memory."""

import io
import threading
from pathlib import Path
from typing import BinaryIO

from contracts import Transkript


# Whisper kennt rund 100 Sprachen und hält kurze Mundart-Fragen oft für «nl» oder «ar».
# Darum wählt es nur zwischen diesen.
SPRACHEN = ("de", "fr", "it")
# Eindeutiges Englisch (Whisper ist sich fast sicher) lehnt der Bot ab, statt es als Deutsch zu «hören».
# Mundart wird dagegen nie so sicher als Englisch erkannt.
ENGLISCH_SCHWELLE = 0.9


def dekodiere(audio, rate: int = 16_000):
    """Audio dekodieren; unlesbare Bytes als verständlicher ValueError.

    PyAV meldet z. B. für eine MP4-Datei, die nur aus dem ftyp-Header
    besteht (iOS-Simulator ohne Mikrofonsignal: 28 Bytes, keine Frames),
    ein rohes «[Errno 1094995529] Invalid data found … '<none>'». Das darf
    nicht als Fehlermeldung in der Oberfläche landen.
    """
    from faster_whisper.audio import decode_audio

    try:
        return decode_audio(audio, sampling_rate=rate)
    except Exception:
        raise ValueError(
            "Die Aufnahme konnte nicht gelesen werden (leere oder "
            "unvollständige Audiodatei). Bitte erneut aufnehmen; im "
            "iOS-Simulator alternativ die Texteingabe nutzen."
        ) from None


class WhisperASR:
    def __init__(self, model: str = "small", *, local_only: bool = False):
        from faster_whisper import WhisperModel

        self.model = WhisperModel(
            model, device="cpu", compute_type="int8", cpu_threads=4,
            local_files_only=local_only,
        )
        self.lock = threading.Lock()

    def transcribe(self, audio: str | BinaryIO) -> Transkript:
        with self.lock:
            samples = dekodiere(audio)
            _, _, probs = self.model.detect_language(samples, vad_filter=True)
            if dict(probs).get("en", 0.0) >= ENGLISCH_SCHWELLE:
                raise ValueError("Diese Sprache wird nicht unterstützt. Bitte auf Deutsch, Französisch oder Italienisch sprechen.")
            sprache = max((p for p in probs if p[0] in SPRACHEN), key=lambda p: p[1])[0]
            segments, _ = self.model.transcribe(
                samples, language=sprache, beam_size=5, vad_filter=True, condition_on_previous_text=False,
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()
        if not text:
            raise ValueError("Keine Sprache erkannt. Bitte näher am Mikrofon erneut sprechen.")
        return {"text": text, "sprache": sprache}

    def transcribe_bytes(self, audio: bytes) -> Transkript:
        return self.transcribe(io.BytesIO(audio))


def zu_wav(audio: bytes, rate: int = 16_000) -> bytes:
    """Browser-Aufnahme (z.B. WebM/Opus) lokal in 16-kHz-Mono-WAV umwandeln, für core.hoeren.verstehen.
    Nutzt den Decoder von faster-whisper (PyAV), alles im Speicher."""
    import wave

    import numpy as np

    if audio.startswith(b"RIFF"):
        return audio
    samples = dekodiere(io.BytesIO(audio), rate)
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2").tobytes()
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return out.getvalue()


_default: WhisperASR | None = None
_default_lock = threading.Lock()


def transcribe(audio_pfad: str) -> Transkript:
    """Stable team contract; default multilingual small model, CPU/int8.

    For a Swiss model use WhisperASR with a converted CTranslate2 model path.
    No claim of measured Swiss German accuracy is made.
    """
    global _default
    if not Path(audio_pfad).is_file():
        raise FileNotFoundError("Audiodatei nicht gefunden.")
    with _default_lock:
        if _default is None:
            _default = WhisperASR()
    return _default.transcribe(audio_pfad)
