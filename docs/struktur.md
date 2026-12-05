# Grundstruktur – verbindlich

Team 404 Sleep Not Found · gilt ab 4.12.2026

Dieses Dokument legt fest, wo was liegt und wie die Teile miteinander reden. Es ist bewusst kurz. Alles hier ändert sich **nur nach Diskussion zu dritt**, siehe Abschnitt 5. Der Rest des Repos ist frei.

Bei Widerspruch zu `docs/auslegeordnung.md` gilt für Ordner und Schnittstellen dieses Dokument.

## 1. Ordner

```
basel-css/
├── README.md                 Vorlage des Hackathons, Layout nicht ändern
├── technical_report.md       Vorlage, wird ausgefüllt             (Sheyla)
├── challenge_description.md  Vorlage, nicht ändern
├── .env.example              Vorlage für die Umgebungsvariablen
├── data/                     Daten von CSS; nur data/*.txt wird gefüllt (Josip).
│                             data/css_training_dataset_v1 nur lokal (Quelltexte, .gitignore, src/training/DATENSATZ.md)
├── datasets/                 Dialekt-Lexikon aus Idiotikon und SDS (CC BY-SA 4.0); nur lokal
│                             genutzt, nicht Teil des laufenden Systems. Abgeleitete und rohe Daten sind
│                             gitignored und werden nie committet oder mitgeliefert
├── scripts/                  Import-, Build- und Prüfskripte für datasets/dialect_lexicon
├── docs/                     Auslegeordnung, Struktur, Testlauf, Diagramme
└── src/
    ├── contracts.py          Schnittstellen. Verbindlich.          (alle drei)
    ├── voice/                Spracherkennung und Sprachausgabe      (Josip)
    ├── web/                  React-Oberfläche                       (Josip)
    ├── api/                  HTTP-Server, hält die Sitzungen        (Josip)
    ├── core/                 Regeln, Router, Rechnung, Apertus      (Andrea)
    ├── knowledge/            Quellenkorpus und Laden                (Sheyla)
    ├── eval/                 Testfälle und Testlauf                 (Sheyla)
    └── training/             Erzeugung des Trainingsdatensatzes (css_dataset.py)
```

- Jede Person schreibt nur in ihre eigenen Ordner. Wer in einem fremden Ordner etwas braucht, fragt oder öffnet ein Issue.
- Die Dateien der Hackathon-Vorlage im Repo-Root werden nicht umbenannt oder verschoben. Das ist eine Abgabe-Bedingung.
- Python-Pakete liegen direkt unter `src/`. Importiert wird mit `src/` im Suchpfad: `from core import answer`, `from contracts import Antwort`.

## 2. Schnittstellen

Die genauen Typen stehen in [`src/contracts.py`](../src/contracts.py). Diese Datei ist die Wahrheit, die folgende Übersicht nur die Lesehilfe.

| Funktion | Ort | Signatur |
| --- | --- | --- |
| `transcribe` | `src/voice` | `transcribe(audio_pfad) -> { text, sprache }` |
| `answer` | `src/core` | `answer(text, verlauf, sprache=None, dialekt=None) -> { typ, text, quellen, ... }` |
| `lade_quellen` | `src/knowledge` | `lade_quellen(sprache="de") -> [Quelle]` |

Festlegungen:

- **`typ`** ist genau einer von: `antwort`, `rueckfrage`, `keine_empfehlung`, `uebergabe`, `medizin`.
- **Keine verlässliche Quelle** führt zu `uebergabe` mit nächstem Schritt, nie zu einer erfundenen `antwort`.
- **`quellen`** enthält IDs aus dem Korpus. Bei `antwort` ist mindestens eine Pflicht.
- **`text`** ist in der Sprache der Frage, bei Dialekt-Audio auf Hochdeutsch. Dialekt steht zusätzlich in `text_dialekt`.
- **`verlauf`** ist eine Liste von `{ rolle: "nutzer" | "bot", text }`, ohne die aktuelle Frage.
- **`answer` hält keinen Zustand.** Der Verlauf pro Sitzung liegt bei `src/api`, nur im Arbeitsspeicher.
- **`transcribe`** gibt Hochdeutsch zurück, auch bei Dialekt, und dazu die erkannte Sprache (`de`, `fr`, `it`).

## 3. Korpus

- Eine Datei pro Sprache: `src/knowledge/quellen.de.json`, später `quellen.fr.json` und `quellen.it.json`.
- Aufbau: `{ "meta": {...}, "quellen": [Quelle, ...] }`. Felder siehe `Quelle` in `src/contracts.py`.
- IDs sind stabil und werden nie neu vergeben: `Q..` Gesetz, `E..` Erklärung, `K..` Kontakt, `B..` Beispiel. Dieselbe ID bezeichnet in allen Sprachen denselben Abschnitt.
- Telefonnummern und Kontaktwege stehen nur im Korpus, nie in einem Prompt oder im Code.

## 4. Feste Regeln

Diese Regeln prüft auch der Review auf dem zweiten Laptop.

1. **Modelle zur Laufzeit:** nur Apertus und Modelle mit öffentlich herunterladbaren Gewichten. Keine geschlossenen Modelle, keine proprietären KI-Schnittstellen.
2. **Umgebungsvariablen:** genau `LLM_NAME`, `LLM_BASE_URL`, `LLM_API_KEY`, gelesen aus `.env`. Keine Schlüssel im Code oder in Commits.
3. **Rechnen** macht Code in `src/core`, nie das Modell.
4. **Persönliche Angaben** wie Versichertennummern werden abgefangen, bevor Text ans Modell geht. Nichts davon wird gespeichert oder geloggt.
5. **Keine Empfehlung, kein medizinischer Rat, nichts Erfundenes.** Jede Grenze bekommt eine hilfreiche Alternative.
6. **Speichern:** Gesprächsverläufe nur im Arbeitsspeicher. Keine Datenbank, keine Logs mit Gesprächsinhalt.
7. **Abhängigkeiten:** jede neue Bibliothek und jedes neue Modell wird mit Lizenz in `technical_report.md` nachgetragen.
8. **Start:** das ganze Projekt startet mit einem Befehl, auf Mac und Linux.

## 5. Wie dieses Dokument geändert wird

Geschützt sind: `docs/struktur.md`, `src/contracts.py`, die Ordner aus Abschnitt 1 und die IDs im Korpus.

1. Wer etwas ändern will, sagt es zuerst im Team-Chat oder am Tisch, mit einem Satz zum Grund.
2. Die Änderung kommt als eigener Pull Request, der nur diese Änderung enthält. Titel beginnt mit `struktur:`.
3. Gemergt wird erst, wenn **alle drei** zugestimmt haben. Der automatische Review ersetzt das nicht.
4. Im selben Pull Request passt die ändernde Person alle Stellen an, die davon betroffen sind, oder sagt, wer es übernimmt.

Neue optionale Felder in `Antwort` oder `Quelle` brauchen nur die Zustimmung der Person, die sie ausliest. Pflichtfelder, Namen, Typen und die fünf Werte von `typ` brauchen alle drei.

## 6. Was frei ist

Alles innerhalb des eigenen Ordners: Dateinamen, Hilfsfunktionen, Prompts, Tests, Bibliotheken (mit Nachtrag der Lizenz). Dafür reicht ein normaler Pull Request gegen `main`.

## 7. Arbeitsweise

- Ein Branch pro Aufgabe, Pull Request gegen `main`. `main` bleibt lauffähig.
- Vor jedem Arbeitsschritt `git pull`.
- Kleine Pull Requests. Der Review auf dem zweiten Laptop kommentiert, blockiert aber nicht: gemergt wird, sobald er da ist oder zehn Minuten um sind.
- Fehler, die jemand anderem gehören, und offene Fragen an CSS kommen als Issue.
