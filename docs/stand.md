# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 14:30

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

`main` steht bei `0da6ecb`. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

## Offene Pull Requests

| PR | Inhalt | Von | Prüfung «Feste Regeln» | Stand |
| --- | --- | --- | --- | --- |
| 10 | Diese Datei, `docs/stand.md` | Sheyla | – | Wartet auf Sheylas Merge-Entscheid. |
| 9 | Auslegeordnung an Struktur, CSCS-Endpunkt und Korpus 0.6 angleichen (`docs/auslegeordnung.md`) | Sheyla | – | Diff geprüft. Der Gesprächsverlauf steht neu bei Josip (`src/api`), wie in struktur.md. Wartet auf Sheylas Merge-Entscheid. |
| 8 | Lizenzen der Modelle und Komponenten (`technical_report.md`) | Sheyla | grün | Mergebar. Diff geprüft, nur die Lizenztabelle und die Referenzen. Wartet auf Sheylas Merge-Entscheid. |
| 7 | Testlauf V1–V6 mit Attrappe für `answer()` (`src/eval`, `docs/testlauf.md`) | Sheyla | grün | Mergebar, 1 Commit vor `main`, 0 dahinter. Wartet auf Sheylas Merge-Entscheid. |
| 6 | Sprachfrontend: Aufnahme, Audioantwort, Quellenanzeige (`src/voice`, `src/web`) | Josip | grün | Mergebar. Review läuft in eigener Session. |

Gemergt: PR 1 (Struktur, `contracts.py`), PR 2 (Prüfungen), PR 3 (Base-URL), PR 4 (Korpus de/fr/it 0.6), PR 5 (Report-Gerüst).

## Laufende Sessions

| Session | Aufgabe | Zustand |
| --- | --- | --- |
| Steuerung CSS-Voicebot | Aufgaben schneiden, PRs prüfen, diesen Stand führen | läuft |
| Review von Josips PR | PR 6 prüfen | arbeitet |
| Testlauf Voicebot Eval | PR 7 | fertig, wartet |
| Quellenkorpus fertigstellen | PR 4 | gemergt, kann archiviert werden |
| Lizenzen im Report prüfen (Subsession) | PR 8 | fertig, wartet auf Merge |
| Auslegeordnung bereinigen (Subsession) | `docs/auslegeordnung.md` an Struktur, CSCS-Endpunkt und Korpus 0.6 angleichen | PR 9, wartet auf Merge |

## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Ergebnis | Hängt ab von | Stand |
| --- | --- | --- | --- | --- |
| 1 | Testlauf sichern | PR 7 gemergt | Sheylas Entscheid | bereit |
| 2 | Testlauf auf `core.answer` umstellen, echte Zahlen | PR, `docs/testlauf.md` ohne Attrappen-Hinweis | `src/core` von Andrea auf `main` | blockiert |
| 3 | Lizenzen prüfen: Apertus v1.5 (70B, 8B), Piper-Engine, Whisper | PR 8 | Sheylas Merge-Entscheid | PR offen. Zwei Versions-TODO bleiben (faster-whisper/whisper.cpp, Thorsten-Stimme); nach Merge von PR 6 eintragen. |
| 4 | `docs/auslegeordnung.md` bereinigen: Gateway heisst CSCS, nicht Keera; erledigte Punkte in Abschnitt 13 streichen | PR 9 | Sheylas Merge-Entscheid | PR offen |
| 5 | Übrige TODO in `technical_report.md` abbauen (25 Stück) | PRs | Aufgaben 2 und 3, PR 6, `src/core`, `src/api` | offen |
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
- **Josip, `src/api`:** noch kein PR. Der Start mit einem Befehl (struktur.md, Regel 8) hängt daran.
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
