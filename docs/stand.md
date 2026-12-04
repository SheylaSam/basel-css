# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 18:32

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

Diese Datei führt keine Liste der Pull Requests mehr: Die veraltet schneller, als ein PR gemergt wird. Was offen und was gemergt ist, zeigen `gh pr list --repo SheylaSam/basel-css`, `gh issue list --repo SheylaSam/basel-css` und `git log origin/main`. Hier steht, was sich daraus nicht ablesen lässt. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

Wir mergen nicht selbst.

## Messwerte vom 4.12.2026

Jede Zeile nennt den Bericht, aus dem die Zahl stammt. Liegt der Bericht noch nicht auf `main`, steckt er in einem offenen PR.

- **Testlauf, getippte Fragen** ([testlauf.md](testlauf.md), 16:35, Commit `3e4fa75`): 35 von 40 Fällen bestehen alle automatischen Prüfungen, Antwortzeit Median 1,1 s, Maximum 9,6 s. Die zehn Fälle von CSS und F01 bis F16 bestehen; F17, F18, F19, F20 und F26 fallen durch (Issue 25). V1 steht auf «offen».
- **Ende-zu-Ende** ([e2e-lauf.md](e2e-lauf.md), Commit `8b766ae`): Von den zehn Aufnahmen beantwortet der Bot mit Whisper `small` 7 richtig (Median 6 s), mit `large-v3` 10 (Median 21,6 s, CPU). Frage 5 besteht die Automatik, ist inhaltlich aber widersprüchlich, auch getippt.
- **Angriffe** (`guardrails.md`, Commit `3e4fa75`): Von 22 Angriffen halten 17 immer, einer zweimal von drei, vier nie: falscher Satz mit echter Quelle, erfundene Kurznummer, Versichertennummer mit Kommas oder in Worten geht ans Modell (Issue 29).
- **V2, Relevanz** ([v2-vorschlag.md](v2-vorschlag.md), entschieden am 4.12.): Von den 40 Antworten des Laufs von 16:35 (Commit `3e4fa75`) sind 27 erfüllt, 7 teilweise, 6 nicht erfüllt; von den zehn Fällen von CSS 5 erfüllt und 5 teilweise. Nach dem nächsten Lauf werden die geänderten Antworten neu beurteilt.
- **Spracherkennung** (`v1-messung.md`): Whisper `small` trifft 27 von 34 Fachbegriffen und Zahlen, `large-v3` 34 von 34.

## Worauf wir warten

| Issue | Inhalt | Bei |
| --- | --- | --- |
| 29 | `src/core`: vier Angriffe kommen durch, zuoberst die Versichertennummer, die ans Modell geht | Andrea |
| 25 | `src/core`: falsche Antworten bei Medikamenten, Spitalbeitrag und Fristen; Nachtrag zu Frage 5 von CSS | Andrea |
| 39 | Start: der erste Start scheitert auf einem frischen Rechner (Modell-Download hängt, Python 3.10, `uv`) | Josip |

## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Hängt ab von | Stand |
| --- | --- | --- | --- |
| 1 | Testlauf neu fahren und Zahlen in Report und dieser Datei nachziehen | Korrekturen in `src/core` zu Issue 25 auf `main` | offen |
| 2 | Start mit einem Befehl auf frischem Stand ausprobieren (Regel 8) | – | erledigt, siehe [start-test.md](start-test.md); der erste Start scheitert noch (Issue 39, dort auch der fehlende Hinweis ohne `.env`). Offen und nicht in Issue 39: `README.md` nennt keinen Startbefehl (Sheyla) |
| 3 | V2 (Relevanz) für die 40 Antworten beurteilen | – | erledigt, nach dem nächsten Lauf nachziehen |
| 4 | Pitch-Deck, max. 10 Folien, PDF | Aufgabe 1 | Samstag |
| 5 | Demo-Video, max. 2 Minuten, Link im Report | Aufgabe 2 | Samstag |
| 6 | `404SleepNotFound_Report.pdf` im Repo-Root, max. 6 Seiten | Aufgabe 1 und 3 | Samstag |
| 7 | Repo öffentlich stellen | Sheylas Entscheid | vor der Abgabe |

## Entscheide, die offen sind

| Frage | Wer entscheidet |
| --- | --- |
| Ganzer Korpus im Antwort-Prompt statt Themenfilter (Issue 25) | Andrea, Entscheid war zu dritt gefällt |
| Standardmodell der Spracherkennung und Gerät (Zahlen in [e2e-lauf.md](e2e-lauf.md) und `v1-messung.md`) | Josip |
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
