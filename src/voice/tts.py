"""Local Piper speech, with no browser/cloud speech services."""

import io
import re
import threading
import wave

ZIFFERN = "null eins zwei drei vier fünf sechs sieben acht neun".split()


def fuers_sprechen(text: str) -> str:
    """Rewrite numbers so Piper reads them like a person would."""

    def telefon(match):
        return ", ".join(" ".join(ZIFFERN[int(c)] for c in gruppe) for gruppe in match.group(0).split())

    text = re.sub(r"\b0\d{2,3}(?: \d{2,3}){1,3}\b", telefon, text)  # 0844 277 277 digit by digit
    text = re.sub(r"(?<=\d)['’](?=\d{3})", "", text)  # 1'000 -> 1000
    text = re.sub(r"\bCHF\s*(\d+)", r"\1 Franken", text)
    text = re.sub(r"(\d)\s*%", r"\1 Prozent", text)
    return text


class PiperTTS:
    def __init__(self, model: str):
        from piper import PiperVoice, SynthesisConfig

        self.voice = PiperVoice.load(model)
        # Calmer, steadier delivery than the defaults (tested by Andrea, #32).
        self.config = SynthesisConfig(length_scale=1.08, noise_w_scale=0.1, noise_scale=0.5, sentence_silence=0.25)
        self.lock = threading.Lock()

    def synthesize(self, text: str) -> bytes:
        output = io.BytesIO()
        with self.lock, wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(self.voice.config.sample_rate)
            self.voice.synthesize_wav(fuers_sprechen(text), wav, syn_config=self.config, set_wav_format=False)
        return output.getvalue()
