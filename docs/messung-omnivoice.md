# Messung OmniVoice: Tempo und Wartezeit

Sheyla · 5.12.2026 · MacBook M4, PyTorch 2.8.0 auf MPS, `omnivoice` 0.2.1, Modell `k2-fsa/OmniVoice` Revision `3fc979d1`

## Modellgrösse

Laut Hugging Face: `model.safetensors` 2'450 MB und `audio_tokenizer/model.safetensors` 806 MB, zusammen rund **3,3 GB**.

## Rechenzeit pro Satz

Ein Satz von 6 bis 7 s Audio, Stimme aus einer Referenz von 6,5 bis 7,8 s (siehe `src/voice/stimmen/omnivoice/HERKUNFT.md`).

| Schritte | Deutsch | Französisch | Italienisch |
| --- | --- | --- | --- |
| 8 | 5,4 s für 7,1 s Audio | 4,9 s für 6,5 s | 5,7 s für 6,4 s |
| 16 | 10,6 s für 7,2 s | 9,8 s für 6,5 s | 11,9 s für 6,4 s |
| 32 | 21,0 s für 7,2 s | 19,3 s für 6,2 s | 26,6 s für 6,2 s |

Mit 8 Schritten entsteht ein Satz schneller, als er spielt; ab 16 Schritten gibt es Pausen zwischen den Sätzen.
`float16` statt `float32` brachte nichts (gleiche Zeiten). Eine Referenz von 20 s statt 7 s verlangsamte
einen kurzen Satz auf 17 bis 19 s (16 Schritte). Die Wahl «Original, 8 Schritte» fiel nach Hörvergleich.

## Ende-zu-Ende

Sprachserver mit Core, «Apertus hört mit», Whisper `small` und `--omnivoice-python`, Frage als Audio über
den WebSocket, `speak: true`, Sprache `auto`. Zeit ab dem Ende der Aufnahme.

| Frage | Text da | erster Satz hörbar | fertig | Audio-Teile |
| --- | --- | --- | --- | --- |
| CSS-Aufnahme 2 (Basel, Deutsch) | 7,1 s | 11,5 s | 37,9 s | 7 |
| CSS-Aufnahme 4 (Französisch) | 9,3 s | 12,5 s | 20,0 s | 3 |
| Italienisch, mit OmniVoice erzeugte Frage | 5,2 s | 8,6 s | 31,7 s | 6 |

Der erste Satz folgt **3,4 bis 4,4 s** nach dem Text. Ein Lauf, keine Wiederholungen. Start des Workers mit
Aufwärmen: rund 20 s. Die Zeit bis zum Text hängt an Whisper und Apertus, nicht an der Stimme.

Gemessen vor den Robustheits-Änderungen in `1df77fa` (Timeouts, Rückfall auf Piper). Diese ändern den
Ablauf im Erfolgsfall nicht.
