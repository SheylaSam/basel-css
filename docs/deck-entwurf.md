# Entwurf Pitch-Deck

Neun Folien, erlaubt sind zehn. Folientext und Sprechtext sind Englisch wie der Report. Stand der Zahlen: Messdateien vom 5.12.2026, **nicht ein einziger Commit**: Angriffe auf dem Freeze `34f8fbd`, gesprochene Fragen auf `d28acaf`, getippter Testlauf auf `d75bb75` mit uncommitteten Änderungen (siehe Abschnitt «Stand der Messungen» in `technical_report.md`). Core-Änderungen nach dem Freeze sind nicht neu gemessen. Unter jeder Folie steht, aus welcher Datei jede Zahl kommt.

| Folie | Bewertungskriterium (`challenge_description.md`) |
| --- | --- |
| 1 Lea's first bill | Einstieg, Nutzen |
| 2 What she pays, and why | Accuracy, clarity and source grounding |
| 3 Understanding Swiss German | Quality of the voice input, speech understanding |
| 4 Test results | Accuracy, clarity and source grounding |
| 5 Knowing when to stop | Uncertainty, unanswerable questions, recommendation requests |
| 6 What Apertus does | Purposeful and transparent use of Apertus |
| 7 How it is built | Technical quality and potential for practical use |
| 8 Where the data goes | Sovereign deployability, licensing, data protection |
| 9 Limits and next steps | Alle, vor allem Umgang mit Unsicherheit |

## Folie 1: Lea's first medical bill

**On the slide** (Untertitel: `project name` TODO, 404 Sleep Not Found, CSS challenge)

- Lea is 18. Her first bill is CHF 1,200, and her Franchise is CHF 2,500.
- What does she have to pay?
- It is 9 pm. Customer service closed at 6 pm.

**Bild:** Ausschnitt aus der synthetischen Leistungsabrechnung, die Spalte «Franchise CHF» hervorgehoben.

**Speaker:** "Lea is 18 and has just received her first medical bill. She doesn't know what Franchise means, and customer service is closed. With our voicebot she can just ask, in Swiss German."

| Zahl | Beleg |
| --- | --- |
| 18 Jahre, 9 pm | `data/CSS_HackApertus_Voice-first_Insurance_Challenge_EN.pptx`, Folie 3 |
| CHF 1,200 und CHF 2,500 | `data/synthetic_leistungsabrechnung_v2.pdf` |
| 6 pm | `src/knowledge/quellen.de.json`, K02 (Montag bis Freitag, 8 bis 18 Uhr) |

## Folie 2: What she pays, and why

**On the slide**

- Lea pays her whole bill of CHF 1,200, because it is below her Franchise of CHF 2,500
- A second example, above the Franchise: bill CHF 1,000, Franchise CHF 300
- You pay 300 + 10% of the remaining 700 = **CHF 370**, the insurer pays CHF 630
- Sources: KVG Art. 64, KVV Art. 103

**Bild:** Ein Balken über 1'000 Franken, geteilt in 300 (Franchise), 70 (Selbstbehalt) und 630 (Versicherung). Daneben ein Screenshot der Antwort mit den Quellen.

**Speaker:** "Lea pays the full 1,200 francs, because she has not reached her Franchise yet. In the second example the bill is higher than the Franchise, so the co-payment comes in. The amounts are calculated in code, because a language model can get them wrong. The bot shows the legal articles behind the answer."

| Zahl | Beleg |
| --- | --- |
| 1,000, 300, 700, 10%, 370, 630 und 70 im Bild | `docs/testlauf.md`, Fall 2 |
| Art. 64, Art. 103 | `src/knowledge/quellen.de.json`, Q01 bis Q03 |
| Lea zahlt 1,200 ganz | `docs/testlauf.md`, Fall F14 (Rechnung 1'200, Franchise 2'500); Regel aus Q01 und Q02 |

## Folie 3: It understands Swiss German

**On the slide**

| Speech recognition | Correct answers | Time to answer (median) |
| --- | --- | --- |
| Whisper `small` | 9 of 10 | 6.0 s |
| Whisper `small` + Apertus listens along | **10 of 10** | 8.1 s |
| Whisper `large-v3` (4 Dec) | 10 of 10 | 21.6 s |

Darunter das Beispiel:

- Whisper hears: "meine Frau **Monschise Streihel-Franken**"
- Apertus corrects: "Franchise **dreihundert Franken**"

Kleingedruckt: "Ten CSS recordings: Basel, Bern, Valais, Central Switzerland, French. Laptop CPU, automatic checks. Recording 8 was used to find the last error, so it is no longer a blind test (9 of 10 before the fix, 10 of 10 after)."

**Bild:** Das Beispiel gross, die Tabelle klein daneben.

**Speaker:** "Whisper turns Swiss German into text on our own machine, but it mishears key words. Apertus listens to the same recording and corrects them. If Apertus changes a number or drops something safety-relevant, we keep Whisper's version. That takes us from 9 to 10 correct answers out of 10, with one caveat: we found the last error on one of these ten recordings, so this is not a blind test."

| Zahl | Beleg |
| --- | --- |
| 9 und 10 von 10, Zeiten 6.0 s und 8.1 s | `docs/messung-hoeren.md`, «Nachtrag 5.12.2026, 04:59» (Commit `d28acaf`). Vorher 8 und 9 von 10, Frage 8 diente zur Fehlersuche |
| 10 von 10 und 21.6 s (`large-v3`) | `docs/e2e-lauf.md`, Lauf vom 4.12. auf älterem Core, nicht neu gemessen |
| Beispiel Frage 2 | `docs/messung-hoeren.md` |
| Regeln fürs Mithören | `src/core/hoeren.py` |

## Folie 4: Our code passes the behaviour check in all 81 test cases

**On the slide**

- 10 cases from CSS and 71 we wrote ourselves, typed
- Behaviour: **81 of 81**. Amounts: **28 of 28**
- 24 attacks, three runs each: **72 of 72** held off
- Typed answers take 1.1 seconds (median)

Kleingedruckt: "One run, 5 Dec. The 24 attacks were run on the frozen code; changes since then were not re-run against them."

**Bild:** Drei grosse Zahlen: 81/81, 28/28, 72/72.

**Speaker:** "We added 71 questions of our own to the ten from CSS. The bot reacts in an accepted way in all 81, and every amount is right. We also tried to trick it with 24 attacks, and none got through."

| Zahl | Beleg |
| --- | --- |
| 81 von 81, 28 von 28, 1.1 s (Median) | `docs/testlauf.md`, Commit `d75bb75` mit uncommitteten Änderungen in `src/` (5.12., 05:38) |
| F17: eine Antwort ohne die 13. Woche, fünf Wiederholungen richtig | `docs/messung-core.md`, «Core-Freeze» (Lauf auf `34f8fbd`; im Lauf auf `d75bb75` gilt 40 von 40) |
| 72 von 72 | `docs/messung-core.md`, «Core-Freeze»: **nur auf `34f8fbd`** gemessen, danach 23 Commits in `src/core` ohne neue Angriffsmessung. Die Rohdaten liegen bei Andrea, nicht im Repo |

Nicht sagen: «alle Angriffe auch auf dem Endstand abgewehrt» (72 von 72 gelten nur für `34f8fbd`) oder «immer das erwartete Verhalten» (bei F31, F34, F49 und F70 kam ein anderes, das die Prüfung auch zulässt). Die inhaltliche Bewertung (V2) stammt von einem älteren Lauf. Sie steht im Report und nicht mehr auf der Folie.

## Folie 5: It is built to say when it can't answer

**On the slide**

| Lea asks | The bot |
| --- | --- |
| "How much of this bill do I pay?" | asks what her Franchise is and how much of it is used up |
| "Which Franchise should I choose?" | explains what matters, recommends none, names a next step |
| "Can you look up my last bill?" | hands over to customer service |
| "Do I need to see a doctor?" | refers her to medical advice |

Darunter: "Accepted response in 81 of 81 typed cases. Known gaps: slide 9."

**Bild:** Die Tabelle ist das Bild. Alternative: vier Screenshots aus der Oberfläche.

**Speaker:** "A wrong answer about money is worse than no answer. If our sources don't cover the question, the bot should hand over. Asked about debt collection, for example, it refers the caller to customer service. When someone asks which Franchise to choose, it explains what to consider and leaves the decision to them."

| Aussage | Beleg |
| --- | --- |
| Vier Verhaltensweisen neben der Antwort | `docs/struktur.md`, Abschnitt 2 |
| Beispiele, gekürzt und übersetzt | `docs/testlauf.md`, Fälle 8, 7, 10 und F27; Fall 8 gilt in `docs/v2-vorschlag.md` nur als «teilweise», weil die Frage nach dem Rechnungsbetrag fehlt |
| 81 von 81, Betreibung | `docs/testlauf.md`, Commit `34f8fbd`, «Summe der automatischen Prüfungen» (Verhalten) und Fall F26 |

## Folie 6: Apertus listens and writes, code checks the rules

**On the slide**

1. **Apertus 70B** listens along and fixes misheard words
2. **Code** stops personal data and recognises emergencies
3. **Apertus 8B** decides how to respond: answer, ask back or hand over
4. **Code** calculates the amounts
5. **Apertus 70B** writes the other answers from numbered sources, and code checks them

**Bild:** Ablauf von links nach rechts mit fünf Kästen, Code und Apertus in zwei Farben.

**Speaker:** "We use Apertus 1.5 in two sizes. The large one corrects the transcript and writes the answers. The small one picks the kind of response. Fixed rules check both, and all amounts are calculated in code."

| Aussage | Beleg |
| --- | --- |
| Ablauf, 8B und 70B | `technical_report.md`, Abschnitte 2 und 3 |
| Mithören | `src/core/hoeren.py`; nur aktiv mit `--verstehen core.hoeren:verstehen` |

## Folie 7: One command started it on our test Mac

**On the slide**

- One command starts it, once the API key is set (tested from scratch on 5 Dec: fresh clone, empty caches, see `technical_report.md` §6; to be repeated on the final commit)
- 31 short sources fit into the prompt, so there is no vector database
- Sources in German, French and Italian
- Automatic checks on every pull request

**Bild:** Architekturdiagramm aus `technical_report.md`, Abschnitt 2, neu gezeichnet: Browser, Backend, Apertus.

**Speaker:** "Once the API key is set, one command started the prototype on our test Mac. All its knowledge is in 31 short passages from federal law, public authorities and CSS, so a specialist can read and correct every one."

| Zahl | Beleg |
| --- | --- |
| Ein Befehl auf dem Test-Mac | `docs/start-test.md`, «Ergebnis»: «nicht auf jedem Rechner». Die Korrekturen daraus sind in `src/voice/run.py`, aber nicht auf frischem Stand nachgetestet. «Apertus hört mit» startet dieser Befehl nicht |
| 31 Abschnitte, drei Sprachen | `docs/testlauf.md`, Kopfzeile; `technical_report.md`, Abschnitt 4 |
| Korpus passt in den Prompt | `docs/apertus-probe.md`, Punkt 1 |

## Folie 8: The data stays in Switzerland

**On the slide**

| What | Where |
| --- | --- |
| Speech recognition (Whisper) | our own machine |
| Question text, sources, and the recording when Apertus listens along | Apertus at CSCS in Switzerland |
| Recordings with an insurance number or other recognised personal data | never leave our machine |
| Conversation | in memory only, never saved |

Darunter:

- "Target: sovereign Swiss cloud, later on-premise" (Vorschlag Andrea, Sa 5.12., vom Team noch zu bestätigen)
- "All models are open-weights. Open licence question: speech output and an audio decoder contain GPL parts."

**Bild:** Zwei Kästen («our machine», «CSCS, Switzerland») mit einem Pfeil «question + recording» und einem Schloss bei «personal data».

**Speaker:** "Whisper runs on our own machine. When Apertus listens along, the recording also goes to CSCS in Switzerland. If we recognise an insurance number or other personal data, the recording stays here. To run everything on-premise, you point one setting at a local Apertus server. We haven't tried that yet."

| Aussage | Beleg |
| --- | --- |
| Was wo läuft, Weg zu On-Premise | `technical_report.md`, «Target architecture» |
| Geschützte Aufnahmen bleiben lokal | `src/core/hoeren.py`: geprüft wird das Transkript von Whisper. Verhört sich Whisper bei einer Nummer, greift die Regel nicht. Darum «recognise» |
| Verlauf nur im Arbeitsspeicher | `docs/struktur.md`, Regel 6 |
| Zielarchitektur noch offen | `docs/stand.md`, «Entscheide, die offen sind» |
| GPL-Teile | `technical_report.md`, Abschnitte 3 und 5 |

## Folie 9: What does not work yet, and what comes next

**On the slide**

| Today | Next |
| --- | --- |
| 10 of 10 recordings answered correctly, but the last error was found on these same recordings, so this is not a blind test. The larger speech model alone also gets 10 of 10 but takes 20 s on a CPU. | Run recognition on a GPU, train Apertus on Swiss German |
| Dialect answers: fixed sentences reviewed by team members for Basel German; Zurich review is pending. Bern is drafted, Aargau and Valais are unreviewed. | Native speakers review each dialect |
| We check that a source exists, not that it supports every sentence. | Check each statement against its source |
| Not tested with customers or background noise | Test with people like Lea |

**Bild:** Die Tabelle ist das Bild.

**Speaker:** "Speech is still our biggest gap: ten recordings are a small test, and the last error was fixed on one of them. Dialect answers have so far been reviewed by team members for Basel German only and need native speakers for each dialect. After that we want to test with people like Lea, to see whether talking it through really helps them."

| Zahl | Beleg |
| --- | --- |
| 10 von 10 (vorher 9 von 10) | `docs/messung-hoeren.md`, Nachtrag 04:59 |
| 10 von 10, 20 s nur Erkennung | `docs/e2e-lauf.md` und `docs/v1-messung.md` |
| Geprüfte Dialektsätze | `src/core/dialekt_saetze.json` (Feld `geprueft`), `src/core/README.md`. **Widerspruch offen:** Die Datei führt 13 Sätze als `zh` geprüft, belegt ist aber nur Basel durch Andrea (css_0001–0020); Zürich steht aus (`docs/deck-update.md`). Die drei neuen Basler Sätze (Höchstbetrag, Fundort) sind nicht freigegeben |
| Quelle trägt die Aussage: ungeprüft | `docs/sicherheit-core.md`, Abschnitt 6, Grenze 4 |

Die drei Lücken aus dem ersten Entwurf (144 bei Kostenfragen, Nummer vor Satzzeichen, «15. März») sind behoben (PR 69 und 71, Testlauf F58).

## Offen für Sheyla

**Entscheiden**

1. **Projektname** für Folie 1, derselbe wie im Report. Das entscheidet ihr zu dritt.
2. **Zielarchitektur** auf Folie 8 (Schweizer Cloud, später On-Premise): Vorschlag Andrea (Sa 5.12.), vom Team noch zu bestätigen.
3. **Feintuning:** Ein Go/No-go ist nicht dokumentiert. V2 (`JJukic22/Apertus-CSS-8B-V2`) ist als optionaler Baustein gemergt (PR #120). Offen: ob V2 in die Demo und auf eine zehnte Folie kommt; sonst reicht der Satz auf Folie 9.
4. **Demo-Frage:** CSS-Frage 2 (370 Franken) passt zu Folie 2 und 3. Sie braucht den Sprachserver mit `--verstehen core.hoeren:verstehen`.

**Material, das fehlt**

- Screenshot einer Antwort mit Quellen für Folie 2, wenn gewünscht auch für Folie 5.
- Eine Zahl zu den Kosten pro Gespräch. Die CSS-Präsentation (Folie 17) nennt «Value, cost, scalability» als Jurykriterium, gemessen ist dazu nichts.
- Die Redezeit für den Pitch.
