"""Local Piper speech, with no browser/cloud speech services."""

import io
import threading
import wave


class PiperTTS:
    def __init__(self, model: str):
        from piper import PiperVoice

        self.voice = PiperVoice.load(model)
        self.lock = threading.Lock()

    def synthesize(self, text: str) -> bytes:
        output = io.BytesIO()
        with self.lock, wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(self.voice.config.sample_rate)
            self.voice.synthesize_wav(text, wav, set_wav_format=False)
        return output.getvalue()
