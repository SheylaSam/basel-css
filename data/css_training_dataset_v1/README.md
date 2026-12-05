# css_training_dataset_v1 (Pilot)

Trainingsdaten für Weg A: LoRA-Feintuning von `swiss-ai/Apertus-v1.5-8B-SFT` auf Clariden (Josip). Aufbau nach Josips Datensatz-Prompt, Umfang nach Entscheid vom 5.12.2026: **Hochdeutsch, Baseldeutsch, Aargauerdeutsch** (Variante 3).

Neu bauen: `python3 src/training/css_dataset.py` (ohne Netz, deterministisch, Seed 42). Inhalte: `src/training/familien_pilot.py`.

## Stand

| | |
| --- | --- |
| Fragenfamilien | 20 (Pilot), je in de, basel, aargau → 60 Dialoge |
| Text-SFT | 262 Beispiele: grounded_qa 100, text_normalization 80, text_dialect_classification 42, dialect_translation 40 |
| Audio-SFT | 240 Vorlagen in `sft/audio_pending/`. Audio lokal mit Piper erzeugbar (unten). Task F nicht trainieren |
| Splits | nach Familie: train 16, validation 2, test 2 |

`grounded_qa` gibt es für die Dialekte zweimal: einmal mit der Frage im Dialekt und einmal mit der hochdeutschen Frage (`input_language: de`). Die zweite Form entspricht der Demo, weil Whisper Mundart hochdeutsch schreibt.

## Was geprüft ist und was nicht

| Stufe | Stand |
| --- | --- |
| Automatisch | Quellen-IDs vorhanden, Rechenfälle mit `core.rechnung.berechne` nachgerechnet, jede Zahl in der Antwort steht in Quelle, Frage oder Rechnung, alle Varianten mit denselben Zahlen, keine hochdeutschen Formen in der Mundart, Dialektmerkmale passen, keine Duplikate, keine Familie in zwei Splits, Überschneidung mit den 81 Evaluationsfragen (Wort-Jaccard, höchster Wert 0,29). Zwei Familien lagen zuerst bei 0,52 (Satzbau wie F04) und wurden neu formuliert. |
| KI-gestützt | Texte von Claude geschrieben. Keine unabhängige KI-Prüfung. |
| Menschlich | **Basel sprachlich freigegeben** von Andrea am 5.12.2026 (eine Korrektur), `dialect_verified: true`. Fachlich ausstehend (Sheyla oder Andrea). Aargau: niemand im Team, ungeprüft. Stimmen Basel und Aargau von Andrea angehört: «perfekt». |

`dialect_verified` ist nur für Basel `true`. `facts_verified`, `audio_verified` und `quality_verified` stehen überall auf `false`. Liste zum Prüfen: `quality/pending_review.jsonl`.

## Nicht verwendet

- Die 81 Evaluationsfragen und die zehn CSS-Aufnahmen: nur für `quality/leakage_report.json`.
- Von Apertus geschriebener Dialekt: Er war halb hochdeutsch («Bei einer Rechnung vo …»).
- Französisch, Italienisch, Englisch, weitere Dialekte: nicht im Umfang von Variante 3.

## Audio: lokal mit Piper statt ElevenLabs

`src/voice/.venv/bin/python src/training/audio_piper.py` vertont alle 500 Fragen und Antworten (1000 WAV, rund 333 MB) nach `build/css_audio/`, mit Manifest `audio_manifest_piper.jsonl`.

- **Stimmen:** basel, aargau, bern und zuerich mit `d41k4n/piper-swissdial` (SwissDial v1.1, ETH, je eine weibliche Stimme), de mit `de_DE-thorsten-medium`. Andrea hat die Basler Stimme angehört: klingt nach Basel.
- **Souverän:** läuft lokal, kein externer Dienst.
- **Lizenz:** SwissDial-Stimmen CC BY-NC 4.0. Für das Hackathon-Training in Ordnung, für einen Betrieb bei CSS nicht. Die WAV-Dateien kommen darum nicht ins öffentliche Repo.
- **Nur eine Stimme pro Dialekt:** Für `audio_dialect_classification` (Task F) ungeeignet, weil das Modell die Stimme lernen würde statt den Dialekt. Ein Split nach Sprecher ist nicht möglich. E, G und H sind brauchbar, F nicht trainieren.
- Alle Dateien stehen auf `audio_verified: false`, bis jemand sie angehört hat.

## Offen

- **ElevenLabs:** keine Voice IDs, keine Audiodateien. Vorher klären: Darf die Ausgabe zum Training verwendet werden? Passt ein ausländischer Dienst zu den Regeln? `elevenlabs/voice_config.json` reserviert pro Dialekt eine Teststimme gegen Speaker Leakage.
- **TTS-Text:** Zahlen sind hochdeutsch ausgeschrieben («dreihundert»), auch in der Mundart.
- **Umfang:** Ausbau auf 100 Familien erst nach der Freigabe des Pilots.

## Umfang v1 (Stand 5.12.2026)

- 100 Fragenfamilien (css_0001–css_0100) × 5 Varianten: de, basel, aargau, bern, zuerich = 500 Dialoge.
- Splits nach Familie (Seed 42): train 80, validation 10, test 10.
- Alle 100 Familien bestehen die automatischen Prüfungen: Quellenbezug, Beträge nachgerechnet, keine Eval-Überschneidung (Jaccard < 0.35), keine hochdeutschen Formen, keine fremden Dialektmerkmale.
- **Sprachlich geprüft:** nur Basel css_0001–css_0020 (Andrea). Offen: Basel css_0021–0100 (Andrea), Bern (Josip), Zürich (Sheyla), Aargau (niemand im Team).
- **Fachlich geprüft:** noch nichts (`facts_verified: false`).
