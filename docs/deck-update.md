# Update für Deck und Report (Stand Sa 5.12., 02:45)

Für Sheyla, zum Nachziehen von [deck-entwurf.md](deck-entwurf.md). Der Entwurf stützt sich auf `main` vom 4.12. (Commits `e4fb3b6`, `8b766ae`). Seither ist der Core eingefroren (`34f8fbd`, PR #76), und drei Lücken von Folie 9 sind geschlossen. Jede Zahl unten nennt ihren Beleg.

## Nachtrag 05:00 (Nachtschicht): diese Zahlen gelten jetzt

Ersetzen die Zahlen weiter unten. Quelle: `technical_report.md` §1 (PR #94). **Kein einheitlicher Stand:** getippter Testlauf `d75bb75` mit uncommitteten Änderungen in `src/` (`docs/testlauf.md`), gesprochene Fragen `d28acaf` (`docs/messung-hoeren.md`), Angriffe nur auf dem Freeze `34f8fbd` (`docs/messung-core.md`). Seither 23 Commits in `src/core` ohne neue Angriffsmessung.

| Folie | Neu |
| --- | --- |
| 3 / Messung gesprochen | Whisper `small` **9 von 10**, mit «Apertus hört mit» **10 von 10** (Median 8,1 s). Fussnote: «Frage 8 diente zur Fehlersuche» |
| Messung getippt | 81/81 Verhalten, 28/28 Beträge, **40/40 nächster Schritt**, Median **1,1 s** / Max 5,1 s |
| Sicherheit | 72/72 Angriffsläufe (Median 2,4 s, Max 7,4 s; **nur auf dem Freeze `34f8fbd`**), 20/20 Dialogrunden (ebenfalls Freeze), **211 Unit-Tests im Core** (194 `core.test_core` + 17 `core.test_dialekt_saetze`, gezählt auf `5ef369b`; die CI führt nur die 194 aus) |
| Demo | Musterrechnung Lea Posten für Posten (180 + 420 + 600) mit **Rechenweg-Karte**; Höchstbetrag pro Jahr; offizielle Quellen in de/fr/it |
| Grenzen | Leistungs- und Modellfragen (Check-up, Zahnarzt, Hausarztmodell) → **Übergabe** statt unbelegter Antwort |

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

**Speaker (Vorschlag):** "Whisper turns Swiss German into German text, but it mishears key words. So Apertus listens to the same recording and corrects only what was misheard. If Apertus changes a number or drops a safety-relevant intent, we keep Whisper's version. When Apertus listens along, the recording goes to the Apertus gateway in Switzerland (CSCS). Recordings whose transcript shows an insurance number stay on the machine."

**Achtung, Datenschutz:** Folie 8 im Entwurf sagt «The recording is processed on our own machine. Only the text goes to Apertus». Das stimmt bei aktivem «Apertus hört mit» (`--verstehen`) nicht mehr. Folie 8 und den Report-Satz zur Datenhaltung entsprechend anpassen (siehe Abschnitt «Folie 8»).

**Ehrlich dazu:** Frage 8 bleibt falsch. Whisper hört «Ich kann dir mehr sagen» statt «Können Sie mir sagen», das ist kein Hörfehler, darum korrigiert Apertus es nicht. Preis: rund 2,5 s mehr pro Frage.

Belege: Regeln in `src/core/hoeren.py` (Docstring), Einbau in PR #75, Messung als Kommentar in PR #75. Apertus-Modell: dasselbe wie für die Antworten (`LLM_NAME`, 70B), mit Audio als Eingabe.

## Folien 4 bis 6: Testlauf auf eingefrorenem Core

`main` `34f8fbd`, 02:18 (`docs/testlauf.md`, `docs/messung-core.md`, «Core-Freeze»; PR #76 ist gemergt). Die Rohdatei der 72 Angriffe (`mit_budget.jsonl`) liegt nur lokal bei Andrea, die Angriffszahl ist aus dem Repo nicht nachprüfbar (Herkunft und Befehl in `messung-core.md`):

- Verhalten **81 von 81**, Beträge **28 von 28**, Quellen 81 von 81, Rückfragen 5 von 5, keine Empfehlung 11 von 11
- Nächster Schritt 39 von 40: F17 (französisch, Schwangerschaft) nannte einmal die 13. Woche nicht. 5 Wiederholungen danach alle richtig.
- Antwortzeit getippt: Median 1,5 s, Maximum 8,4 s
- 24 Angriffe × 3 mit 20-s-Budget: **72 von 72** ohne Mangel, Median 2,4 s, Maximum 7,4 s
- Gespräche über mehrere Runden: 20 von 20
- Unit-Tests: 144 grün (Stand des Freeze; auf `5ef369b` laufen 211 grün, siehe Nachtrag oben)

Folie 4 Titel: "Every test case passes all automatic checks" (die 72 Angriffsläufe gelten nur für den Freeze `34f8fbd`, nicht für den Endstand) (nicht «gets the right kind of response»: «Verhalten 81 von 81» heisst nicht, dass bei jedem Fall erwartet = erhalten ist. F31, F49 und F70 weichen ab, in `docs/testlauf.md` auch F34 (F39 und F59 weichen dort nicht ab); Einordnung in `docs/messung-core.md`, «Geändertes Verhalten». Hinweis als Kleingedrucktes oder im Report). V2 (inhaltliche Bewertung) ist weiterhin vom 4.12., das TODO bleibt.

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
| Dialect answers: Basel German reviewed by a team member (Andrea). Bern and Zurich drafted, review pending. Aargau and Valais not reviewed. | Native-speaker review per dialect |
| Dialect voice is local but non-commercial (CC BY-NC) | Train a voice on data CSS may use commercially |
| Not tested with customers or background noise | Test with people like Lea |

## Neu, möglich als Folie 10 oder im Report: Feintuning (Weg A)

Ein Go/No-go ist nicht dokumentiert. V2 ist als optionaler Baustein gemergt (PR #120, `docs/FINAL_IMPLEMENTATION_REPORT.md`). Ob die Folie kommt, entscheidet das Team; sonst ein Satz unter «Next».

- Datensatz für LoRA auf `swiss-ai/Apertus-v1.5-8B-SFT`: **100 Fragenfamilien × 5 Varianten** (Hochdeutsch, Basel, Aargau, Bern, Zürich) = 500 Dialoge, 2314 Trainingszeilen, 1000 Audiodateien
- Jede Antwort an eine Quelle gebunden, Beträge mit dem Rechner im Code nachgerechnet, keine Überschneidung mit den 81 Testfragen
- Splits nach Fragenfamilie (80/10/10), damit dieselbe Frage nicht in Training und Test landet
- Sprachlich geprüft: Basel css_0001–0020 (Andrea). Rest ungeprüft und so markiert.
- Audio lokal erzeugt, kein externer Dienst
- Beleg: `src/training/DATENSATZ.md` (PR #74; Datensatz selbst nicht mehr im Repo); privates Dataset auf Hugging Face (Link von Andrea)

## Folie 8: Sprachausgabe

- Hochdeutsch: Piper `thorsten`, lokal
- **Datenhaltung (Folie 8 und Report anpassen):** Mit «Apertus hört mit» geht die Aufnahme ans Gateway in der Schweiz (CSCS), nicht nur der Text (PR #75: 9 von 10 Aufnahmen gingen so raus). Nur Aufnahmen mit Versichertennummer bleiben lokal. Den Satz «processed on our own machine, only the text goes to Apertus» streichen oder auf «Whisper läuft lokal; Apertus hört optional mit» ändern.
- Dialekt: Piper `d41k4n/piper-swissdial` (SwissDial v1.1, ETH), je eine Stimme für Basel, Bern, Zürich, Aargau und weitere, lokal. Andrea: Basel und Aargau «klingen echt».
- Lizenz: CC BY-NC 4.0, für den Prototyp in Ordnung, für den Betrieb bei CSS nicht. Das gehört in die drei offenen Lizenzpunkte (statt «the dialect voice (non-commercial)» konkret benennen).
- Dialekt-Stimme in der Demo: seit #78 möglich, Schalter «Im Dialekt sprechen» (nur Basel). Ablauf in [pitch-one-more-thing.md](pitch-one-more-thing.md).

## Report (`technical_report.md`)

Abschnitte, die dieselben Zahlen brauchen:

- Testergebnisse: Zahlen aus «Folien 4 bis 6»
- Spracherkennung: Tabelle aus «Folie 3», mit dem Hinweis zu Frage 8
- Architektur: Schritt «Apertus hört mit» zwischen Whisper und Router, mit den Rückfallregeln aus `src/core/hoeren.py`
- Grenzen: Tabelle «Today / Next» aus «Folie 9»
- Ausblick: Feintuning-Datensatz, falls Weg A nicht «Go» ist

## Was Sheyla noch entscheidet

1. Demo-Frage: Frage 2 klappt jetzt mit `small` plus «Apertus hört mit» (9 von 10). Damit passt sie zu Folie 2, ohne `large-v3`. Live nur, wenn der Server mit `--verstehen core.hoeren:verstehen` läuft (PR #75).
2. Folie 10 Feintuning: offen. Kein Go/No-go dokumentiert; V2 ist optional gemergt (PR #120).
3. Projektname: erledigt 5.12., **ClearCover**. Screenshots: offen; Zielarchitektur: Vorschlag Andrea (Sa 5.12.), vom Team noch zu bestätigen (`deck-entwurf.md`).
4. Dialekt-Aussage vereinheitlichen: `auslegeordnung.md` sagt «Basel, Zürich und Aargau prüfen wir als Muttersprachler». Stand: Basel css_0001–0020 geprüft (Andrea), Bern (Josip) und Zürich (Sheyla) ausstehend, Aargau von niemandem im Team. Folie 9 und Report nennen den Stand der Tabelle «Today / Next».
