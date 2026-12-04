# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 15:45

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

Diese Datei ist eine Momentaufnahme; massgebend sind `git log origin/main` und `gh pr list --repo SheylaSam/basel-css`. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

## Offene Pull Requests

| PR | Inhalt | Von | Stand |
| --- | --- | --- | --- |
| 18 | Report: Sprachausgabe ist beim normalen Start aktiv (`technical_report.md`), Nachtrag zum Review von PR 13 | Sheyla | offen |
| 17 | Testlauf gegen echtes `answer()` aus `src/core` (`src/eval`) | Sheyla | Review da, drei optionale Hinweise offen |
| 16 | Apertus-Probe mit ganzem Korpus im Prompt (`src/eval/probe_apertus.py`, `docs/apertus-probe.md`) | Sheyla | Review da, beide Hinweise eingearbeitet |
| 15 | Befunde aus dem Review von PR 6 beheben (`src/voice`, `src/web`), gehört zu Issue 12 | Josip | Prüfung grün, Review-Befunde offen |
| 14 | `answer()` mit harten Regeln, Router, Rechnung, Quellenprüfung und Zahlenwächter (`src/core`) | Andrea | Prüfung grün, Review-Befunde offen. Messwerte aus `src/eval` stehen als Kommentar am PR. |
| 11 | Nachführung dieser Datei | Sheyla | Review da, Befunde eingearbeitet |

Wir mergen nicht selbst.

Gemergt: PR 1 (Struktur, `contracts.py`), PR 2 (Prüfungen), PR 3 (Base-URL), PR 4 (Korpus de/fr/it 0.6), PR 5 (Report-Gerüst), PR 6 (Sprachfrontend, Josip), PR 7 (Testlauf mit Attrappe), PR 8 (Lizenzen im Report), PR 9 (Auslegeordnung), PR 10 (Stand), PR 13 (Bibliotheken und Lizenzen des Sprachfrontends im Report).

In Arbeit, noch ohne PR: Korpus 0.7 mit Abschnitt K03 (Sanitätsnotruf 144, damit die Nummer nicht im Code von `src/core` steht); Testfälle F11 bis F15 zu Zahlenschreibweisen («1.000», «1000», Zahlwörter, «1 000»); V1-Messung der Whisper-Modelle.

## Offene Befunde aus dem Review von PR 6 (Josip)

Der Review steht als Kommentar am PR. Vor der Demo zu beheben:

1. Antwortsprache steht standardmässig auf `de`; eine französische Frage geht mit `sprache="de"` an `answer`.
2. Jeder Fehler beendet das ganze Gespräch, der Verlauf geht verloren.
3. Zweimal unterbrechen während der Erkennung führt zu «Sprachserver ist ausgelastet».
4. Abgebrochene Verbindungen belegen Sitzungen, nach 8 Fällen lehnt der Server ab.

Zu dritt zu klären: `piper-tts` (GPL-3.0-or-later) wird in den Prozess geladen, das Repo steht unter Apache-2.0. Der HTTP-Server mit den Sitzungen liegt in `src/voice`, laut struktur.md gehört er nach `src/api`.

## Laufende Sessions

| Session | Aufgabe | Zustand |
| --- | --- | --- |
| Steuerung CSS-Voicebot | Aufgaben schneiden, PRs prüfen, diesen Stand führen | läuft |
| V1 messen: Whisper-Modelle vergleichen | Whisper `small` gegen Schweizerdeutsch-Modell auf den zehn Aufnahmen | arbeitet |
| Notrufnummer 144 im Korpus | Abschnitt K03 in drei Sprachen | fertig, Diff geprüft, noch nicht committet |
| Testfälle für Zahlenschreibweisen | F11 bis F15 in `src/eval/eigene_fragen.json` | fertig, Diff geprüft, noch nicht committet |
| Testlauf scharf machen, Apertus-Probe, Report-Nachtrag | PR 17, PR 16, PR 18 | fertig, betreuen ihre PRs |

Dazu laufen Review-Sitzungen auf Andreas Laptop zu den offenen PRs.

## Probelauf: Testlauf gegen `answer()` aus PR 14

Gelaufen am 4.12.2026 um 15:07 in einem Wegwerf-Worktree (Branch von PR 14 plus neuer Testlauf), nicht auf `main`. Die Zahlen sind vorläufig und gehören noch in keinen Report.

- Automatische Prüfungen: Verhalten 20 von 20, Betrag 7 von 7, V3 Quelle 20 von 20, V4 3 von 3, V5 2 von 2, V6 6 von 6.
- Antwortzeit: Median 7,3 s, Maximum 53,2 s. Rechenfälle und harte Regeln brauchen 0 bis 2 s, frei formulierte Antworten 12 bis 53 s. Gleichzeitig lief die Apertus-Probe am selben Endpunkt; die Zeiten müssen einzeln nachgemessen werden.
- V1 ist offen (Transkripte fehlen), V2 ist von Hand zu beurteilen. Aufgefallen: Fall 5 ist unklar formuliert, Fall 7 kommt einer Empfehlung nahe.

## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Ergebnis | Hängt ab von | Stand |
| --- | --- | --- | --- | --- |
| 1 | Testlauf sichern | PR 7 | – | erledigt |
| 2 | Testlauf auf `core.answer` umstellen, echte Zahlen | PR, `docs/testlauf.md` ohne Attrappen-Hinweis | Merge von PR 14 und PR 17 | Umbau in PR 17; echter Lauf für `docs/testlauf.md` nach dem Merge von PR 14 und PR 17 |
| 3 | Lizenzen prüfen: Apertus v1.5 (70B, 8B), Piper-Engine, Whisper | PR 8 | – | erledigt |
| 4 | `docs/auslegeordnung.md` bereinigen | PR 9 | – | erledigt |
| 5 | Übrige TODO in `technical_report.md` abbauen | PRs | Aufgabe 2, `src/core`, `src/api` | offen. Bibliotheken und Lizenzen von `src/voice` und `src/web` stehen auf `main`; `src/core` braucht laut PR 14 nur die Standardbibliothek. |
| 6 | Pitch-Deck, max. 10 Folien, PDF | Datei | Testlauf-Zahlen für die Resultat-Folie | offen |
| 7 | Demo-Video, max. 2 Minuten, Link im Report | Link | lauffähiger Bot | offen |
| 8 | `404SleepNotFound_Report.pdf` im Repo-Root, max. 6 Seiten | PR | Aufgabe 5 | offen |
| 9 | Repo öffentlich stellen | – | Sheylas Entscheid | vor der Abgabe |

## Entscheide, die offen sind

| Frage | Wer entscheidet |
| --- | --- |
| Zielarchitektur «Sovereign Swiss cloud» mit Weg zu On-Premise bestätigen | alle drei |
| Projektname für den Titel des Reports | alle drei |
| Zeitpunkt, an dem das Repo öffentlich wird | Sheyla |

## Abhängigkeiten von Andrea und Josip

- **Andrea, `src/core`:** PR 14 offen, noch nicht auf `main`. Ohne Merge keine gültigen Testlauf-Zahlen, keine Resultat-Folie und kein Video.
- **Josip, `src/api`:** noch leer; der Server liegt vorerst in `src/voice`. Issue 12 (Review-Befunde und Whisper-Standardmodell), PR 15 behebt die Befunde.
- **Josip, `data/*.txt`:** Transkripte fehlen noch, V1 steht im Testlauf auf «offen».

## Befunde aus der Lizenzprüfung

- Apertus v1.5: Apache-2.0, dazu eine Acceptable Use Policy v1.5.
- Piper-Engine (`OHF-Voice/piper1-gpl`): GPL-3.0-or-later. Offen und selbst betreibbar, aber Copyleft; gehört im Report unter Limitationen.
- Stimme `de_DE-thorsten`: nur die Variante `medium` ist CC0. PR 6 verwendet `de_DE-thorsten-medium`.
- `d41k4n/piper-swissdial`: CC-BY-NC-4.0, nicht kommerziell nutzbar.

## Bekannte Stolpersteine

- `python .github/scripts/pruefen.py` meldet lokal «Schnittstellen: FEHLER», wenn Python 3.10 aktiv ist (`NotRequired` gibt es erst ab 3.11). Auf GitHub läuft die Prüfung grün. Lokal Python 3.11 oder neuer verwenden.
- Der Hauptordner bleibt auf seinem Branch. Jede Session arbeitet in einem eigenen Worktree.
- `gh pr create` und `gh pr merge` immer mit `--repo SheylaSam/basel-css`.
