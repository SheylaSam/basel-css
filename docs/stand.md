# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 16:15

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

Diese Datei ist eine Momentaufnahme und veraltet schnell. Massgebend sind `git log origin/main`, `gh pr list --repo SheylaSam/basel-css` und `gh issue list --repo SheylaSam/basel-css`. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

## Wo wir stehen

- `answer()` aus `src/core` (PR 14), der Testlauf dagegen (PR 17), das Sprachfrontend (PR 6) und der Korpus 0.7 mit 31 Abschnitten (PR 19) sind auf `main`.
- **Echter Testlauf auf `main`, 4.12.2026 um 16:07:** 25 von 25 Fällen bestehen alle automatischen Prüfungen, Antwortzeit Median 1,1 s, Maximum 8,8 s. Details in [testlauf.md](testlauf.md). V1 ist darin offen (keine Transkripte in `data/*.txt`), V2 wird von Hand beurteilt.
- **Versteckte Fragen:** Von 15 zusätzlichen Fällen (F16 bis F30, PR 23) fallen fünf gegen `src/core` durch, zwei davon mit falscher Auskunft samt Quellenangabe. Siehe Issue 25.
- **Spracherkennung:** Whisper `small` (heutiger Standard) liefert nur in 4 von 10 Aufnahmen alle Fachbegriffe und Zahlen, `large-v3` in 10 von 10. Details in `v1-messung.md` (PR 24) und Issue 12.

## Offene Pull Requests und Issues

| Nr | Inhalt | Von | Wartet auf |
| --- | --- | --- | --- |
| PR 24 | V1-Messung der Spracherkennung (`src/eval/v1_messen.py`, `docs/v1-messung.md`) | Sheyla | Review |
| PR 23 | Testfälle F16 bis F30 für versteckte Fragen | Sheyla | Review. Nach dem Merge wird der Testlauf rot, bis Issue 25 gelöst ist. |
| PR 22 | Report und Auslegeordnung auf Korpus 0.7 | Sheyla | Review |
| PR 21 | `src/core`: Rechnungsbetrag aus dem Text, wenn der Router ihn übersieht | Andrea | Review |
| PR 15 | Befunde aus dem Review von PR 6 beheben (`src/voice`, `src/web`) | Josip | Review-Befunde offen |
| Issue 25 | `src/core`: falsche Antworten bei Medikamenten, Spitalbeitrag und Fristen; vermutlich filtert `quellen.fuer_themen` die nötigen Abschnitte aus dem Prompt | an Andrea | Andrea |
| Issue 12 | Sprachfrontend: Review-Befunde aus PR 6 und Entscheid über das Whisper-Modell (V1-Zahlen als Kommentar) | an Josip | Josip |

Wir mergen nicht selbst.

Gemergt: PR 1 bis 11, 13, 14 und 16 bis 20.

## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Hängt ab von | Stand |
| --- | --- | --- | --- |
| 1 | Testlauf nach dem Merge von PR 23 neu fahren und `docs/testlauf.md` neu erzeugen | PR 23, Issue 25 | offen |
| 2 | Report mit Messwerten füllen: Kernresultat, Spracherkennung, bekannte Fehlermodi, Reproduzierbarkeit (19 TODO) | PR 22 | offen |
| 3 | Ende-zu-Ende-Lauf: zehn Aufnahmen durch Erkennung und `answer()`, füllt V1 im Testlauf | Entscheid in Issue 12 hilft, blockiert nicht | offen |
| 4 | Pitch-Deck, max. 10 Folien, PDF | Aufgabe 1 | Samstag |
| 5 | Demo-Video, max. 2 Minuten, Link im Report | lauffähiger Bot | Samstag |
| 6 | `404SleepNotFound_Report.pdf` im Repo-Root, max. 6 Seiten | Aufgabe 2 | Samstag |
| 7 | Repo öffentlich stellen | Sheylas Entscheid | vor der Abgabe |

## Entscheide, die offen sind

| Frage | Wer entscheidet |
| --- | --- |
| Ganzer Korpus im Antwort-Prompt statt Themenfilter (Issue 25) | Andrea, Entscheid war zu dritt gefällt |
| Standardmodell der Spracherkennung und Gerät (Issue 12) | Josip |
| GPL-Teile (`piper-tts`, FFmpeg in PyAV) in einem Repo unter Apache-2.0 | alle drei |
| HTTP-Server liegt in `src/voice`, laut struktur.md gehört er nach `src/api` | alle drei |
| Zielarchitektur «Sovereign Swiss cloud» mit Weg zu On-Premise bestätigen | alle drei |
| Projektname für den Titel des Reports | alle drei |
| Zeitpunkt, an dem das Repo öffentlich wird | Sheyla |

## Messwerte, auf die sich andere Dokumente stützen

- **Apertus-Probe** ([apertus-probe.md](apertus-probe.md)): Der ganze Korpus braucht rund 4'000 von 262'144 Tokens. Mit erzwungenem JSON-Schema 90 von 90 gültige Antworten, keine erfundene Quellen-ID in 100 Aufrufen. Das 8B-Modell trifft die Verhaltensweise nur in 21 von 30 Aufrufen.
- **Lizenzen:** Apertus v1.5 Apache-2.0 plus Acceptable Use Policy; Piper-Engine GPL-3.0-or-later; Stimme `de_DE-thorsten` nur in der Variante `medium` CC0; `d41k4n/piper-swissdial` CC-BY-NC-4.0.

## Bekannte Stolpersteine

- `python .github/scripts/pruefen.py` braucht Python 3.11 oder neuer (`NotRequired`). Unter 3.10 meldet es «Schnittstellen: FEHLER».
- Der Hauptordner bleibt auf seinem Branch. Jede Session arbeitet in einem eigenen Worktree.
- `gh pr create` und `gh pr merge` immer mit `--repo SheylaSam/basel-css`.
- Der echte Testlauf braucht `LLM_NAME`, `LLM_BASE_URL` und `LLM_API_KEY`. Fällt der Endpunkt aus, liefert `answer()` gültige Übergaben, und der Bericht sieht schlechter aus, als der Bot ist.
