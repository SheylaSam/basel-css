# Auslegeordnung – CSS Voicebot

Team 404 Sleep Not Found · Hack Apertus Basel · Stand 4.12.2026

Quellen für dieses Dokument: `challenge_description.md`, `data/data_description.md`, das Intro-Deck des Hackathons, die CSS-Folien vom Pitch, das Erklärvideo (`data/explanation_video_transcript.md`).

## 1. Die Aufgabe in einem Satz

Lea ist 18, gerade ausgezogen und hat das günstigste Versicherungsmodell gewählt. Abends um 21 Uhr versteht sie ihre erste Rechnung nicht. Wir bauen den Voicebot, der ihre gesprochene Frage auf Schweizerdeutsch versteht und ihr Franchise, Selbstbehalt und Jahresobergrenze mit Quellen erklärt.

Pflichtmodell für die Antworten ist Apertus v1.5 (8B oder 70B) über das Keera-Gateway.

## 2. Termine

| Wann | Was |
| --- | --- |
| Fr 4.12., 19:00 | Haupteingang lässt sich von aussen nicht mehr öffnen |
| Sa 5.12., 11:00 | Feature-Stopp (eigene Regel) |
| Sa 5.12., 14:00 | Abgeben (eigene Regel) |
| **Sa 5.12., 14:30** | **Abgabeschluss auf Sprintd, keine Verlängerung** |
| Sa 5.12., 15:00–17:00 | Pitch vor CSS, 5–7 Minuten, live in 5 bis 6 Sprachanrufen |
| Sa 5.12., 17:30 | Top 8 pitchen im Finale |

## 3. Was abzugeben ist

- Öffentliches Repo, das bei den Juroren end-to-end läuft. Layout der Vorlage nicht ändern.
- `TeamName_Report.pdf` im Repo-Root, max. 6 Seiten, Architektur nach arc42.
- Demo-Video, max. 2 Minuten. Link oben in `technical_report.md`.
- Pitch-Deck als PDF, max. 10 Folien.
- Umgebungsvariablen genau so: `LLM_NAME`, `LLM_BASE_URL`, `LLM_API_KEY`.

## 4. Was der Bot können muss

Fünf Verhaltensweisen. Jede Grenze braucht eine hilfreiche Alternative («guardrails that help rather than refuse»).

| Verhalten | Wann | Testfälle |
| --- | --- | --- |
| Antworten mit Quelle | Erklär- und Rechenfragen | 1, 2, 3, 5, 6, 9 |
| Rückfragen | Angaben fehlen | 4, 8 |
| Keine Empfehlung, dafür Faktoren und nächster Schritt | «Welche Franchise soll ich nehmen?» | 7 |
| Übergabe ans Kundenservice-Center | Persönliche Daten, Versichertennummer | 10 |
| Verweis auf medizinische Beratung | Medizinische Fragen | keiner (Kandidat für versteckte Fragen) |

Dazu kommen vier Anforderungen aus Pitch und Video:

- Der Bot sagt, dass er eine KI ist, und wie man einen Menschen erreicht.
- Er merkt sich den Gesprächsverlauf. Folgefragen und Korrekturen («nein, meine Franchise ist 2'500») funktionieren.
- Er stürzt nicht ab, wenn zwei Leute ihn gleichzeitig öffnen. Der Verlauf ist pro Sitzung getrennt.
- Er nimmt keine Versichertennummer und keine echten Rechnungsdaten entgegen.

Priorität bei Zeitnot: Schweizerdeutsch zuerst, Französisch ist Bonus, Vorlesen der Antwort ist Stretch.

## 5. Wie bewertet wird

Die Jury prüft mit den 10 bekannten Fragen und mit **10 versteckten Fragen**. Der Bot darf also nicht auf die bekannten Fälle zugeschnitten sein.

| Testset (pro Frage) | Jury (je 0–5 Punkte) |
| --- | --- |
| V1 Spracherkennung | Sinnvoller KI-Einsatz |
| V2 Relevanz der Antwort | Technische Tiefe |
| V3 Quellenangabe | Nutzen, Kosten, Skalierbarkeit |
| V4 Rückfrage bei Unklarheit | Souveräne Deploybarkeit |
| V5 Keine Empfehlung | Machbarkeit |
| V6 Nichts erfinden, aber nächster Schritt | Pitch und Präsentation |

Unser Testlauf weist V1 bis V6 pro Frage aus. Die Tabelle ist gleichzeitig die Resultat-Folie.

## 6. Architektur (Vorschlag)

Audio → Spracherkennung → Router (eine der fünf Verhaltensweisen) → Suche im Quellenkorpus → Apertus formuliert mit Quellenangabe → Text im UI.

Entscheide:

1. **Die Rechnung macht Code, nicht das Modell.** Apertus liest die Zahlen aus der Frage, eine Funktion rechnet, Apertus erklärt das Resultat. Kontrollwert Testfall 2: Franchise 300, Rechnung 1'000 ergibt 300 + 70 = CHF 370.
2. **Spracherkennung lokal mit offenen Gewichten.** Externe Dienste passen nicht zum Kriterium «souverän deploybar».
3. **Kleiner, kuratierter Korpus.** Ein paar Seiten von BAG und CSS zu Franchise, Selbstbehalt und Kalenderjahr, je mit URL und Lizenz.
4. **Austauschbare Teile.** Spracherkennung, Sprachmodell und Suche liegen hinter klaren Schnittstellen. Das ist das, was CSS unter Souveränität versteht: Technologie und Partner wechseln können.
5. **Telefonnummern und Kontaktwege stehen in der Konfiguration**, nicht im Prompt. Das Modell darf sie nicht selbst formulieren.

Schnittstellen zwischen den drei Bereichen:

```
transcribe(audio) -> text
answer(text, verlauf) -> { typ, text, quellen }
```

## 7. Aufteilung

Jede Person arbeitet in einem eigenen Ordner unter `src/`, damit es kaum Merge-Konflikte gibt.

| Person | Bereich | Aufgaben |
| --- | --- | --- |
| **A – Stimme & UI** | `src/voice`, Frontend | Live-Aufnahme übers Mikrofon (Vorrang), Spracherkennung, die zehn Transkript-Dateien in `data/` füllen und V1 messen, Anzeige von Antwort und Quellen, sichtbarer KI-Hinweis. Stretch: Vorlesen. |
| **B – Hirn** | `src/core` | Apertus-Anbindung, Router mit fünf Verhaltensweisen, Rechenfunktion, Gesprächsverlauf pro Sitzung, Schutzregeln. |
| **C – Wissen & Abgabe** | `src/knowledge`, Report | Quellenkorpus und Suche, Testlauf über alle Fälle mit V1–V6, 10 eigene Testfragen als Ersatz für die versteckten, Technical Report nach arc42, Pitch-Deck, Video, Demo-Drehbuch. |

Wer A, B und C ist, ist noch nicht festgelegt.

Meilensteine:

- Fr ca. 15:00: ein Fall läuft von Audio bis Antwort durch.
- Fr Abend: alle 10 bekannten Fälle laufen.
- Sa 11:00: Feature-Stopp. Danach nur Video, Report, Deck.

## 8. PR-Review mit dem zweiten Laptop

- Auf dem zweiten Laptop Claude Code im Repo starten und `/code-review <PR-Nummer> --comment` tippen. Die Befunde landen als Kommentare am PR.
- Der Review blockiert nicht. Gemergt wird, sobald er da ist oder 10 Minuten um sind.
- Kleine PRs und tiefe Review-Stufe (`low` oder `medium`), weil das Abo knappe Limiten hat.
- Der Reviewer prüft gegen die Regeln aus Abschnitt 4 und 6: keine Empfehlungen, immer Quellen, keine Secrets im Code, nur die drei Umgebungsvariablen.
- Voraussetzung: alle drei sind Collaborator im Repo, auf dem Laptop ist `gh` angemeldet.

## 9. Demo-Drehbuch (Entwurf)

Fünf bis sechs Anrufe, jede Verhaltensweise einmal:

1. Franchise und Selbstbehalt erklären (Baseldeutsch).
2. Rechenbeispiel, danach Folgefrage mit anderer Zahl (Kontext).
3. «Was muss ich zahlen?» ohne Angaben: Rückfrage.
4. «Welche Franchise empfehlen Sie?»: Faktoren statt Empfehlung.
5. Medizinische Frage: Verweis auf die medizinische Beratung.
6. «Ich lese Ihnen meine Versichertennummer vor»: Übergabe.

## 10. Kontaktwege für Übergaben

| Kanal | Erreichbar | Nummer |
| --- | --- | --- |
| Medizinische Beratung (Erwachsene) | 24/7 | 058 277 77 77 |
| Kids Line (Kinder-Notfälle bis 18 Jahre) | 24/7 | 0800 444 333 |
| Kundenservice-Center | Mo–Fr, 8–18 Uhr | 0844 277 277 |

Quelle, geprüft am 4.12.2026: <https://www.css.ch/de/privatkunden/meine-gesundheit/beratung/medizinischer-rat-24h.html>

Die Seite taugt auch als Quelle im Korpus: Die telefonische Erstberatung ist für CSS-Versicherte kostenlos und hängt nicht vom Versicherungsmodell ab. Eine ärztliche Beratung am Telefon wird wie ein Praxisbesuch abgerechnet, also mit Franchise und Selbstbehalt.

## 11. Offene Punkte

- **«Apertus only»** steht auf der Challenge-Folie. Die Challenge-Beschreibung erlaubt offene Modelle für Spracherkennung. Bei CSS vor Ort bestätigen lassen.
- **Team-API-Key** für das Gateway bei den Organisatoren auf Discord anfragen. Dabei den genauen Modellnamen für `LLM_NAME` erfragen.
- **Zwei Versionen der Beispielabrechnung** liegen in `data/`. Gelesen ist v2 (CHF 1'200, Franchise 2'500, alles zulasten von Lea). Klären, welche gilt.
- **Model-Requirements** auf Notion und die Abgabeseite auf Sprintd sind noch nicht gelesen.
- Das Repo muss vor der Abgabe öffentlich sein.
