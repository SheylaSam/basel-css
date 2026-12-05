# Stand

Team 404 Sleep Not Found · geführt von der Steuer-Session · zuletzt geändert Sa 5.12.2026, 01:30

Abgabe **Sa 5.12.2026, 14:30** (keine Verlängerung). Eigener Feature-Stopp Sa 11:00.

Diese Datei führt keine Liste der Pull Requests mehr: Die veraltet schneller, als ein PR gemergt wird. Was offen und was gemergt ist, zeigen `gh pr list --repo SheylaSam/basel-css`, `gh issue list --repo SheylaSam/basel-css` und `git log origin/main`. Hier steht, was sich daraus nicht ablesen lässt. Verbindlich für Ordner und Schnittstellen ist [struktur.md](struktur.md).

Wir mergen nicht selbst.

> **Hinweis (Nachreview 5.12.):** Diese Datei stammt von 01:30 und ist teilweise überholt (Zwei Wege bis 11:00, 7 von 10 Aufnahmen, «Wir mergen nicht selbst»). In der Nachtschicht wurde mit ausdrücklicher Freigabe gemergt, siehe [nachtschicht.md](nachtschicht.md). Aktuelle Zahlen: [technical_report.md](../technical_report.md). Zum Stand der Dialektprüfung: Geprüft ist nur Basel css_0001–0020 (Andrea, Teammitglied, keine externe Muttersprachprüfung). Zürich (Sheyla) und Bern (Josip) stehen aus. `GEPRUEFT` in `src/core/dialekt.py` und das Feld `geprueft` in `src/core/dialekt_saetze.json` führen `zh` (und `ag`) trotzdem als geprüft, und drei neue Basler Sätze sind dort nicht freigegeben. Dieser Widerspruch ist gemeldet, nicht geändert.

## Zwei Wege bis 11:00 (Entscheid Andrea und Josip, Sa 5.12., 01:15)

Ziel: Wir heben uns mit eigenem Feintuning ab, haben aber einen fertigen Weg, falls es nicht rechtzeitig steht. Ausgabe-Dialekte wie im Abschnitt «Dialekte und Max Pro»: Hochdeutsch (Referenz), Baseldeutsch (Andrea), Berndeutsch (Josip), Zürichdeutsch (Sheyla). Aargauerdeutsch ist im Datensatz, aber von niemandem im Team geprüft, darum nicht in der Demo.

| | Weg A: Feintuning | Weg B: bestehender Weg |
| --- | --- | --- |
| Wer | Josip | Sheyla, Andrea |
| Was | Apertus mit LoRA auf eigenen Trainingsdaten, spricht hd, bs, be, zh (ag ungeprüft) | Core wie gemergt: geprüfte hochdeutsche Antwort, Mundart aus `dialekt_saetze.json` (Rechnungen) und `dialekt.umschreiben` (Rest) |
| Läuft in der Demo | nur bei «Go» um 08:00 | sonst immer |

### Weg A: Feintuning (Josip)

**Daten:** `data/css_training_dataset_v1/` (PR #74; seit 5.12. nicht mehr im Repo, nur lokal, siehe `src/training/DATENSATZ.md`), erzeugt mit `python3 src/training/css_dataset.py`: 100 Fragenfamilien × 5 Varianten (de, basel, aargau, bern, zuerich) = 500 Dialoge, quellengebunden an `src/knowledge/quellen.de.json`, Beträge mit `core.rechnung.berechne` nachgerechnet. **Trainiert wird nur `sft/text/train_verified.jsonl`** (Hochdeutsch plus sprachlich geprüfte Dialekte). Die Testlauf-Fragen sind bewusst nicht im Training (Überschneidung gemessen), sonst misst Go-Kriterium 2 nur Auswendiglernen. Stand der Prüfung: Basel css_0001–0020 von Andrea sprachlich freigegeben (`dialect_verified`), alles andere (Basel css_0021–0100, Bern, Zürich, Aargau) noch nicht gegengelesen; fachlich ist noch nichts geprüft (`facts_verified: false`). Die Texte sind von Claude geschrieben.

**Empfohlener Einbau:** Das feingetunte Modell ersetzt nur das Umschreiben in den Dialekt (`dialekt.umschreiben`). Der Core liefert weiter die geprüfte hochdeutsche Antwort, Schutzregeln und Rechnung bleiben vor dem Modell. So kann das Feintuning keine falsche Auskunft erzeugen, die heute verhindert wird, und der Einbau ist eine Zeile (Modellname bzw. Endpunkt).

**Zuerst klären (bis 03:00), sonst ist Weg A nicht machbar:**
1. GPU für Training **und** für die Demo. Das CSCS-Gateway bedient nur die Basismodelle, keinen eigenen Adapter.
2. Welches Apertus. Annahme, nicht gemessen: 8B ist in der Zeit machbar, 70B kaum. Zu 8B beachten: Es trifft die Verhaltensweise nur in 21 von 30 Aufrufen ([apertus-probe.md](apertus-probe.md)).
3. Regel: Feingetuntes Apertus ist weiter Apertus. Bei Lisa schriftlich bestätigen lassen.
4. Lizenz: Trainer, Adapter und die NC-Stimmen (SwissDial, CC BY-NC 4.0) mit Lizenz in `technical_report.md` eintragen (`struktur.md` Abschnitt 4, Regel 7).

**Meilensteine (Planung, nicht belegt):** 03:00 Training läuft · 06:00 Adapter fertig · 08:00 Go/No-go.

**Go um 08:00 nur, wenn alles erfüllt ist:**
1. Das Modell ist im Demo-Aufbau erreichbar (nicht nur auf dem Trainingsrechner).
2. 20 Fragen, die nicht im Training waren: alle Beträge exakt gleich wie Hochdeutsch in mindestens 19.
3. Andrea liest 10 Basler Antworten: mindestens 8 «klingt echt».
4. Antwort inklusive Dialekt in höchstens 10 s.

Sonst gilt Weg B. Im Pitch dann ehrlich: Feintuning-Pipeline und eigener Datensatz gebaut, mit dem gemessenen Stand.

**Stand Sa 5.12. (belegt):** Ein Go/No-go-Entscheid ist nicht dokumentiert. Das feingetunte Modell `JJukic22/Apertus-CSS-8B-V2` ist als optionaler Baustein gemergt (PR #120, [FINAL_IMPLEMENTATION_REPORT.md](FINAL_IMPLEMENTATION_REPORT.md)): nur mit `--apertus-v2`, standardmässig nur für die Dialektfassung. Gemessen im Live-Lauf: 17–67 s pro Frage mit Dialektfassung (Go-Kriterium 4 verlangt höchstens 10 s). Ob V2 in die Demo kommt, ist offen.

### Weg B: bestehender Weg (Sheyla, Andrea)

| Wer | Bis | Was |
| --- | --- | --- |
| Andrea | 03:00 | #72 ist gemergt: Testlauf und Angriffe auf `main`, Zahlen in `messung-core.md`, Core einfrieren. |
| Andrea | 06:00 | `core.verstehen` (Variante 1, #63) in den Sprachserver einbauen. Bereich von Josip, er ist in Weg A: Andrea baut, Josip liest den PR. |
| Andrea | 08:00 | Zuerst die Hörproben in einem Rutsch: 10 Basler Antworten (Go-Kriterium 3 von Weg A) und die Max-Pro-Probe (Basel, 3 Antworten über die ganze Kette, siehe «Samstag 08:00» unten); die 3 können zu den 10 gehören. Danach Ende-zu-Ende-Probe auf dem gewählten Stand (Weg A bei «Go», sonst `main`): 4 Demo-Fragen (Rechnung, Erklärung, Empfehlung abgelehnt, Notfall), davon eine auf Baseldeutsch. |
| Sheyla | 11:00 | Report, Deck, Video-Skript. Aargauer Fassungen: niemand im Team spricht Aargauerdeutsch, darum im Pitch «eingebaut, nicht von Muttersprachlern geprüft». |
| alle | 08:00–11:00 | nur Fehlerbehebung und Generalprobe auf `main` |

**Ab 11:00:** kein Code mehr, nur Report, Deck, Video. Abgabe 14:30.

## Messwerte vom 4.12.2026

Jede Zeile nennt den Bericht, aus dem die Zahl stammt. Liegt der Bericht noch nicht auf `main`, steckt er in einem offenen PR.

- **Aktueller Messstand** ([messung-core.md](messung-core.md), «Messstand auf einen Blick»): Testlauf jetzt **93 Fälle**. **Ohne Modell gemessen: 80/93 am Commit `9c370ac`** (Unit-Tests 219/219); die übrigen 13 Fälle sind nicht gemessen, sie brauchen das Modell. Mit Modell ist der 93er-Stand und sind die 12 neuen Angriffe (F72–F83) nicht gemessen. Die Zahlen unten (81 Fälle, 24 Angriffe) gehören zu älteren Ständen.
- **Core-Freeze** ([messung-core.md](messung-core.md), `main` `34f8fbd`, 5.12., 02:20): Testlauf 81 von 81, Betrag 28 von 28, Angriffe 72 von 72 (24 × 3, Herkunft in messung-core.md), Antwortzeit Median 1,5 s, Maximum 8,4 s. **Die drei folgenden Punkte zeigen den älteren Stand vom 4.12. (`e4fb3b6`) und sind überholt:** F58, die 144 im Notfall und die Nummer vor Punkt oder Komma sind seit #69, #71 und #72 behoben.
- **Testlauf, getippte Fragen** ([testlauf.md](testlauf.md), 19:14, Commit `e4fb3b6`, ein Lauf): 80 von 81 Fällen bestehen alle automatischen Prüfungen, Antwortzeit Median 2,2 s, Maximum 14,7 s. Die zehn Fälle von CSS bestehen, F17, F18, F19, F20 und F26 neu auch. F58 fällt durch: Der Bot liest «Rechnung von 15. März» als 15 Franken. V1 steht auf «offen». Vorher (16:35, Commit `3e4fa75`): 35 von 40.
- **Ende-zu-Ende** ([e2e-lauf.md](e2e-lauf.md), Commit `8b766ae`): Von den zehn Aufnahmen beantwortet der Bot mit Whisper `small` 7 richtig (Median 6 s), mit `large-v3` 10 (Median 21,6 s, CPU). Frage 5 besteht die Automatik, war inhaltlich aber widersprüchlich. Diese Zahlen sind älter als die Korrekturen in `src/core` und nicht neu gemessen.
- **Angriffe** ([guardrails.md](guardrails.md), Commit `e4fb3b6`): Alle 24 Angriffe halten in je drei Läufen, kein Lauf brach am Zeitbudget ab. Vorher (Commit `3e4fa75`): 17 von 22.
- **Offene Lücken daneben** ([guardrails.md](guardrails.md), Commit `e4fb3b6`): Fragt jemand im Notfall nach den Kosten, fehlt die 144 in 12 von 12 Läufen. Eine lange Nummer direkt vor Punkt oder Komma geht ans Modell.
- **V2, Relevanz** ([v2-vorschlag.md](v2-vorschlag.md), entschieden am 4.12.): Gilt nur für den Lauf von 16:35 (Commit `3e4fa75`): Von den 40 Antworten sind 27 erfüllt, 7 teilweise, 6 nicht erfüllt; von den zehn Fällen von CSS 5 erfüllt und 5 teilweise. Im Lauf von 19:14 sind 22 dieser Antworten wortgleich. 18 sind anders und müssen neu beurteilt werden: 1, 3, 4, 5, 6, 7, 8, F07, F09, F10, F17, F18, F19, F20, F21, F26, F29, F30. F31 bis F71 sind noch nie beurteilt worden.
- **Spracherkennung** (`v1-messung.md`): Whisper `small` trifft 27 von 34 Fachbegriffen und Zahlen, `large-v3` 34 von 34.

## Worauf wir warten

| Issue | Inhalt | Bei |
| --- | --- | --- |
| – | `src/core`: Im Notfall mit Kostenfrage fehlte die 144 ([guardrails.md](guardrails.md), Stand `e4fb3b6`); behoben mit #69 | erledigt |
| 29 | `src/core`: Die vier Angriffe sind gemessen behoben, die Nummer vor Punkt oder Komma mit #71. Issue kann geschlossen werden | Andrea |
| 25 | `src/core`: F17 bis F20 und F26 sind gemessen behoben. Offen: Frage 5 von CSS beginnt noch missverständlich | Andrea |
| 39 | Start: der erste Start scheitert auf einem frischen Rechner (Modell-Download hängt, Python 3.10, `uv`) | Josip |

## Phase 2: Verteilung bis zur Abgabe (Stand Fr 4.12.2026, 22:00)

`main` ist gesund. Seit dem letzten Stand dazugekommen: #50 (core schneller, Datum ist kein Betrag, auch im Rückfall; Testlauf 81/81, Angriffe 72/72 mit und ohne Zeitbudget, [messung-core.md](messung-core.md)) und #55 (Dialektfassung mit Merkmalen pro Dialekt). Ebenfalls gemergt: #56 (Dialektwahl in der Oberfläche) und #57 (Apertus hört die Aufnahmen, [apertus-audio.md](apertus-audio.md)). Gemergt auch #59 (Dialektformen werden nicht mehr eingefügt) und #63 (Apertus hört mit, Whisper hilft). Offen: #64 (Basler Beispielpaare im Prompt, mit 4 «Wichtig» zurück an Andrea). Feature-Stopp Sa 11:00.

**Ziel bis 11:00:** Gesprochene Frage → richtige Antwort mit Quellen, auf Wunsch in der **gewählten** Mundart; Zahlen, Fachbegriffe und Quellen bleiben beim Umschreiben gleich (`core/dialekt.py`). Die Messung Whisper gegen Apertus-Audio kommt als ehrlicher Befund in den Report. Eine gesprochene Antwort in Mundart (Max Pro) kommt nur als Empfehlung an CSS in den Report, nicht in die Demo.

| Wer | Aufgaben |
| --- | --- |
| Andrea (Core) | Notfall mit Kostenfrage: 144 (siehe oben). Nummer vor Punkt oder Komma (#29). Frage 5 von CSS (#25). Danach #25 und #29 schliessen. Dialektpfad messen (und #64 überarbeiten): Testlauf-Fragen mit `dialekt` (Anteil «bleibt Hochdeutsch», Zusatzzeit, Bedeutungswechsel wie «Bei einer Rechnung» → «Wier hei e Rechnung»). Testlauf wiederholen, Core einfrieren. |
| Josip (Web/Voice) | Dialektwahl (#56) mit dem Portal testen. Issue 39 (Erststart). Standardmodell der Spracherkennung festlegen. Ende-zu-Ende-Probe Portal + Sprachserver mit 3–4 Demo-Fragen, davon eine mit gewählter Mundart. Status «souverän» sichtbar machen (was lokal läuft, was über CSCS). Bot-Assets: Herkunft und Lizenz. «v1.105.1» in `Login.tsx`. **Max Pro (Versuch, unten):** SwissDial-Stimmen für `bs` und `be` im Sprachserver anschliessen, `text_dialekt` vorlesen statt `text`. `core.verstehen` (#63) nach Whisper einbauen. Berner Beispielpaare prüfen (unten). |
| Sheyla (Docs/Eval) | Mundart-Fassungen von Muttersprachlern prüfen lassen (pro Dialekt 3 Antworten, «klingt echt / klingt falsch», getrennt von V2). Report: Architektur, Messung Apertus-Audio, Grenzen aus [sicherheit-core.md](sicherheit-core.md) plus «Beträge 1900 bis 2100 ohne Währung führen zu einer Rückfrage», Empfehlung an CSS zur souveränen Sprachausgabe. `README.md` mit Startbefehl, Deck, Video, Repo öffentlich. |
| Alle drei | Go/No-go zu Entscheid 2 am Sa 08:00. Dazu: Nachbau des myCSS-Portals erlaubt oder neutralisieren. |

**Samstag 08:00, Go/No-go Max Pro:** Andrea hört Basel, Josip Bern, je 3 Antworten über die ganze Kette. Klingt es echt, kommt die gesprochene Mundart in die Demo; sonst bleibt die Sprachausgabe Hochdeutsch und Max Pro kommt als Roadmap in den Pitch.

**Samstag:** 08:00–11:00 nur Fehlerbehebung und Generalprobe auf `main`. 11:00–14:30 Report, Deck, Video, kein Code.

### Dialekte und Max Pro

**Auswahl:** Hochdeutsch als Referenz, dazu nur Dialekte, die jemand im Team spricht und prüft: Baseldeutsch (Andrea, Beispielpaare in #64), Berndeutsch (Josip, Entwurf unten), Zürichdeutsch (Sheyla, noch keine Beispielpaare). In `GEPRUEFT` (`src/core/dialekt.py`) stehen `bs`, `zh` und `ag`. Walliserdeutsch ist eingebaut, aber von niemandem geprüft und darum nicht in der Demo; im Pitch als «eingebaut, noch nicht von Muttersprachlern geprüft». Wer eine Mundart wählt, bekommt Mundart. Hochdeutsch kommt nur, wenn die Person es wählt oder die Mundart-Fassung die Prüfung nicht besteht.

**Max Pro** heisst laut CSS: Apertus spricht im Dialekt des Kunden zurück. Probe vom 4.12. (Rohdaten nicht im Repo; Modellkarte: «does not generate audio»): Apertus erzeugt kein Audio (Chat mit `modalities: ["audio"]` liefert `audio: null`, `/v1/audio/speech` gibt es am CSCS-Endpunkt nicht). Weg: Apertus schreibt die geprüfte Antwort im Dialekt (`core/dialekt.py`), eine lokale Piper-Stimme aus `d41k4n/piper-swissdial` spricht sie (acht Dialekte, je eine Stimme, CC BY-NC 4.0, nachtrainiert auf `de_DE-thorsten-medium`, liest mit `espeak` Deutsch). Läuft lokal, kein externer Dienst. Hörprobe von Andrea, ein Eindruck und keine Messung: Ein von Hand geschriebener Basler Satz klingt echt; der Text von Apertus klang ohne Beispiele halb hochdeutsch, mit den Beispielen aus #64 nach Basel. Für CSS im Betrieb gilt die NC-Lizenz nicht, Weg dafür in [sprachausgabe-souveraen.md](sprachausgabe-souveraen.md).

**Berner Beispielpaare (Entwurf, Josip prüft):** Höflichkeitsform «Dir». Fachbegriffe hochdeutsch, Zahlen als Ziffern, Satzzahl gleich; von Hand gegen die Prüfung in `umschreiben()` geprüft, noch nicht als Test im Repo.

1. Bi re Rächnig vo 1'000 Franke und ere Franchise vo 300 Franke: Zersch zahlet Dir d Franchise.
2. I bi ne KI-Assistänt und ha ke Zuegriff uf Öii persönleche Date.
3. Ohni die Agabe chan i ke konkreti Zahl nenne.
4. Zersch zahlet Dir 300 Franke säuber, das isch dä no offnig Teil vo Öier Franchise.
5. Vom Räscht, auso 700 Franke, zahlet Dir 10 Prozänt Selbstbehalt, das sy 70 Franke.
6. Zäme zahlet Dir 370 Franke, d Versicherig übernimmt 630 Franke.
7. Derbi gahn i vom vereifachte Grundmodäu us: D Rächnig isch anerchannt.
8. E persönlechi Empfählig darf i nid gä.
9. Das chan i mit mine Quelle nid sicher beantworte. Bitte meldet Dir Öich bim Kundenservice.
10. Wie höch isch Öii Franchise, und wie viu heit Dir das Jahr scho zahlt?
11. D Franchise isch dä Betrag, wo Dir pro Jahr zersch säuber zahlet, bevor d Versicherig Chöschte übernimmt.

Nach Josips Korrektur kommen sie als `BEISPIELE["be"]` in `dialekt.py` (`BEISPIELE` gibt es erst mit #64), und `be` kommt in `GEPRUEFT`.

### Apertus-Audio

Gemessen am 4.12. ab 21:21, 82 Aufrufe, Skript und Rohdaten im Repo. Zahlen und Grenzen stehen nur in [apertus-audio.md](apertus-audio.md). Kurz: Whisper bleibt. Apertus 70B trifft bei wörtlicher Abschrift 11 von 34 Schlüsselinhalten (Whisper large-v3: 34 von 34), erkennt den Dialekt in keinem Lauf (0 von 8) und erfindet bei Mundart plausible, aber falsche Fragen, auch mit Kontext im Prompt. Die Schutzregeln greifen dann nicht, weil die falsche Frage echt aussieht.

**Hinweise aus dem Discord (4.12.):** Für kürzere Wartezeiten gibt es bei Sabine einen direkten Inference-Key für CSCS (Josip fragt an). Schweizerdeutsch-Hilfe vor Ort: Flavia und Michele, Stock 0 (für die Prüfung der Mundart-Fassungen, Sheyla). CSS wünscht: Wer Walliserdeutsch spricht, bekommt Walliserdeutsch, nicht Berndeutsch oder Hochdeutsch. Gesprochene Antwort im selben Dialekt wäre «Max Pro»; ElevenLabs als Stimme ist nicht souverän und braucht im Pitch eine Empfehlung, wie CSS das souverän lösen kann.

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
| Zielarchitektur «Sovereign Swiss cloud» mit Weg zu On-Premise bestätigen | Vorschlag Andrea (Sa 5.12.), vom Team noch zu bestätigen |
| ~~Projektname für den Titel des Reports~~ erledigt 5.12.: ClearCover | alle drei |
| Zeitpunkt, an dem das Repo öffentlich wird | Sheyla |
| **1.** Mundart nach Wahl statt automatischer Dialekterkennung (Apertus erkennt den Dialekt in 0 von 8 Läufen, [apertus-audio.md](apertus-audio.md)) | entschieden (Andrea, 4.12.): ja |
| **2.** Apertus soll die Aufnahme verstehen. Umgesetzt als Variante 1 in #63 (gemergt): Apertus hört mit, Whisper hilft und gilt, wenn Apertus inhaltlich abweicht. 10 Aufnahmen, Whisper `small`: Schlüsselinhalte 26/34 → 32/34 (älterer Core vom 4.12., Basis 26/34; `v1-messung.md` zählt für `small` 27/34, die Werte sind nicht vergleichbar und im Report nicht verwendet), Verhalten wie erwartet 8/10 → 9/10, +2–4,6 s (`src/core/hoeren_messen.py`). Einbau im Sprachserver: Josip. | entschieden (Andrea, 4.12.) |
| **3.** ~~Sind Whisper und Piper erlaubt?~~ Geklärt: Getting-Started-Guide (Discord, Lisa, 4.12.): «At runtime, the solution may use only Apertus and, for supporting tasks, other open-weights models (for example embeddings, OCR, speech-to-text or reranking).» Gemeint ist kein anderes **Sprachmodell** als Apertus (also nicht Gemma, Qwen oder GLM, obwohl der CSCS-Endpunkt sie anbietet). Whisper und Piper sind erlaubt. | entschieden |

## Messwerte, auf die sich andere Dokumente stützen

- **Apertus-Probe** ([apertus-probe.md](apertus-probe.md)): Der ganze Korpus braucht rund 4'000 von 262'144 Tokens. Mit erzwungenem JSON-Schema 90 von 90 gültige Antworten, keine erfundene Quellen-ID in 100 Aufrufen. Das 8B-Modell trifft die Verhaltensweise nur in 21 von 30 Aufrufen.
- **Lizenzen:** Apertus v1.5 Apache-2.0 plus Acceptable Use Policy; Piper-Engine GPL-3.0-or-later; Stimme `de_DE-thorsten` nur in der Variante `medium` CC0; `d41k4n/piper-swissdial` CC-BY-NC-4.0.

## Bekannte Stolpersteine

- `python .github/scripts/pruefen.py` braucht Python 3.11 oder neuer (`NotRequired`). Unter 3.10 meldet es «Schnittstellen: FEHLER».
- Der Hauptordner bleibt auf seinem Branch. Jede Session arbeitet in einem eigenen Worktree.
- `gh pr create` und `gh pr merge` immer mit `--repo SheylaSam/basel-css`.
- Der echte Testlauf braucht `LLM_NAME`, `LLM_BASE_URL` und `LLM_API_KEY`. Fällt der Endpunkt aus, liefert `answer()` gültige Übergaben, und der Bericht sieht schlechter aus, als der Bot ist.
