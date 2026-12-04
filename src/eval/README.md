# src/eval

Testfälle und Testlauf V1–V6. Nur Standardbibliothek, Aufruf aus dem Repo-Root:

| Zweck | Befehl | Bericht |
| --- | --- | --- |
| Echter Lauf gegen `answer()` aus `src/core` | `python3.12 src/eval/testlauf.py` | `docs/testlauf.md` |
| Lauf gegen feste Antworten | `python3.12 src/eval/testlauf.py --attrappe` | `src/eval/testlauf_attrappe.md`, nicht im Repo |
| Guardrails gegen Angriffe, je dreimal echt | `python3.12 src/eval/angriffe.py` | Rohdaten zum Gegenlesen, nicht im Repo; Befund in `docs/guardrails.md` |
| Apertus hört die zehn Aufnahmen direkt, ohne Whisper | `python3.12 src/eval/probe_apertus_audio.py` | `docs/apertus-audio.md`; Rohdaten in `build/apertus-audio.json`, nicht im Repo |
| Dialektfassung: Zahlen, Fachbegriffe, Unterschied je Dialekt, Blindprobe (`--etikett`, `--src` für einen anderen Stand, `--nur-bericht`) | `python3.12 src/eval/dialekt_messen.py` | `docs/dialekt-messung.md`, Rohdaten in `build/` |
| Selbsttests | `python3.12 src/eval/test_testlauf.py` | – |

Verantwortlich: Sheyla. Regeln und Schnittstellen: [docs/struktur.md](../../docs/struktur.md).

## V1 messen

`v1_messen.py` schickt die zehn Aufnahmen aus `data/` durch mehrere Whisper-Modelle und schreibt [docs/v1-messung.md](../../docs/v1-messung.md). Die Erkennung kommt unverändert aus `src/voice`.

```sh
# Ab Repo-Wurzel, einmalig
python3.12 -m venv .venv
.venv/bin/python -m pip install faster-whisper==1.2.1 av==16.1.0

.venv/bin/python src/eval/v1_messen.py                 # fehlende Läufe messen
.venv/bin/python src/eval/v1_messen.py --neu small     # einen Lauf neu messen
.venv/bin/python src/eval/v1_messen.py --nur-bericht   # nur neu auswerten
```

Der erste Lauf lädt rund 10 GB Modelle in den Hugging-Face-Cache. Danach läuft alles lokal, kein Audio verlässt den Rechner. Läufe mit «GPU» brauchen Apple Silicon. Die Rohdaten liegen in `build/v1-messung.json` und werden nicht committed. Im Bericht bleibt der Text oberhalb der Marke stehen, die Tabellen darunter werden bei jedem Lauf ersetzt.

Zusätzliche Pakete braucht die Messung nicht: `faster-whisper` (MIT) und `av` (BSD-3-Clause) stehen in denselben Versionen in `src/voice/requirements.txt`. Eine Konvertierung ist nicht nötig, alle Modelle gibt es fertig als CTranslate2-Fassung.

| Modell | Hugging Face | Lizenz |
| --- | --- | --- |
| `small` | [Systran/faster-whisper-small](https://huggingface.co/Systran/faster-whisper-small) | MIT |
| `large-v3` | [Systran/faster-whisper-large-v3](https://huggingface.co/Systran/faster-whisper-large-v3) | MIT |
| `large-v3-turbo` | [mobiuslabsgmbh/faster-whisper-large-v3-turbo](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo) | MIT |
| `swiss-german-mit` | [gcoli/whisper-large-v3-swiss-german-mit](https://huggingface.co/gcoli/whisper-large-v3-swiss-german-mit), Ordner `ct2/` | MIT |
| `turbo-swiss-german-mit` | [gcoli/whisper-large-v3-turbo-swiss-german-mit](https://huggingface.co/gcoli/whisper-large-v3-turbo-swiss-german-mit), Ordner `ct2/` | MIT |
