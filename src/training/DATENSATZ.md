# css_training_dataset_v1

Trainingsdaten für Weg A: LoRA-Feintuning von `swiss-ai/Apertus-v1.5-8B-SFT` auf Clariden (Josip). Aufbau nach Josips Datensatz-Prompt, Umfang: **Hochdeutsch, Baseldeutsch, Aargauerdeutsch, Berndeutsch, Zürichdeutsch** (100 Fragenfamilien, 500 Dialoge).

> **Zum Trainieren nur `sft/text/train_verified.jsonl` verwenden** (Hochdeutsch plus sprachlich geprüfte Dialekte, aktuell nur Basel css_0001–0020). `sft/text/train.jsonl` enthält auch ungeprüfte Mundart (Aargau: niemand im Team; Bern, Zürich, Basel css_0021–0100 noch nicht gegengelesen). Neue Freigaben in `DIALEKT_FREIGABE` (`src/training/css_dataset.py`) eintragen und neu bauen.

Neu bauen: `python3 src/training/css_dataset.py` (ohne Netz, deterministisch, Seed 42). Inhalte: `src/training/familien_*.py`.

> **Nicht im Repository.** Der Datensatz enthält in jeder SFT-Zeile den Quelltext aus dem Korpus (`source_context`) und darf darum nicht weitergegeben werden. Seit dem 5.12.2026 liegt er nicht mehr im Repository; `data/css_training_dataset_v1/` steht in `.gitignore`. Wer ihn braucht, baut ihn lokal mit dem Befehl oben. Diese Beschreibung lag vorher als `README.md` im Datensatzordner.

## Stand

| | |
| --- | --- |
| Fragenfamilien | 100, je in de, basel, aargau, bern, zuerich → 500 Dialoge |
| Text-SFT | 2314 Beispiele: grounded_qa 900, text_normalization 800, dialect_translation 400, text_dialect_classification 214. Davon in `train_verified.jsonl`: 161 |
| Audio-SFT | 1500 Vorlagen in `sft/audio_pending/` (Tasks E, G, H). Audio lokal mit Piper erzeugbar (unten). Task F (500 Zeilen) liegt getrennt in `task_f_nicht_trainieren.jsonl` |
| Splits | nach Familie: train 80, validation 10, test 10 |

`grounded_qa` gibt es für die Dialekte zweimal: einmal mit der Frage im Dialekt und einmal mit der hochdeutschen Frage (`input_language: de`). Die zweite Form entspricht der Demo, weil Whisper Mundart hochdeutsch schreibt.

## Was geprüft ist und was nicht

| Stufe | Stand |
| --- | --- |
| Automatisch | Quellen-IDs vorhanden, Rechenfälle mit `core.rechnung.berechne` nachgerechnet, jede Zahl in der Antwort steht in Quelle, Frage oder Rechnung, alle Varianten mit denselben Zahlen, keine hochdeutschen Formen in der Mundart, Dialektmerkmale passen, keine Duplikate, keine Familie in zwei Splits, Überschneidung mit den 81 Evaluationsfragen (Wort-Jaccard, Grenzwert 0,35). Im Pilot lagen zwei Familien zuerst bei 0,52 und wurden neu formuliert. |
| KI-gestützt | Texte von Claude geschrieben. Keine unabhängige KI-Prüfung. |
| Menschlich | **Basel sprachlich freigegeben** von Andrea am 5.12.2026 (eine Korrektur), `dialect_verified: true`. Fachlich ausstehend (Sheyla oder Andrea). Aargau: niemand im Team, ungeprüft. Stimmen Basel und Aargau von Andrea angehört: «perfekt». |

`dialect_verified` ist nur für Basel css_0001–0020 `true`. `facts_verified`, `audio_verified` und `quality_verified` stehen überall auf `false`. Liste zum Prüfen: `quality/pending_review.jsonl`.

## Nicht verwendet

- Die 81 Evaluationsfragen und die zehn CSS-Aufnahmen: nur für `quality/leakage_report.json`.
- Von Apertus geschriebener Dialekt: Er war halb hochdeutsch («Bei einer Rechnung vo …»).
- Französisch, Italienisch, Englisch, weitere Dialekte: nicht im Umfang von Variante 3.

## Audio: lokal mit Piper statt ElevenLabs

`src/voice/.venv/bin/python src/training/audio_piper.py` vertont alle 500 Fragen und Antworten (1000 WAV, rund 333 MB) nach `build/css_audio/`, mit Manifest `audio_manifest_piper.jsonl`.

- **Stimmen:** basel, aargau, bern und zuerich mit `d41k4n/piper-swissdial` (SwissDial v1.1, ETH, je eine weibliche Stimme), de mit `de_DE-thorsten-medium`. Andrea hat die Basler Stimme angehört: klingt nach Basel.
- **Souverän:** läuft lokal, kein externer Dienst.
- **Lizenz:** SwissDial-Stimmen CC BY-NC 4.0. Für das Hackathon-Training in Ordnung, für einen Betrieb bei CSS nicht. Die WAV-Dateien kommen darum nicht ins öffentliche Repo.
- **Nur eine Stimme pro Dialekt:** Für `audio_dialect_classification` (Task F) ungeeignet, weil das Modell die Stimme lernen würde statt den Dialekt. Ein Split nach Sprecher ist nicht möglich. Task F liegt darum nicht mehr in den Splits, sondern in `sft/audio_pending/task_f_nicht_trainieren.jsonl`. E, G und H sind brauchbar.
- **NC bleibt NC:** Ein LoRA, das auf CC-BY-NC-Audio trainiert wird, wird dadurch nicht frei. Die Herkunft steht in `technical_report.md` (Regel 7, `docs/struktur.md` Abschnitt 4).
- Alle Dateien stehen auf `audio_verified: false`, bis jemand sie angehört hat.

## Offen

- **ElevenLabs:** nicht verwendet. Der Ordner `elevenlabs/` ist nur eine Vorlage (`voice_id` leer, Pfade `datasets/audio/...`); das tatsächliche Audio kommt mit Piper nach `build/css_audio/` (`audio_manifest_piper.jsonl`). Vor einer Nutzung klären: Darf die Ausgabe zum Training verwendet werden? Passt ein ausländischer Dienst zu den Regeln?
- **Quelltexte im Datensatz (entschieden 5.12.2026: Datensatz aus dem Repository genommen):** Jede SFT-Zeile trägt den Quelltext (`source_context`) aus dem Korpus im Prompt. Das betrifft 10 Abschnitte der Lizenzklasse `bund_web` (admin.ch verlangt schriftliche Zustimmung zur Reproduktion) und 7 von css.ch. Der Datensatz darf darum nicht weitergegeben werden. Er liegt aber im Repository, das öffentlich werden soll. Entweder werden die Quelltexte aus `source_context` entfernt (Bau in `src/training/css_dataset.py`, nicht Teil dieser Dokumentationsänderung) oder der Ordner bleibt aus dem öffentlichen Repo. Der Report nennt dieselbe Lage in Abschnitt 4 (`technical_report.md`).
- **TTS-Text:** Zahlen sind hochdeutsch ausgeschrieben («dreihundert»), auch in der Mundart.
- **Notfall:** 144 kommt nur in 3 von 100 Familien vor (css_0016, 0074, 0099). Bei Zeit weitere Formulierungen ergänzen.

## Umfang v1 (Stand 5.12.2026)

- 100 Fragenfamilien (css_0001–css_0100) × 5 Varianten: de, basel, aargau, bern, zuerich = 500 Dialoge.
- Splits nach Familie (Seed 42): train 80, validation 10, test 10.
- Alle 100 Familien bestehen die automatischen Prüfungen: Quellenbezug, Beträge nachgerechnet, keine Eval-Überschneidung (Jaccard < 0.35), keine hochdeutschen Formen, keine fremden Dialektmerkmale.
- **Sprachlich geprüft:** nur Basel css_0001–css_0020 (Andrea). Offen: Basel css_0021–0100 (Andrea), Bern (Josip), Zürich (Sheyla), Aargau (niemand im Team).
- **Fachlich geprüft:** noch nichts (`facts_verified: false`).
