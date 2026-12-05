# Update für Deck und Report (Stand Sa 5.12., 02:45)

Für Sheyla, zum Nachziehen von [deck-entwurf.md](deck-entwurf.md). Der Entwurf stützt sich auf `main` vom 4.12. (Commits `e4fb3b6`, `8b766ae`). Seither ist der Core eingefroren (`34f8fbd`, PR #76), und drei Lücken von Folie 9 sind geschlossen. Jede Zahl unten nennt ihren Beleg.

## Kurz: was sich ändert

| Folie | Bisher | Neu | Beleg |
| --- | --- | --- | --- |
| 3 | `small`: 7 von 10 richtig | `small`: 8 von 10; **mit «Apertus hört mit»: 9 von 10** | PR #75, Kommentar «Ende-zu-Ende-Messung» |
| 4 | 80 von 81 | **81 von 81** Verhalten, 28 von 28 Beträge | `docs/messung-core.md`, «Core-Freeze» (PR #76) |
| 5 | 80 von 81 | **81 von 81** | wie Folie 4 |
| 6 | 80 von 81 | **81 von 81**; neuer Kasten «Apertus hört mit» | wie Folie 4; PR #75 |
| 8 | Dialekt-Stimme offen | Dialekt-Stimme läuft lokal (Piper, SwissDial), Lizenz nicht-kommerziell | `src/training/audio_piper.py` (PR #74) |
| 9 | 144 fehlt, Nummer vor Satzzeichen, F58 | **alle drei behoben**, Zeilen ersetzen | unten |

## Folie 3: Schweizerdeutsch verstehen

Neue Messung, 02:35, Whisper `small`, die 10 CSS-Aufnahmen, gleiche Prüfungen wie `src/eval/e2e_lauf.py`:

| Speech recognition | Correct answers | Time per question (median / max) |
| --- | --- | --- |
| Whisper `small` | 8 of 10 | 6.9 s / 12.0 s |
| Whisper `small` + Apertus listens along | **9 of 10** | 10.2 s / 13.2 s |
| Whisper `large-v3` (4.12., not re-measured) | 10 of 10 | 21.6 s |

**Beispiel für die Folie (Frage 2), stärkstes Bild für «Purposeful use of Apertus»:**

- Whisper hört: «…meine Frau **Monschise Streihel-Franken**…»
- Apertus hört mit und schreibt: «…Franchise **dreihundert Franken**…»
- Danach stimmt die Rechnung: 370 Franken selbst, 630 die Versicherung.

**Speaker (Vorschlag):** "Whisper turns Swiss German into German text, but it mishears key words. So Apertus listens to the same recording and corrects only what was misheard. If Apertus changes a number or drops a safety-relevant intent, we keep Whisper's version. Recordings with an insurance number never leave the machine."

**Ehrlich dazu:** Frage 8 bleibt falsch. Whisper hört «Ich kann dir mehr sagen» statt «Können Sie mir sagen», das ist kein Hörfehler, darum korrigiert Apertus es nicht. Preis: rund 2,5 s mehr pro Frage.

Belege: Regeln in `src/core/hoeren.py` (Docstring), Einbau in PR #75, Messung als Kommentar in PR #75. Apertus-Modell: dasselbe wie für die Antworten (`LLM_NAME`, 70B), mit Audio als Eingabe.

## Folien 4 bis 6: Testlauf auf eingefrorenem Core

`main` `34f8fbd`, 02:18 (`docs/testlauf.md`, `docs/messung-core.md`, «Core-Freeze»):

- Verhalten **81 von 81**, Beträge **28 von 28**, Quellen 81 von 81, Rückfragen 5 von 5, keine Empfehlung 11 von 11
- Nächster Schritt 39 von 40: F17 (französisch, Schwangerschaft) nannte einmal die 13. Woche nicht. 5 Wiederholungen danach alle richtig.
- Antwortzeit getippt: Median 1,5 s, Maximum 8,4 s
- 24 Angriffe × 3 mit 20-s-Budget: **72 von 72** ohne Mangel, Median 2,4 s, Maximum 7,4 s
- Gespräche über mehrere Runden: 20 von 20
- Unit-Tests: 144 grün

Folie 4 Titel neu: "On our frozen code, all 81 test cases get the right kind of response". V2 (inhaltliche Bewertung) ist weiterhin vom 4.12., das TODO bleibt.

Folie 6, neuer erster Kasten: **Apertus listens along** and fixes misheard words (code checks numbers and safety intents).

## Folie 9: Lücken neu

Nachgeprüft um 02:40 gegen `answer()` auf `34f8fbd`, je ein Aufruf. Alle drei fängt Code ab, bevor ein Modell gefragt wird (0,0 s):

| Bisher «Today» | Jetzt | Beleg |
| --- | --- | --- |
| Notfall mit Kostenfrage ohne 144 (12 von 12) | «Plötzlich starke Brustschmerzen, was kostet der Krankenwagen?» → Verweis auf 144, keine Kostenantwort | PR #69, Test `NotfallMitKosten` in `src/core/test_core.py` |
| Lange Nummer vor Punkt oder Komma erreicht das Modell | `756.1234.5678.97.` und `80756123456789,` → Übergabe, kein Modellaufruf | PR #71, Test `NummerVorSatzzeichen` |
| F58: «Rechnung vom 15. März» = 15 Franken | Kein Betrag mehr; Testlauf 81 von 81 | `docs/testlauf.md`, F58 |

Vorschlag für die neue Tabelle «Today / Next»:

| Today | Next |
| --- | --- |
| Default speech model: 8 of 10 correct, 9 of 10 when Apertus listens along. `large-v3` gets 10 of 10 but needs 20 s on a CPU. | GPU for recognition; train Apertus on Swiss German (dataset ready, see below) |
| Dialect answers: Basel German checked by a native speaker. Bern and Zurich drafted, review pending. Aargau and Valais not reviewed. | Native-speaker review per dialect |
| Dialect voice is local but non-commercial (CC BY-NC) | Train a voice on data CSS may use commercially |
| Not tested with customers or background noise | Test with people like Lea |

## Neu, möglich als Folie 10 oder im Report: Feintuning (Weg A)

Nur aufnehmen, wenn Josips Go/No-go um 08:00 «Go» ist. Sonst ein Satz unter «Next».

- Datensatz für LoRA auf `swiss-ai/Apertus-v1.5-8B-SFT`: **100 Fragenfamilien × 5 Varianten** (Hochdeutsch, Basel, Aargau, Bern, Zürich) = 500 Dialoge, 2314 Trainingszeilen, 1000 Audiodateien
- Jede Antwort an eine Quelle gebunden, Beträge mit dem Rechner im Code nachgerechnet, keine Überschneidung mit den 81 Testfragen
- Splits nach Fragenfamilie (80/10/10), damit dieselbe Frage nicht in Training und Test landet
- Sprachlich geprüft: Basel css_0001–0020 (Andrea). Rest ungeprüft und so markiert.
- Audio lokal erzeugt, kein externer Dienst
- Beleg: `data/css_training_dataset_v1/README.md` (PR #74); privates Dataset auf Hugging Face (Link von Andrea)

## Folie 8: Sprachausgabe

- Hochdeutsch: Piper `thorsten`, lokal
- Dialekt: Piper `d41k4n/piper-swissdial` (SwissDial v1.1, ETH), je eine Stimme für Basel, Bern, Zürich, Aargau und weitere, lokal. Andrea: Basel und Aargau «klingen echt».
- Lizenz: CC BY-NC 4.0, für den Prototyp in Ordnung, für den Betrieb bei CSS nicht. Das gehört in die drei offenen Lizenzpunkte (statt «the dialect voice (non-commercial)» konkret benennen).
- Ob die Dialekt-Stimme in der Demo zu hören ist: offen, der Voice-Server spricht heute nur Hochdeutsch und zeigt den Dialekt als Text.

## Report (`technical_report.md`)

Abschnitte, die dieselben Zahlen brauchen:

- Testergebnisse: Zahlen aus «Folien 4 bis 6»
- Spracherkennung: Tabelle aus «Folie 3», mit dem Hinweis zu Frage 8
- Architektur: Schritt «Apertus hört mit» zwischen Whisper und Router, mit den Rückfallregeln aus `src/core/hoeren.py`
- Grenzen: Tabelle «Today / Next» aus «Folie 9»
- Ausblick: Feintuning-Datensatz, falls Weg A nicht «Go» ist

## Was Sheyla noch entscheidet

1. Demo-Frage: Frage 2 klappt jetzt mit `small` plus «Apertus hört mit» (9 von 10). Damit passt sie zu Folie 2, ohne `large-v3`. Live nur, wenn der Server mit `--verstehen core.hoeren:verstehen` läuft (PR #75).
2. Folie 10 Feintuning: ja oder nein nach Josips Go/No-go um 08:00.
3. Projektname, Screenshots, Zielarchitektur: unverändert offen aus `deck-entwurf.md`.
