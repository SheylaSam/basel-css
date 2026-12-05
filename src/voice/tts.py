"""Local Piper speech, with no browser/cloud speech services."""

import io
import re
import threading
import wave

from .zahlwoerter import ausschreiben

ZIFFERN = "null eins zwei drei vier fünf sechs sieben acht neun".split()


def fuers_sprechen(text: str) -> str:
    """Rewrite numbers so Piper reads them like a person would."""

    def telefon(match):
        return ", ".join(" ".join(ZIFFERN[int(c)] for c in gruppe) for gruppe in match.group(0).split())

    text = re.sub(r"\b0\d{2,3}(?: \d{2,3}){1,3}\b", telefon, text)  # 0844 277 277 digit by digit
    def chf(match):
        ganz = re.sub(r"['’.]", "", match.group(1))  # 1'000 / 1.000 -> 1000
        dez = match.group(2)
        if dez:
            rappen = int(dez.ljust(2, "0"))  # «12.5» = 12 Franken 50
            return f"{ganz} Franken" + (f" {rappen}" if rappen else "")
        return f"{ganz} Franken"

    text = re.sub(r"\bCHF\s*(\d{1,3}(?:['’.]\d{3})+|\d+)(?:[.,](\d{1,2})(?!\d))?", chf, text)
    text = re.sub(r"(?<=\d)['’](?=\d{3})", "", text)  # 1'000 -> 1000
    text = re.sub(r"(\d)\s*%", r"\1 Prozent", text)
    # Webadressen wie man sie sagt: «fedlex.admin.ch» -> «fedlex Punkt admin Punkt ch»
    text = re.sub(r"\b(?:[a-z0-9-]+\.)+(?:ch|com|org|swiss)\b",
                  lambda m: m.group(0).replace(".", " Punkt "), text, flags=re.I)
    return text


def sprechtext(text: str, zahlwoerter: dict | None = None) -> str:
    """Was die Stimme bekommt. Mit Zahlwörtern eines Dialekts werden freigegebene Zahlen ausgeschrieben."""
    text = fuers_sprechen(text)
    return ausschreiben(text, zahlwoerter) if zahlwoerter else text


class PiperTTS:
    def __init__(self, model: str, zahlwoerter: dict | None = None):
        from piper import PiperVoice, SynthesisConfig

        self.voice = PiperVoice.load(model)
        # Calmer, steadier delivery than the defaults (tested by Andrea, #32).
        self.config = SynthesisConfig(length_scale=1.08, noise_w_scale=0.1, noise_scale=0.5, sentence_silence=0.25)
        self.lock = threading.Lock()
        self.zahlwoerter = zahlwoerter  # nur Dialektstimmen, siehe zahlwoerter.py

    def synthesize(self, text: str) -> bytes:
        output = io.BytesIO()
        with self.lock, wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(self.voice.config.sample_rate)
            self.voice.synthesize_wav(sprechtext(text, self.zahlwoerter), wav, syn_config=self.config, set_wav_format=False)
        return output.getvalue()
