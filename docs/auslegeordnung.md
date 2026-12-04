# Auslegeordnung – CSS Voicebot

Team 404 Sleep Not Found · Hack Apertus Basel · Stand 4.12.2026, nach dem gemeinsamen Grill-me, abgeglichen mit [`docs/struktur.md`](struktur.md) und Korpus 0.7

Quellen für dieses Dokument: `challenge_description.md`, `data/data_description.md`, das Intro-Deck des Hackathons, die CSS-Folien vom Pitch, das Erklärvideo (`data/explanation_video_transcript.md`), der Hinweis der Organisatoren auf Discord zu den Modellregeln.

## 1. Die Aufgabe in einem Satz

Lea ist 18, gerade ausgezogen und hat das günstigste Versicherungsmodell gewählt. Abends um 21 Uhr versteht sie ihre erste Rechnung nicht, und das Kundenservice-Center ist zu. Wir bauen den Voicebot, der ihre gesprochene Frage auf Schweizerdeutsch versteht und ihr Franchise, Selbstbehalt und Jahresobergrenze mit Quellen erklärt.

## 2. Termine

| Wann | Was |
| --- | --- |
| Fr 4.12., 19:00 | Haupteingang lässt sich von aussen nicht mehr öffnen |
| Sa 5.12., 11:00 | Feature-Stopp (eigene Regel, einzige feste Grenze) |
| Sa 5.12., 14:00 | Abgeben (eigene Regel) |
| **Sa 5.12., 14:30** | **Abgabeschluss auf Sprintd, keine Verlängerung** |
| Sa 5.12., 15:00–17:00 | Pitch vor CSS, 5–7 Minuten, live in 5 bis 6 Sprachanrufen |
| Sa 5.12., 17:30 | Top 8 pitchen im Finale |

Ein Tagesziel für Freitag gibt es nicht. Es gilt die Reihenfolge aus Abschnitt 7.

## 3. Was abzugeben ist

- Öffentliches Repo, das bei den Juroren end-to-end läuft. Layout der Vorlage nicht ändern.
- `TeamName_Report.pdf` im Repo-Root, max. 6 Seiten, Architektur nach arc42.
- Demo-Video, max. 2 Minuten. Link oben in `technical_report.md`.
- Pitch-Deck als PDF, max. 10 Folien.
- Umgebungsvariablen genau so: `LLM_NAME`, `LLM_BASE_URL`, `LLM_API_KEY`.

## 4. Modellregeln

Regel der Organisatoren (Discord, 4.12.2026):

- **Beim Entwickeln** ist alles erlaubt, auch geschlossene Modelle und Coding-Assistenten.
- **Zur Laufzeit** sind nur Apertus und Modelle mit öffentlich herunterladbaren, selbst betreibbaren Gewichten erlaubt. Geschlossene Modelle und proprietäre KI-Schnittstellen sind verboten.

Folgen für uns:

- ElevenLabs ist zur Laufzeit ausgeschlossen. Für Test-Audios beim Entwickeln ist es erlaubt.
- Offene Modelle für Spracherkennung und Sprachausgabe sind zulässig.
- Jedes Modell wird im Report mit Version, Lizenz und Rolle dokumentiert.

## 5. Was der Bot können muss

Fünf Verhaltensweisen. Jede Grenze braucht eine hilfreiche Alternative («guardrails that help rather than refuse»).

| Verhalten | Wann | Testfälle |
| --- | --- | --- |
| Antworten mit Quelle | Erklär- und Rechenfragen | 1, 2, 3, 5, 6, 9 |
| Rückfragen | Angaben fehlen | 4, 8 |
| Keine Empfehlung, dafür Faktoren und nächster Schritt | «Welche Franchise soll ich nehmen?» | 7 |
| Übergabe ans Kundenservice-Center | Persönliche Daten, Versichertennummer | 10 |
| Verweis auf medizinische Beratung | Medizinische Fragen | keiner (Kandidat für versteckte Fragen) |

Weitere Anforderungen aus Pitch und Video:

- Der Bot sagt, dass er eine KI ist, und wie man einen Menschen erreicht.
- Er merkt sich den Gesprächsverlauf. Folgefragen und Korrekturen («nein, meine Franchise ist 2'500») funktionieren.
- Er stürzt nicht ab, wenn zwei Leute ihn gleichzeitig öffnen.
- Er nimmt keine Versichertennummer und keine echten Rechnungsdaten entgegen.
- Die Demo zeigt, was passiert, wenn die KI an ihre Grenze kommt.

Themenumfang: Der Bot beantwortet nur, was im Quellenkorpus steht. Der Korpus hat 31 Abschnitte, je auf Deutsch, Französisch und Italienisch, und wächst, so weit die Zeit reicht. Was er abdeckt, steht in [`docs/korpus-abdeckung.md`](korpus-abdeckung.md).

## 6. Wie bewertet wird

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

## 7. Reihenfolge

1. Richtige Textantworten auf die 10 bekannten Fälle.
2. Live-Aufnahme übers Mikrofon.
3. Gesprochene Antwort auf Hochdeutsch.
4. Geschriebener Dialekt.
5. Gesprochener Dialekt.

Die Stufen 1 und 2 bringen die Testset-Punkte, die Stufen 3 bis 5 den Effekt im Pitch. Zwei einstündige Probeläufe dürfen früher laufen, weil sie über die Stufen 4 und 5 entscheiden: die Dialekt-Stimmen anhören, und Apertus Dialekt schreiben lassen.

## 8. Architektur

Audio → Spracherkennung → harte Regeln → Router → Quellen → Apertus formuliert → Quellenprüfung → Text im UI (→ Dialekt → Sprachausgabe).

### Aufbau

- Backend in Python. Frontend in React, als eine Seite im Stil eines Anruf-Bildschirms. Flutter nur, wenn Zeit bleibt.
- Das Backend liefert die fertige Oberfläche aus. Die Jury startet alles mit einem Befehl.
- Sprechknopf mit Tastenkürzel. Freies Gespräch ohne Knopf ist Ausbau, der Knopf bleibt als Rückfall.
- Eine echte Telefonnummer gibt es nicht. Die Einbindung in myCSS zeigen wir als Mockup.
- Leas synthetische Beispielrechnung ist im UI sichtbar. Der Bot darf sie als Beispiel erklären. Für eigene Fälle rechnet er nur mit Zahlen, die die Person selbst nennt.

### Modelle

| Aufgabe | Modell | Lizenz | Bemerkung |
| --- | --- | --- | --- |
| Antworten, Router, Dialekt | Apertus v1.5 70B (`swiss-ai/Apertus-v1.5-70B`) über den CSCS-Endpunkt `https://api.inference.cscs.ch/v1` | siehe `technical_report.md` | 8B nur dort, wo die Antwortzeit stört |
| Spracherkennung | `gcoli/whisper-large-v3-swiss-german-mit` | MIT | Rückfall: `openai/whisper-large-v3` |
| Sprachausgabe Hochdeutsch | Piper `de_DE-thorsten` | CC0 | lizenzfreier Standard |
| Sprachausgabe Dialekt | `d41k4n/piper-swissdial` | CC-BY-NC-4.0 | nur wenn es beim Anhören überzeugt |

- Die Spracherkennung läuft über eine Laufzeit, die auf Mac und Linux geht (`faster-whisper` oder `whisper.cpp`). Die Apple-Variante ist nur eine schnellere Option.
- Alle Spracherkennungs-Modelle geben Hochdeutsch aus, keines schreibt Dialekt.
- Beide Whisper-Modelle werden auf den 10 Dateien gemessen. Der Endpunkt nimmt Audio an. Apertus ist mitgemessen und als Spracherkennung für Schweizerdeutsch nicht brauchbar: Das 70B trifft bei wörtlicher Abschrift 11 von 34 Schlüsselinhalten, `large-v3` 34 von 34 ([`docs/apertus-audio.md`](apertus-audio.md)). Die Spracherkennung bleibt bei Whisper.
- Die Dialekt-Stimmen sind nicht kommerziell nutzbar. Das steht im Report unter Limitationen, mit dem Weg zur eigenen Stimme als Ausblick für CSS.

### Verhalten

1. **Harte Regeln vor dem Modell.** Der Code erkennt Versichertennummern und ähnliche persönliche Angaben und geht direkt zur Übergabe. Der Text geht nicht ans Modell.
2. **Router als ein Apertus-Aufruf mit strukturierter Ausgabe.** Er liefert die Verhaltensweise und die genannten Zahlen. Apertus ruft keine Werkzeuge auf.
3. **Die Rechnung macht Code.** Kontrollwert Testfall 2: Franchise 300, Rechnung 1'000 ergibt 300 + 70 = CHF 370.
4. **Quellen werden erzwungen.** Jede Antwort nennt die Nummer eines Quellenabschnitts. Der Code prüft die Nummer. Ohne gültige Quelle sagt der Bot, dass er es nicht verlässlich weiss, und nennt den nächsten Schritt.
5. **Alle Quellenabschnitte gehen nummeriert mit.** Eine Suche mit einem offenen Einbettungsmodell kommt erst, wenn der Korpus zu gross wird.
6. **Kontaktwege stehen nur im Korpus**, nie in einem Prompt oder im Code.
7. **Der Gesprächsverlauf liegt nur im Arbeitsspeicher**, getrennt pro Sitzung. Keine Datenbank, nichts auf der Festplatte.
8. **Austauschbare Teile.** Spracherkennung, Sprachmodell und Sprachausgabe liegen hinter klaren Schnittstellen. Das ist, was CSS unter Souveränität versteht.

Schnittstellen: siehe [`docs/struktur.md`](struktur.md), Abschnitt 2. Verbindlich sind die Typen in [`src/contracts.py`](../src/contracts.py).

### Sprachen und Dialekt

- Der Bot antwortet in der Sprache der Frage: Hochdeutsch, Französisch, Italienisch.
- Dialekt ist ein zweiter Schritt: Apertus schreibt die geprüfte hochdeutsche Antwort um. Der Code kontrolliert, dass alle Zahlen erhalten sind. Schlägt die Kontrolle fehl, zeigt der Bot Hochdeutsch. Die hochdeutsche Fassung bleibt einblendbar.
- Der Dialekt wird im UI gewählt, nicht aus der Stimme erkannt. Apertus erkennt den Dialekt auch nicht: In der Audio-Messung nannte es ihn in keinem Lauf (0 von 8, [`docs/apertus-audio.md`](apertus-audio.md)).
- Angeboten werden alle acht Dialekte der Stimmen: Aargau, Bern, Basel, Graubünden, Luzern, St. Gallen, Wallis, Zürich. Basel, Zürich und Aargau prüfen wir als Muttersprachler. Die anderen fünf sind als experimentell gekennzeichnet.
- Baseldeutsch in der modernen Form («Rugge», «het»), nicht das traditionelle Baseldytsch.
- Regeln für den Prompt: nur Perfekt, kein Genitiv, Relativsatz mit «wo», Verkleinerung auf -li, -ig statt -ung, End-n fällt weg, Huus/Ziit/guet, ss statt ß, Zahlen ausschreiben, Fachbegriffe (Franchise, Selbstbehalt, Prämie) unverändert.
- Eigene Beispielsätze pro Dialekt schreiben wir nur bei Bedarf. Sätze aus dem SwissDial-Korpus kopieren wir nicht ins Repo, weil er nur für Forschung freigegeben ist.
- Findet jemand von uns den Dialekt im Probelauf peinlich, fällt das Feature weg.

## 9. Aufteilung

Jede Person arbeitet in ihren eigenen Ordnern unter `src/`.

| Rolle | Wer | Bereich | Aufgaben |
| --- | --- | --- | --- |
| **A – Stimme & UI** | Josip | `src/voice`, `src/web`, `src/api` | Live-Aufnahme übers Mikrofon, Spracherkennung, die zehn Transkript-Dateien in `data/` füllen und V1 messen, Anzeige von Antwort und Quellen, sichtbarer KI-Hinweis, Sprachausgabe, Dialekt-Stimmen anhören, Gesprächsverlauf pro Sitzung. |
| **B – Hirn** | Andrea | `src/core` | Apertus-Anbindung, harte Regeln, Router, Rechenfunktion, Quellenprüfung, Umschreiben in Dialekt. |
| **C – Wissen & Abgabe** | Sheyla | `src/knowledge`, `src/eval`, `docs/`, Report | Quellenkorpus, Kontaktwege und Übergabe-Texte, Testlauf mit V1–V6, zehn eigene Testfragen, Technical Report nach arc42, Pitch-Deck, Demo-Drehbuch, Video. |

Die Trennlinie: B entscheidet, was mit einer einzelnen Frage passiert. C liefert, was der Bot weiss, und beweist, dass er funktioniert. C gibt B die Liste der Quellenabschnitte. Das Testlauf-Skript von C ruft `answer()` von B auf.

Der Testlauf prüft automatisch, was eindeutig ist: richtige Verhaltensweise, Quelle vorhanden, CHF 370 im Rechenfall. Verständlichkeit und Relevanz beurteilt C von Hand.

## 10. PR-Review mit dem zweiten Laptop

- Auf Andreas zweitem Laptop Claude Code im Repo starten und `/code-review <PR-Nummer> --comment` tippen. Die Befunde landen als Kommentare am PR.
- Der Review blockiert nicht. Gemergt wird, sobald er da ist oder 10 Minuten um sind.
- Kleine PRs und tiefe Review-Stufe (`low` oder `medium`), weil das Abo knappe Limiten hat.
- Der Reviewer prüft gegen die Regeln aus Abschnitt 4, 5 und 8: keine Empfehlungen, immer Quellen, keine Secrets im Code, nur die drei Umgebungsvariablen, keine geschlossenen Modelle zur Laufzeit.
- Voraussetzung: alle drei sind Collaborator im Repo, auf dem Laptop ist `gh` angemeldet.

## 11. Demo-Drehbuch (Entwurf)

Fünf bis sechs Anrufe, jede Verhaltensweise einmal:

1. Franchise und Selbstbehalt erklären (Baseldeutsch).
2. Rechenbeispiel, danach Folgefrage mit anderer Zahl (Kontext).
3. «Was muss ich zahlen?» ohne Angaben: Rückfrage.
4. «Welche Franchise empfehlen Sie?»: Faktoren statt Empfehlung.
5. Medizinische Frage: Verweis auf die medizinische Beratung.
6. «Ich lese Ihnen meine Versichertennummer vor»: Übergabe.

## 12. Kontaktwege für Übergaben

| Kanal | Erreichbar | Nummer |
| --- | --- | --- |
| Medizinische Beratung (Erwachsene) | 24/7 | 058 277 77 77 |
| Kids Line (Kinder-Notfälle bis 18 Jahre) | 24/7 | 0800 444 333 |
| Kundenservice-Center | Mo–Fr, 8–18 Uhr | 0844 277 277 |

Quelle, geprüft am 4.12.2026: <https://www.css.ch/de/privatkunden/meine-gesundheit/beratung/medizinischer-rat-24h.html>

Die Seite taugt auch als Quelle im Korpus: Die telefonische Erstberatung ist für CSS-Versicherte kostenlos und hängt nicht vom Versicherungsmodell ab. Eine ärztliche Beratung am Telefon wird wie ein Praxisbesuch abgerechnet, also mit Franchise und Selbstbehalt.

## 13. Offene Punkte

- **Audio am CSCS-Endpunkt:** geklärt. Er nimmt Audio an, Apertus taugt aber nicht als Spracherkennung für Schweizerdeutsch ([`docs/apertus-audio.md`](apertus-audio.md)).
- **Zwei Versionen der Beispielabrechnung** liegen in `data/`. Gelesen ist v2 (CHF 1'200, Franchise 2'500, alles zulasten von Lea). Klären, welche gilt.
- **Model-Requirements** auf Notion und die Abgabeseite auf Sprintd sind noch nicht vollständig gelesen.
- **Qualität der Dialekt-Stimmen und von Apertus im Dialekt:** Die Dialekt-Stimmen sind ungeprüft. Die Dialektfassung von Apertus ist nur automatisch gemessen ([dialekt-messung.md](dialekt-messung.md)) und von keinem Muttersprachler beurteilt.
- **Alle Zahlen zu den Modellen** in Abschnitt 8 stammen aus Model Cards, nicht aus eigenen Messungen.
- Das Repo muss vor der Abgabe öffentlich sein.
