# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 15:00

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

`main` steht bei `e7947b2`. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

## Offene Pull Requests

Keine.

Gemergt: PR 1 (Struktur, `contracts.py`), PR 2 (Prüfungen), PR 3 (Base-URL), PR 4 (Korpus de/fr/it 0.6), PR 5 (Report-Gerüst), PR 6 (Sprachfrontend, Josip), PR 7 (Testlauf mit Attrappe), PR 8 (Lizenzen im Report), PR 9 (Auslegeordnung), PR 10 (diese Datei).

## Offene Befunde aus dem Review von PR 6 (Josip)

Der Review steht als Kommentar am PR. Vor der Demo zu beheben:

1. Antwortsprache steht standardmässig auf `de`; eine französische Frage geht mit `sprache="de"` an `answer`.
2. Jeder Fehler beendet das ganze Gespräch, der Verlauf geht verloren.
3. Zweimal unterbrechen während der Erkennung führt zu «Sprachserver ist ausgelastet».
4. Abgebrochene Verbindungen belegen Sitzungen, nach 8 Fällen lehnt der Server ab.

Zu dritt zu klären: `piper-tts` (GPL-3.0-or-later) wird in den Prozess geladen, das Repo steht unter Apache-2.0. Der HTTP-Server mit den Sitzungen liegt in `src/voice`, laut struktur.md gehört er nach `src/api`.

## Laufende Sessions

Nur die Steuer-Session. Alle anderen Sessions sind fertig, ihre PRs gemergt; sie können archiviert werden.

## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Ergebnis | Hängt ab von | Stand |
| --- | --- | --- | --- | --- |
| 1 | Testlauf sichern | PR 7 | – | erledigt |
| 2 | Testlauf auf `core.answer` umstellen, echte Zahlen | PR, `docs/testlauf.md` ohne Attrappen-Hinweis | `src/core` von Andrea auf `main` | blockiert |
| 3 | Lizenzen prüfen: Apertus v1.5 (70B, 8B), Piper-Engine, Whisper | PR 8 | – | erledigt |
| 4 | `docs/auslegeordnung.md` bereinigen | PR 9 | – | erledigt |
| 5 | Übrige TODO in `technical_report.md` abbauen | PRs | Aufgabe 2, `src/core`, `src/api` | offen. Sofort machbar: Bibliotheken, Versionen und Lizenzen aus `src/voice` und `src/web` nachtragen (struktur.md, Regel 7). |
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

- **Andrea, `src/core`:** noch kein PR. Ohne `answer()` gibt es keine echten Testlauf-Zahlen, keine Resultat-Folie und kein Video.
- **Josip, `src/api`:** noch leer; der Server liegt vorerst in `src/voice`. Der Start mit einem Befehl (struktur.md, Regel 8) hängt daran.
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
