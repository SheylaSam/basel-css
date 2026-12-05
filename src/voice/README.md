# Lokale Stimme

Verantwortlich: Josip. ASR, TTS und ein austauschbarer Entwicklungsadapter,
ohne fachliche Versicherungslogik. [Struktur](../../docs/struktur.md).

## Start

```sh
# Ab Repository-Wurzel, Python >= 3.11, Node.js >= 22.12
python3 src/voice/run.py
```

Python 3.11 oder neuer ist erforderlich. Bei einer vorhandenen virtuellen
Umgebung mit einer anderen Python-Version zeigt der Starter einen Hinweis zur
erneuten Einrichtung. Der erste Whisper-Download wird vor dem Serverstart
angekündigt. Die Browseradresse erscheint mit der Bereitschaftsmeldung des
Servers. Standardmässig verwendet der Startweg für den Download den direkten
Hugging-Face-Transport (`HF_HUB_DISABLE_XET=1`); eine gesetzte Umgebungsvariable
hat Vorrang. Bei `--core` meldet der Server, wenn Apertus nicht konfiguriert ist.

Einmalige Installation erfolgt in `src/voice/.venv`; Sprachmodelle liegen in
`src/voice/.models` (Piper) beziehungsweise im lokalen Hugging-Face-Cache
(Whisper). Beides wird nicht committed. Danach unter `http://127.0.0.1:8765`
**Lokaler Sprachserver** wählen. Stoppen mit Ctrl+C. Der erste Modelldownload
benötigt Internet; Audio wird nicht zu Hugging Face gesendet.

Manuell oder nach Vorbereitung ohne Modelldownload zur Laufzeit:

```sh
python3 -m venv src/voice/.venv
src/voice/.venv/bin/python -m pip install -r src/voice/requirements.txt
src/voice/.venv/bin/python -m piper.download_voices --data-dir src/voice/.models de_DE-thorsten-medium
PYTHONPATH=src src/voice/.venv/bin/python -m voice.server --demo \
  --asr-model small --local-only \
  --tts-model src/voice/.models/de_DE-thorsten-medium.onnx
```

`--local-only` benötigt ein bereits gecachtes Whisper-Modell. Ein lokaler
CTranslate2-Modellpfad kann statt `small` verwendet werden. Der Server bindet
nur `127.0.0.1`. Er kann mit `--web-dist src/web/dist` den Vite-Build ausliefern.
Ohne `--asr-model` beziehungsweise `--tts-model` meldet der Handshake die fehlende
Funktion; fehlende Spracherkennung wird nie als echtes Transkript ausgegeben.

## Apertus CSS V2 (Clariden)

Optional: das feingetunte Modell `JJukic22/Apertus-CSS-8B-V2` (LoRA auf
`swiss-ai/Apertus-v1.5-8B-SFT`) läuft als FastAPI im bestehenden Slurm-Job auf
CSCS Clariden. Der Mac lädt keine Gewichte; er spricht nur über einen SSH-Tunnel
mit dem Server. Bericht und Grenzen: [FINAL_IMPLEMENTATION_REPORT.md](../../docs/FINAL_IMPLEMENTATION_REPORT.md).

```sh
# Terminal 1: Tunnel (fragt den laufenden Job ab, prüft /health, bleibt offen)
scripts/clariden_tunnel.sh --job <ID>           # lokal 127.0.0.1:18800 -> Node 127.0.0.1:8000
scripts/clariden_tunnel.sh --job <ID> --check   # nur prüfen

# Terminal 2: Sprachserver mit Core und V2
python3 src/voice/run.py --core core:answer --apertus-v2 http://127.0.0.1:18800
# oder für die Entwicklung: cd src/web && npm run dev -- --apertus-v2 http://127.0.0.1:18800
```

Was V2 im Sprachserver macht (`apertus_v2.py`, `v2_pipeline.py`):

- **Hören (nur mit `--apertus-v2-hoeren`, Standard aus):** Ohne den Schalter geht
  keine Aufnahme und keine Frage an Clariden, nur die hochdeutsche Antwort des Bots
  für die Dialektfassung. Mit dem Schalter geht die Aufnahme an Clariden; V2 erkennt den
  Dialekt (`/dialect`) und schreibt die Frage auf Hochdeutsch (`/normalize`). Ob der
  Server dort Anfragen protokolliert, entscheidet sein Skript (`scripts/apertus_api.py`
  auf Clariden), nicht dieses Repo. Die V2-Fassung geht nur an den Core, wenn
  `core.hoeren.abweichung` nichts findet und sie fast wortgleich bleibt (Wortfolge ≥ 80 %,
  Fachbegriffe erhalten, keine neuen heiklen Begriffe). Sonst gilt Whisper, auch wenn
  die Beträge abweichen (ohne Rückfrage). Geschützte und persönliche Angaben
  (Versichertennummer, Notfall, Name, Adresse, Geburtsdatum) verlassen den Mac nicht.
  `/transcribe` wird nicht aufgerufen (Whisper hört schon). Im Live-Test half das Hören
  auf echten Aufnahmen nicht; darum ist es Opt-in.
- **Antworten:** Der Core bleibt die fachliche Antwort (Regeln, Quellen, Rechner).
  `/answer` ist im Client vorhanden, wird aber nicht benutzt, damit keine Antwort
  an den Schutzregeln des Core vorbeigeht.
- **Dialekt:** Die manuelle Auswahl gilt. «Automatisch erkennen» übernimmt nur
  einen trainierten Dialekt (Basel, Aargau, Bern, Zürich), sonst Hochdeutsch.
  Zuerst gelten die festen, geprüften Sätze des Core, dann `/translate`. Die
  Fassung wird verworfen, wenn sich Zahlen, Fachbegriffe, Eigennamen,
  Quellenmarken oder Satzzahl ändern (Regeln aus `core.dialekt`); dann bleibt
  Hochdeutsch. Wallis, Innerschweiz, St. Gallen und Graubünden sind nicht trainiert,
  laufen wie bisher über den Core und sind in der Auswahl so gekennzeichnet.
- **Ausfall:** Ist V2 nicht erreichbar oder zu langsam (12 s fürs Hören, 15 s für
  den Dialekt), gilt Whisper, und die Dialektfassung kommt wie ohne V2 vom Core.
  Danach pausiert V2 (45 s nach Timeout, 15 s ohne Verbindung) und gilt erst nach
  einem erfolgreichen `/health` wieder; so wartet nicht jede Frage erneut aufs Zeitlimit.
  Die Oberfläche zeigt «pausiert» oder «nicht erreichbar». Es gibt keine Ersatz- oder
  Mock-Antwort im Betrieb.
- **Ressourcen:** höchstens eine Generierung gleichzeitig (die GPU rechnet
  seriell), ein Verbindungspool, kein Retry nach Timeout, Audio nur im Speicher.

Optionen von `voice.server`: `--apertus-v2 URL` (http nur auf 127.0.0.1),
`--apertus-v2-token-datei PFAD` (Bearer-Token, falls der Server einen verlangt,
nie ins Repo), `--apertus-v2-timeout SEK` (Standard 60), `--apertus-v2-hoeren` (Aufnahme auch an V2
zum Hören; Standard aus, siehe oben), `--lexikon PFAD`
(`lexicon.sqlite`; Idiotikon/Sprachatlas, CC BY-SA 4.0, nur als historische,
ungeprüfte Belege in den technischen Details, nie in der Antwort). Konfiguration
bewusst über Startargumente statt neue Umgebungsvariablen
([struktur.md](../../docs/struktur.md), Regel 2).

Tests ohne Netz und ohne Modell (`MockV2` ist ein gekennzeichneter Testserver):

```sh
cd src && python -m unittest voice.test_apertus_v2
```

Messlauf gegen einen laufenden Sprachserver (Beleg der Live-Zahlen im Bericht):
`PYTHONPATH=src python -m voice.v2_messung --port 8765 --dialekt be --aus docs/messungen/<datei>.jsonl data/*.wav`.

## ASR-Vertrag und zehn Audios

`from voice import transcribe` erfüllt unverändert
`transcribe(audio_pfad) -> {text, sprache}` aus `src/contracts.py`.
`WhisperASR` erlaubt einen austauschbaren Modellpfad. Whisper liefert Standardtext,
keine geprüfte Dialektschrift. Sprachdetektion akzeptiert `de`, `fr`, `it`. Eindeutiges Englisch
(Wahrscheinlichkeit ab 0,9, `ENGLISCH_SCHWELLE` in `asr.py`) wird mit einer Fehlermeldung abgelehnt;
unsicheres Englisch oder Mundart wird als Deutsch transkribiert.
Die Erkennung läuft derzeit CPU/int8; VAD entfernt Stille. Browsercontainer
WebM/Opus und MP4 werden im RAM von PyAV dekodiert, ohne temporäre Audiodateien.

```sh
PYTHONPATH=src src/voice/.venv/bin/python -m voice.batch \
  --model small --local-only --output /tmp/meine-asr-messung.json data/??_*.wav
```

Der Batch verarbeitet alle zehn WAV-Dateien und schreibt nur die explizit
angegebene **neue** JSON-Datei. Existierende Ziele werden abgelehnt. Ohne
`--output` geht das Ergebnis nach stdout. Die Originalaudios und TXT-Dateien
bleiben unberührt. Status, Modellname, erkannte Sprache, Transkript und Laufzeit
sind pro Datei sichtbar. Dies ist eine Grundlage für Sheylas V1-Auswertung,
kein automatischer Qualitätsnachweis. Dieselben Dateien sind über das Audio-Labor
in der Oberfläche verarbeitbar.

`small` ist ein lokal ausführbarer Einstieg für Hochdeutsch, kein gemessener
Ersatz für das geplante Schweizer Modell. Für
`gcoli/whisper-large-v3-swiss-german-mit` ist ein zu faster-whisper passendes
CTranslate2-Modell bereitzustellen. Dialektqualität und Schweizer TTS bleiben
offen; es wird keine bestandene Dialektprüfung behauptet.

## Pakete, Modelle und Lizenzen für den Report

| Paket/Modell | Version | Rolle | Lizenz |
| --- | --- | --- | --- |
| aiohttp | 3.14.5 | lokale HTTP-/WebSocket-Brücke | Apache-2.0 AND MIT |
| faster-whisper | 1.2.1 | ASR-Laufzeit | MIT |
| PyAV | 16.1.0 | Audio-Dekodierung im RAM | BSD-3-Clause; gebündelte FFmpeg-Teile separat prüfen |
| Piper TTS | 1.9.0 | lokale Sprachausgabe | GPL-3.0-or-later |
| Systran/faster-whisper-small | Modell-ID `small` | mehrsprachige ASR, CTranslate2 | MIT |
| de_DE-thorsten-medium | Piper-Stimme, heruntergeladene ONNX/JSON | Hochdeutsche Ausgabe | CC0 laut Model Card |

PyAV ist explizit gepinnt: Version 19 entfernt das von faster-whisper 1.2.1
verwendete Argument `metadata_errors`. Die ersten Decoderprüfungen haben diese
Inkompatibilität gezeigt; mit der gepinnten Version wird geprüft.

Transitive Laufzeiten umfassen unter anderem CTranslate2 (MIT), ONNX Runtime
(MIT), NumPy (BSD-3-Clause) und die Piper-Phonemisierung. Die GPL-Lizenz der
aktuellen Piper-Software ist von der CC0-Lizenz der Stimme zu unterscheiden.
Für Verteilung ist die vollständige transitive Lizenzliste mit den tatsächlich
gebündelten Plattform-Wheels zu übernehmen. Der Bericht und die Abgabeunterlagen
bleiben in Sheylas Zuständigkeit und wurden hier nicht geändert.

Primäre Referenzen:
[faster-whisper](https://github.com/SYSTRAN/faster-whisper),
[Piper Python API](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md),
[Thorsten Model Card](https://huggingface.co/rhasspy/piper-voices/blob/main/de/de_DE/thorsten/medium/MODEL_CARD).

## Vorbereitete Integration

[INTEGRATION.md](INTEGRATION.md) beschreibt die lokalen Entwicklungsrouten und
die Einbindung vorhandener `answer`-/`lade_quellen`-Funktionen. `src/api`,
`src/core`, `src/knowledge`, `src/contracts.py` und die gemeinsamen Dokumente
werden durch diese Arbeit nicht verändert.

## Lokaler Prüfstand · 4.12.2026

- React-/TypeScript-Produktionsbuild erfolgreich. Browserlauf mit tatsächlicher
  MediaRecorder-Aufnahme einer synthetischen deutschen Frage, WebSocket,
  Whisper, Piper, Audio-Wiedergabe und Unterbrechung erfolgreich.
- Zusätzlich geprüft: simulierter `NotAllowedError` und fehlendes Mikrofon,
  Autoplay-Ablehnung mit erneutem Abspielen, Freigabe der Mikrofontracks,
  Mobilansicht ohne horizontalen Überlauf, Quellen/Kontakte/Rückfragen,
  unsichere Links, doppelte/verspätete Events, getrennte Sitzungen und Abbruch.
  Die Mikrofonablehnung wurde im Browser automatisiert simuliert; die native
  Berechtigungsoberfläche auf allen Zielgeräten ist noch manuell zu prüfen.
- axe-Prüfung von Startansicht und Gespräch mit Quellen/Kontakten: keine
  gemeldeten WCAG-2/2.1-AA-Verstösse. Kein Ersatz für manuelle Screenreader-
  und Gerätetests. Keine WebKit-/Firefox-Läufe durchgeführt.
- Alle zehn WAV-Testdateien erfolgreich dekodiert und transkribiert: achtmal
  Deutsch, zweimal Französisch. Summe der gemessenen Erkennungszeiten 58,70 s
  auf diesem Mac mit CPU/int8, inklusive VAD/Dekodierung, ohne Modellstart.
  **Dies ist kein bestandener Genauigkeitstest.** Insbesondere Schweizer
  Aufnahmen enthalten noch Fehler bei Fachbegriffen und Zahlen. Keine WER-
  Messung oder Freigabe von Dialektunterstützung.
- Lokaler, ausdrücklich erzeugter Mess-Export:
  `/tmp/css-asr-results-20261204-v2.json`. Keine Originaldatei wurde verändert.
  Der erste, wegen PyAV 19 fehlgeschlagene Lauf wurde separat aufbewahrt;
  ausgewertet wurde ausschliesslich der korrigierte zweite Lauf.
- Whisper-Snapshot: `536b0662742c02347bc0e980a01041f333bce120`.
  SHA-256 Piper-ONNX:
  `fd270eb3d1ebf91d763f8a0f949b1b1bebdfefaea18c3aaf8577dd34536e064f`.

Automatisierte Browser-/Vertragsprüfungen liefen als temporäre QA-Skripte
ausserhalb des Repositories. Sheylas Testsuite und Abgabeunterlagen bleiben
unverändert; die Ergebnisse sind für ihre Übernahme dokumentiert.
