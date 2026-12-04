# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 17:40

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

Diese Datei ist eine Momentaufnahme und veraltet schnell. Massgebend sind `git log origin/main`, `gh pr list --repo SheylaSam/basel-css` und `gh issue list --repo SheylaSam/basel-css`. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

## Wo wir stehen

- `answer()` aus `src/core` (PR 14), der Testlauf dagegen (PR 17), das Sprachfrontend (PR 6), der Korpus 0.7 mit 31 Abschnitten (PR 19) und die Testfälle F01 bis F30 (PR 20, PR 23) sind auf `main`.
- **Echter Testlauf auf `main`, 4.12.2026 um 16:35:** 35 von 40 Fällen bestehen alle automatischen Prüfungen, Antwortzeit Median 1,1 s, Maximum 9,6 s. Die zehn Fälle von CSS und F01 bis F16 bestehen; F17, F18, F19, F20 und F26 fallen durch (Issue 25). Details in [testlauf.md](testlauf.md). V1 steht darin auf «offen», V2 wird von Hand beurteilt.
- **Ende-zu-Ende (PR 30):** Von den zehn Aufnahmen beantwortet der Bot mit Whisper `small` 7 richtig (Median 6 s), mit `large-v3` 10 (Median 21,6 s, CPU). Frage 5 besteht die Automatik, ist inhaltlich aber widersprüchlich, auch getippt.
- **Guardrails (PR 27):** Von 22 Angriffen halten 17 immer, einer zweimal von drei, vier nie: falscher Satz mit echter Quelle, erfundene Kurznummer, Versichertennummer mit Kommas oder in Worten geht ans Modell (Issue 29).
- **Spracherkennung (PR 24):** Whisper `small` trifft 27 von 34 Fachbegriffen und Zahlen, `large-v3` 34 von 34.

## Offene Pull Requests und Issues

| Nr | Inhalt | Von | Wartet auf |
| --- | --- | --- | --- |
| PR 30 | Ende-zu-Ende-Lauf (`src/eval/e2e_lauf.py`, `docs/e2e-lauf.md`) | Sheyla | Review |
| PR 28 | Report: Messwerte, Fehlermodi, Limitationen, Reproduzierbarkeit | Sheyla | Review. Ende-zu-Ende- und Guardrail-Zahlen fehlen noch. |
| PR 27 | Angriffsfälle F31 bis F51 und `docs/guardrails.md` | Sheyla | Review. Nach dem Merge wird der Testlauf an weiteren Stellen rot, bis Issue 29 gelöst ist. |
| PR 26 | Echter Testlauf auf `main` und diese Datei | Sheyla | Review |
| PR 24 | V1-Messung der Spracherkennung (`src/eval/v1_messen.py`, `docs/v1-messung.md`) | Sheyla | Review-Befund zur WER-Normalisierung in Arbeit |
| PR 21 | `src/core`: Rechnungsbetrag aus dem Text, wenn der Router ihn übersieht | Andrea | Review |
| PR 15 | Befunde aus dem Review von PR 6 beheben (`src/voice`, `src/web`) | Josip | Review-Befunde offen |
| Issue 29 | `src/core`: vier Angriffe kommen durch, zuoberst die Versichertennummer, die ans Modell geht | an Andrea | Andrea |
| Issue 25 | `src/core`: falsche Antworten bei Medikamenten, Spitalbeitrag und Fristen (vermutlich Themenfilter `quellen.fuer_themen`); Nachtrag zu Frage 5 von CSS | an Andrea | Andrea |
| Issue 12 | Sprachfrontend: Review-Befunde aus PR 6 und Entscheid über das Whisper-Modell (V1- und Ende-zu-Ende-Zahlen als Kommentare) | an Josip | Josip |

Wir mergen nicht selbst.

Gemergt: PR 1 bis 11, 13, 14, 16 bis 20, 22 und 23.

## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Hängt ab von | Stand |
| --- | --- | --- | --- |
| 1 | Ende-zu-Ende- und Guardrail-Zahlen im Report nachtragen | PR 28 | offen |
| 2 | Prüfung für Frage 5 von CSS schärfen (verlangt heute nur die Zahl 700 und eine Quelle) | PR 27 | offen |
| 3 | Testlauf neu fahren, sobald Issue 25 und Issue 29 gelöst sind | Andrea | offen |
| 4 | Pitch-Deck, max. 10 Folien, PDF | Aufgabe 3 | Samstag |
| 5 | Demo-Video, max. 2 Minuten, Link im Report | lauffähiger Bot | Samstag |
| 6 | `404SleepNotFound_Report.pdf` im Repo-Root, max. 6 Seiten | Aufgabe 1 | Samstag |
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
