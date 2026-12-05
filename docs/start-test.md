# Starttest: ein Befehl bis zur echten Antwort

- **Datum:** 4.12.2026, 17:04 bis 17:32
- **Commit:** `000b377` (`origin/main`)
- **Rechner:** MacBook, Apple M4, 24 GB RAM, macOS 26.5.1, Node.js 22.23.1, npm 10.9.8
- **Vorgehen:** frischer Worktree ohne `node_modules` und `.venv`, dazu leere Caches für npm, pip und Hugging Face

## Ergebnis

**Ja, ein Befehl genügt, aber nicht auf jedem Rechner.** Der Befehl aus dem Report stimmt in der Form. Beim allerersten Start scheiterte er hier trotzdem: je nach Python mit einem Abbruch, sonst am Download des Sprachmodells.

Dieser Befehl hat mit leeren Caches funktioniert, mit Python 3.11 und 3.14:

```bash
HF_HUB_DISABLE_XET=1 python3.11 src/voice/run.py --core core:answer
```

## Blocker nach Dringlichkeit

| # | Was klemmt | Wo | Wer |
| --- | --- | --- | --- |
| 1 | Der Download des Whisper-Modells bleibt beim ersten Start stehen, ohne Meldung. | `src/voice/run.py` | Josip |
| 2 | Die Oberfläche startet im Modus «UI-Mock» und gibt die Demo-Antwort, auch mit `--core`. | `src/web/app/App.tsx:81` | Josip, gelöst in PR 35 (offen) |
| 3 | Python 3.10 wird nicht abgewiesen. Der Start bricht erst nach der Installation ab, und danach scheitert auch das richtige Python. | `src/voice/run.py` | Josip |
| 4 | Mit einem Python von `uv` endet der Start ohne Fehlermeldung. | `src/voice/run.py` | Josip |
| 5 | Ohne `.env` antwortet der Bot ohne Apertus, und nichts weist darauf hin. | `src/core`, `src/voice/server.py` | Andrea, Josip |
| 6 | `README.md` nennt keinen Startbefehl. | `README.md` | Sheyla |

### 1. Modell-Download bleibt stehen

Letzte Zeile im Terminal, danach passiert nichts mehr:

```
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
```

| Versuch | Ergebnis |
| --- | --- |
| Standard, 1. Start | nach 7 Minuten bei 201 von 484 MB abgebrochen |
| Standard, 2. Start | nach 5 Minuten bei 335 MB abgebrochen |
| Standard, nur der Download | nach 280 Sekunden bei 402 MB abgebrochen |
| `HF_HUB_DISABLE_XET=1`, nur der Download | fertig in 37 Sekunden |
| `HF_HUB_DISABLE_XET=1`, ganzer Start | bereit nach 82 Sekunden (Python 3.14) |
| `HF_HUB_DISABLE_XET=1`, ganzer Start | bereit nach 260 Sekunden (Python 3.11) |
| dieselbe Datei mit `curl` | fertig in 81 Sekunden |

Das spricht für das Übertragungsverfahren Xet als Ursache. Bewiesen ist es nicht: Das WLAN vor Ort schwankte, und es sind wenige Versuche. Wer das Modell schon im Cache hat, merkt nichts davon.

**Vorschlag:** in `run.py` vor dem Serverstart `os.environ.setdefault("HF_HUB_DISABLE_XET", "1")` setzen.

Die Adresse `http://127.0.0.1:8765` steht zudem schon im Terminal, während das Modell noch lädt. Bis zur Zeile `Running on http://127.0.0.1:8765` zeigt der Browser nur einen Verbindungsfehler.

### 2. Die Oberfläche startet im Demo-Modus

Ohne Umschalten antwortet der Bot auf jede Frage:

> Dies ist eine Demo der Sprachoberfläche. Deine Aufnahme wurde empfangen. Die Spracherkennung und die fachlichen Antworten sind hier noch nicht verbunden.

Das Auswahlfeld «Lokaler Sprachserver» liegt weiter unten auf der Seite und ist beim Öffnen nicht zu sehen. PR 35 stellt den Start auf den Servermodus um, PR 34 entfernt den Mock-Modus. Beide ändern `App.tsx`. Getestet habe ich keinen von beiden.

### 3. Python 3.10

`python3` ist auf diesem Mac Version 3.10.13. Der Start installiert rund 30 Sekunden lang alles und bricht dann ab:

```
ImportError: cannot import name 'NotRequired' from 'typing' (<Pfad>/python3.10/typing.py)
```

Danach kommt **derselbe Fehler auch mit `python3.12`**, weil `run.py` das vorhandene `src/voice/.venv` weiterverwendet. Abhilfe:

```bash
rm -rf src/voice/.venv
```

**Vorschlag:** in `run.py` am Anfang die Version prüfen und mit einem klaren Satz abbrechen.

### 4. Python von uv

`python3.12` stammt auf diesem Mac von `uv`. Der Start endet nach «Installiere lokale Sprachlaufzeit …» mit Exit-Code 250, ohne Fehlertext. Erst der direkte Aufruf von `.venv/bin/python` zeigt den Grund:

```
dyld: Library not loaded: @rpath/libpython3.12.dylib
```

`venv.create(...)` kopiert das Python-Programm, statt es zu verlinken. `python3.12 -m venv` funktioniert mit demselben Python.

**Vorschlag:** in `run.py` `venv.create(VOICE / ".venv", with_pip=True, symlinks=True)`.

### 5. Ohne `.env`

Kein Absturz und kein Hinweis, weder im Terminal noch in der Oberfläche. Alle drei Testfragen (Rechnung, Frage 01, Frage 03) bekamen eine Antwort mit Quellen in der richtigen Sprache. Die Rechnung war richtig, die zwei Erklärungen kamen als fester Text. Für die Demo ist das ein guter Rückfall. Die Jury könnte aber Apertus bewerten wollen, ohne dass es läuft.

**Vorschlag:** beim Start eine Zeile ausgeben, wenn `LLM_API_KEY` fehlt.

## Was funktioniert hat

Mit `.env`, im Modus «Lokaler Sprachserver»:

| Prüfung | Ergebnis |
| --- | --- |
| Franchise 300, Rechnung 1'000, als Text direkt an `core.answer` | 370 Franken, 3 Quellen, 1 Sekunde |
| Dieselbe Frage gesprochen, in der Oberfläche | 370 Franken, 3 Quellen, Audio wird abgespielt |
| `data/01_basel_frage01.wav` über den Sprachserver | richtige Antwort, 3 Quellen, 10 Sekunden |
| `data/03_french_frage03.wav` in der Oberfläche | Antwort und Quelle auf Französisch, keine Sprachausgabe (gibt es nur auf Deutsch) |
| Audio-Labor: `03_french_frage03.wav` hochladen | Transkript in 3 Sekunden, ohne Antwort (so vorgesehen) |
| Zweiter Start, alles schon geladen | bereit nach 8 Sekunden |

Zwei Dinge zur Bedienung:

- **Es gibt kein Textfeld.** Eine getippte Frage ist in der Oberfläche nicht möglich. *(Überholt seit 5.12.: Portal-Assistent und `#assistent` haben ein Textfeld und anklickbare Beispielfragen.)*
- **Die Erkennung kann die Rechnung verhindern.** Eine von drei künstlich gesprochenen Kontrollfragen wurde falsch verstanden («Fremdscheiß» statt «Franchise»). Dann fragt der Bot zurück, statt 370 Franken zu nennen.

## Umfang des ersten Starts

| Teil | Grösse |
| --- | --- |
| npm-Pakete | 24 MB |
| Python-Pakete | 99 MB |
| Piper-Stimme | 60 MB |
| Whisper `small` | 484 MB |
| **Download gesamt** | **rund 670 MB** |

Auf der Festplatte kommen `.venv` (300 MB) und `node_modules` (75 MB) dazu.

## Nicht geprüft

- **Mikrofon:** Ich kann keines bedienen. In der Oberfläche kam der Ton aus einer WAV-Datei, die im Browser das Mikrofon ersetzte. Die Mikrofonfreigabe ist damit nicht getestet.
- **Klang der Sprachausgabe:** Audio kam an und wurde abgespielt, angehört habe ich es nicht.
- **Linux.**

## Vorlage für README und Report

**Übergangslösung.** `struktur.md` verlangt genau drei Umgebungsvariablen (Regel 2) und den Start mit einem Befehl (Regel 8). Der Präfix `HF_HUB_DISABLE_XET=1` ist eine zusätzliche Variable. Er entfällt, sobald `run.py` sie selbst setzt ([Issue 39](https://github.com/SheylaSam/basel-css/issues/39)). Das Anlegen der `.env` bleibt als einmalige Vorbereitung, danach ist der Start ein Befehl.

Voraussetzung: Node.js 22.12 oder neuer und Python 3.11 oder neuer. Jede Version ab 3.11 geht, zum Beispiel `python3.12` statt `python3.11` (geprüft sind 3.11 und 3.14), aber kein Python von `uv` (Blocker 4). Liegt von einem früheren Versuch noch ein altes `src/voice/.venv` da, vorher `rm -rf src/voice/.venv` ausführen.

```bash
cp .env.example .env
```

In `.env` den Wert `LLM_API_KEY` eintragen, dann:

```bash
HF_HUB_DISABLE_XET=1 python3.11 src/voice/run.py --core core:answer
```

Warten, bis `Running on http://127.0.0.1:8765` erscheint (beim ersten Mal 1 bis 5 Minuten). Dann die Adresse öffnen und weiter unten auf der Seite «Lokaler Sprachserver» wählen. Dieser letzte Schritt entfällt, sobald PR 35 gemergt ist.
