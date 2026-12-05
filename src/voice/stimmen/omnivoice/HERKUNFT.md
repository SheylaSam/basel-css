# Herkunft der OmniVoice-Referenzen

Die drei Referenzen `de.wav`, `fr.wav` und `it.wav` sind **synthetisch**. Keine stammt
von einer echten Person, keine ist eine Aufnahme. Darum braucht es keine Einwilligung
einer Sprecherin oder eines Sprechers, und es wird niemandes Stimme nachgeahmt.

## Wie sie entstanden sind (5.12.2026, Sheyla)

1. Mit OmniVoice (`k2-fsa/OmniVoice`, Revision `3fc979d1`) im Modus «Voice Design» erzeugt,
   also nur aus einer Beschreibung, ohne Referenzaufnahme:

   | Datei | Beschreibung (`instruct`) | Sprache | Zufallswert |
   | --- | --- | --- | --- |
   | `de.wav` | `female, middle-aged, low pitch` | `de` | `torch.manual_seed(2)` |
   | `fr.wav` | `female` | `fr` | keiner gesetzt |
   | `it.wav` | `male` | `it` | keiner gesetzt |

   Gesprochen wurde jeweils eine Musterrechnung (Rechnung 1000, Franchise 300, Sie zahlen 370).
2. Sheyla hat aus mehreren erzeugten Stimmen nach Gehör diese drei gewählt.
3. Die Referenz ist der erste Satz dieser Probe, 6,5 bis 7,8 s, geschnitten am Wortende,
   das Whisper `small` mit Zeitstempeln liefert. Der gesprochene Text steht in `referenz.json`.

Weil Französisch und Italienisch ohne festen Zufallswert entstanden sind, lassen sie sich
nicht Bit für Bit neu erzeugen. Massgeblich sind die Dateien hier.

## Lizenz

Erzeugt mit einem Modell, dessen Gewichte unter CC-BY-NC stehen (nur nicht-kommerziell),
und dessen Audio-Tokenizer unter der «Boson Higgs Audio 2 Community License» steht.
Die Referenzen gelten darum nur für nicht-kommerzielle Nutzung, wie das Modell selbst.

Built with Higgs Materials licensed from Boson AI USA, Inc., Copyright Boson AI USA, Inc.,
All Rights Reserved and Meta Llama 3 licensed under the Meta Llama 3 Community License,
Copyright Meta Platforms, Inc., All Rights Reserved.
