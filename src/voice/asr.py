"""Implements contracts.Transcribe; all audio decoding stays in memory."""

import io
import threading
from pathlib import Path
from typing import BinaryIO

from contracts import Transkript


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
            segments, info = self.model.transcribe(
                audio, beam_size=5, vad_filter=True, condition_on_previous_text=False,
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()
        if not text:
            raise ValueError("Keine Sprache erkannt. Bitte näher am Mikrofon erneut sprechen.")
        if info.language not in {"de", "fr", "it"}:
            raise ValueError("Erkannte Sprache wird noch nicht unterstützt. Bitte Deutsch, Französisch oder Italienisch verwenden.")
        return {"text": text, "sprache": info.language}

    def transcribe_bytes(self, audio: bytes) -> Transkript:
        return self.transcribe(io.BytesIO(audio))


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
