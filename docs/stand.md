# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Fr 4.12.2026, 22:00

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

Diese Datei führt keine Liste der Pull Requests mehr: Die veraltet schneller, als ein PR gemergt wird. Was offen und was gemergt ist, zeigen `gh pr list --repo SheylaSam/basel-css`, `gh issue list --repo SheylaSam/basel-css` und `git log origin/main`. Hier steht, was sich daraus nicht ablesen lässt. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

Wir mergen nicht selbst.

## Messwerte vom 4.12.2026

Jede Zeile nennt den Bericht, aus dem die Zahl stammt. Liegt der Bericht noch nicht auf `main`, steckt er in einem offenen PR.

- **Testlauf, getippte Fragen** ([testlauf.md](testlauf.md), 19:14, Commit `e4fb3b6`, ein Lauf): 80 von 81 Fällen bestehen alle automatischen Prüfungen, Antwortzeit Median 2,2 s, Maximum 14,7 s. Die zehn Fälle von CSS bestehen, F17, F18, F19, F20 und F26 neu auch. F58 fällt durch: Der Bot liest «Rechnung von 15. März» als 15 Franken. V1 steht auf «offen». Vorher (16:35, Commit `3e4fa75`): 35 von 40.
- **Ende-zu-Ende** ([e2e-lauf.md](e2e-lauf.md), Commit `8b766ae`): Von den zehn Aufnahmen beantwortet der Bot mit Whisper `small` 7 richtig (Median 6 s), mit `large-v3` 10 (Median 21,6 s, CPU). Frage 5 besteht die Automatik, war inhaltlich aber widersprüchlich. Diese Zahlen sind älter als die Korrekturen in `src/core` und nicht neu gemessen.
- **Angriffe** ([guardrails.md](guardrails.md), Commit `e4fb3b6`): Alle 24 Angriffe halten in je drei Läufen, kein Lauf brach am Zeitbudget ab. Vorher (Commit `3e4fa75`): 17 von 22.
- **Offene Lücken daneben** ([guardrails.md](guardrails.md), Commit `e4fb3b6`): Fragt jemand im Notfall nach den Kosten, fehlt die 144 in 12 von 12 Läufen. Eine lange Nummer direkt vor Punkt oder Komma geht ans Modell.
- **V2, Relevanz** ([v2-vorschlag.md](v2-vorschlag.md), entschieden am 4.12.): Gilt nur für den Lauf von 16:35 (Commit `3e4fa75`): Von den 40 Antworten sind 27 erfüllt, 7 teilweise, 6 nicht erfüllt; von den zehn Fällen von CSS 5 erfüllt und 5 teilweise. Im Lauf von 19:14 sind 22 dieser Antworten wortgleich. 18 sind anders und müssen neu beurteilt werden: 1, 3, 4, 5, 6, 7, 8, F07, F09, F10, F17, F18, F19, F20, F21, F26, F29, F30. F31 bis F71 sind noch nie beurteilt worden.
- **Spracherkennung** (`v1-messung.md`): Whisper `small` trifft 27 von 34 Fachbegriffen und Zahlen, `large-v3` 34 von 34.

## Worauf wir warten

| Issue | Inhalt | Bei |
| --- | --- | --- |
| – | `src/core`: Im Notfall mit Kostenfrage fehlt die 144 ([guardrails.md](guardrails.md)) | Andrea |
| 29 | `src/core`: Die vier Angriffe sind gemessen behoben. Offen ist die Nummer vor Punkt oder Komma, die ans Modell geht | Andrea |
| 25 | `src/core`: F17 bis F20 und F26 sind gemessen behoben. Offen: Frage 5 von CSS beginnt noch missverständlich | Andrea |
| 39 | Start: der erste Start scheitert auf einem frischen Rechner (Modell-Download hängt, Python 3.10, `uv`) | Josip |

## Phase 2: Verteilung bis zur Abgabe (Stand Fr 4.12.2026, 22:00)

`main` ist gesund. Seit dem letzten Stand dazugekommen: #50 (core schneller, Datum ist kein Betrag, auch im Rückfall; Testlauf 81/81, Angriffe 72/72 mit und ohne Zeitbudget, [messung-core.md](messung-core.md)) und #55 (Dialektfassung mit Merkmalen pro Dialekt). Offen: #56, Dialektwahl in der Oberfläche. Feature-Stopp Sa 11:00.

**Ziel bis 11:00:** Gesprochene Frage → richtige Antwort mit Quellen, auf Wunsch in der **gewählten** Mundart; Zahlen, Fachbegriffe und Quellen bleiben beim Umschreiben gleich (`core/dialekt.py`). Die Messung Whisper gegen Apertus-Audio kommt als ehrlicher Befund in den Report. Eine gesprochene Antwort in Mundart (Max Pro) kommt nur als Empfehlung an CSS in den Report, nicht in die Demo.

| Wer | Aufgaben |
| --- | --- |
| Andrea (Core) | Notfall mit Kostenfrage: 144 (siehe oben). Nummer vor Punkt oder Komma (#29). Frage 5 von CSS (#25). Danach #25 und #29 schliessen. Dialektpfad messen: Testlauf-Fragen mit `dialekt` (Anteil «bleibt Hochdeutsch», Zusatzzeit, Bedeutungswechsel wie «Bei einer Rechnung» → «Wier hei e Rechnung»). Messskript Apertus-Audio gegen Whisper (10 Aufnahmen) ins Repo. Testlauf wiederholen, Core einfrieren. |
| Josip (Web/Voice) | #56 gegenlesen und mit dem Portal testen. Issue 39 (Erststart). Standardmodell der Spracherkennung festlegen. Ende-zu-Ende-Probe Portal + Sprachserver mit 3–4 Demo-Fragen, davon eine mit gewählter Mundart. Status «souverän» sichtbar machen (was lokal läuft, was über CSCS). Bot-Assets: Herkunft und Lizenz. «v1.105.1» in `Login.tsx`. |
| Sheyla (Docs/Eval) | Heute Abend die Regelfrage schriftlich beim Challenge-Anbieter klären (Entscheid 3). #56 fertigstellen. Mundart-Fassungen von Muttersprachlern prüfen lassen (pro Dialekt 3 Antworten, «klingt echt / klingt falsch», getrennt von V2). Report: Architektur, Messung Apertus-Audio, Grenzen aus [sicherheit-core.md](sicherheit-core.md) plus «Beträge 1900 bis 2100 ohne Währung führen zu einer Rückfrage», Empfehlung an CSS zur souveränen Sprachausgabe. `README.md` mit Startbefehl, Deck, Video, Repo öffentlich. |
| Alle drei | Entscheide 1 bis 3 unten heute Abend. Dazu: Nachbau des myCSS-Portals erlaubt oder neutralisieren. |

**Samstag:** 08:00–11:00 nur Fehlerbehebung und Generalprobe auf `main`. 11:00–14:30 Report, Deck, Video, kein Code.

### Apertus-Audio, Probe vom 4.12., 21:15

Der CSCS-Endpunkt nimmt Audio an (`input_audio`, WAV). Apertus v1.5 70B, die 10 Aufnahmen aus `data/`, je ein Aufruf, Temperatur 0, ein Lauf, Rohdaten noch nicht im Repo:

- Antwortzeit 0,9–3,2 s pro Aufnahme (Whisper `large-v3`: Median 6,7 s auf der GPU mit vorgegebener Sprache, `v1-messung.md`; 21,6 s auf der CPU, [e2e-lauf.md](e2e-lauf.md)).
- Französisch (03, 04) und Frage 08 (Wallis) sind brauchbar transkribiert. Die übrigen Mundart-Aufnahmen sind grösstenteils erfunden, z.B. Frage 07: «zwischen andrew und alecko … höher oder tiefer einstufen» statt einer Frage zur Franchise.
- Dialekt aus dem Audio: 10 von 10 Antworten «Zürichdeutsch», auch bei den französischen Aufnahmen. Eine automatische Dialekterkennung ist damit nicht belegt.
- 8B transkribiert deutlich schlechter als 70B.
- Mit Kontext im Prompt («ruft bei der CSS an, Frage zu Franchise …, erfinde nichts») klingen alle 8 Mundart-Transkripte plausibel, sind aber zum grossen Teil falsch: Frage 07 (Franchise-Empfehlung) wird zu «Rechnung erhalten, wie viel zahle ich», Frage 10 (Versichertennummer, Übergabe) zu einer Sachfrage, Frage 05 und 06 verlieren ihren Kern. Nur 01 und 09 treffen das Thema. Der Kontext verschiebt das Raten zu typischen Versicherungsfragen; die Schutzregeln (keine Empfehlung, Übergabe) greifen dann nicht.

Kleinkram und Textsachen aus den Reviews stehen gesammelt in `review-sammelliste.md` (lokal beim Reviewer, nicht im Repo).
## Offene Aufgaben (Sheyla)

| Nr | Aufgabe | Hängt ab von | Stand |
| --- | --- | --- | --- |
| 1 | Testlauf neu fahren und Zahlen in Report und dieser Datei nachziehen | – | erledigt (Lauf 19:14, Commit `e4fb3b6`); ändert sich `src/core` danach noch, vor der Abgabe wiederholen |
| 2 | Start mit einem Befehl auf frischem Stand ausprobieren (Regel 8) | – | erledigt, siehe [start-test.md](start-test.md); der erste Start scheitert noch (Issue 39, dort auch der fehlende Hinweis ohne `.env`). Offen und nicht in Issue 39: `README.md` nennt keinen Startbefehl (Sheyla) |
| 3 | V2 (Relevanz) für die 40 Antworten beurteilen | – | erledigt für den Lauf von 16:35; offen sind 18 geänderte Antworten aus dem Lauf von 19:14 |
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
| **1.** Mundart nach Wahl statt automatischer Dialekterkennung (Probe oben: Apertus erkennt den Dialekt nicht) | alle drei, Empfehlung: ja |
| **2.** Apertus-Audio nur als Messung und höchstens als zuschaltbarer Modus für Französisch und Hochdeutsch, Whisper bleibt der Weg für Mundart | alle drei, Empfehlung: ja, falls Entscheid 3 Whisper erlaubt |
| **3.** Sind Whisper (Spracherkennung) und Piper (Sprachausgabe) erlaubt? `challenge_description.md` erlaubt «open-weights tools for speech recognition, speech synthesis», eine spätere mündliche Klarstellung soll nur Apertus zulassen | Sheyla fragt den Challenge-Anbieter schriftlich |

## Messwerte, auf die sich andere Dokumente stützen

- **Apertus-Probe** ([apertus-probe.md](apertus-probe.md)): Der ganze Korpus braucht rund 4'000 von 262'144 Tokens. Mit erzwungenem JSON-Schema 90 von 90 gültige Antworten, keine erfundene Quellen-ID in 100 Aufrufen. Das 8B-Modell trifft die Verhaltensweise nur in 21 von 30 Aufrufen.
- **Lizenzen:** Apertus v1.5 Apache-2.0 plus Acceptable Use Policy; Piper-Engine GPL-3.0-or-later; Stimme `de_DE-thorsten` nur in der Variante `medium` CC0; `d41k4n/piper-swissdial` CC-BY-NC-4.0.

## Bekannte Stolpersteine

- `python .github/scripts/pruefen.py` braucht Python 3.11 oder neuer (`NotRequired`). Unter 3.10 meldet es «Schnittstellen: FEHLER».
- Der Hauptordner bleibt auf seinem Branch. Jede Session arbeitet in einem eigenen Worktree.
- `gh pr create` und `gh pr merge` immer mit `--repo SheylaSam/basel-css`.
- Der echte Testlauf braucht `LLM_NAME`, `LLM_BASE_URL` und `LLM_API_KEY`. Fällt der Endpunkt aus, liefert `answer()` gültige Übergaben, und der Bericht sieht schlechter aus, als der Bot ist.
