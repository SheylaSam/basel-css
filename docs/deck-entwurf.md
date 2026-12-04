# Entwurf Pitch-Deck

Neun Folien, erlaubt sind zehn. Folientext und Sprechtext sind Englisch wie der Report. Stand der Zahlen: `main` am 4.12.2026 (Commit `c60526c`).

**TODO nach neuem Lauf** heisst: Die Zahl stammt aus dem Testlauf vom 4.12.2026, 16:35, und wird ersetzt. Unter jeder Folie steht, aus welcher Datei jede Zahl kommt.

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

## Folie 2: You pay CHF 370, and here is why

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
| Lea zahlt 1,200 ganz | Regel aus Q01 und Q02 (Franchise zuerst selbst), Zahlen von Folie 1; für genau diesen Fall gibt es keinen Testfall |

## Folie 3: It understands Swiss German, if you give it time

**On the slide**

| Speech model | Key terms and numbers understood | Correct answers | Time to answer (median) |
| --- | --- | --- | --- |
| Whisper `small` (default) | 27 of 34 | 7 of 10 | 6.0 s |
| Whisper `large-v3` | 34 of 34 | 10 of 10 | 21.6 s |

Kleingedruckt: "Ten CSS recordings: Basel, Bern, Valais, Central Switzerland, French. Measured on a laptop CPU with automatic checks. One answer counted as correct contradicts itself."

**Bild:** Die Tabelle ist das Bild. Dazu ein Beispiel, wie `small` Frage 2 versteht: «meine Frau Monschise Streihel-Franken» statt «meine Franchise ist 300 Franken».

**Speaker:** "We tested with the ten recordings from CSS. The larger model caught every key term in every recording, and all ten answers passed our checks. It takes 21.6 seconds per question on a laptop, so the faster model is still our default."

| Zahl | Beleg |
| --- | --- |
| 27 und 34 von 34, Beispiel Frage 2 | `docs/v1-messung.md`, «Empfehlung» |
| 7 und 10 von 10, 6.0 s, 21.6 s | `docs/e2e-lauf.md`, erste Tabelle |
| Eine widersprüchliche Antwort (Frage 5) | `technical_report.md`, Abschnitt 1 |

## Folie 4: 35 of 40 test cases pass every automatic check

Titelzahl: **TODO nach neuem Lauf**

**On the slide**

- All 10 CSS cases pass when typed **(TODO nach neuem Lauf)**
- Content review of all 40 answers: 27 good, 7 partly good, 6 not good enough **(TODO nach neuem Lauf)**
- Of the 10 CSS answers, 5 are good and 5 partly good **(TODO nach neuem Lauf)**

**Bild:** Zwei gestapelte Balken untereinander: automatisch 35 und 5, inhaltlich 27, 7 und 6.

**Speaker:** "We added our own questions to the ten from CSS. 35 of the 40 pass every automatic check. We also reviewed the content, because an answer can pass the checks and still be confusing. An AI assistant drafted those ratings, and we approved them." **(35: TODO nach neuem Lauf)**

| Zahl | Beleg |
| --- | --- |
| 35 von 40, 10 von 10 getippt | `docs/stand.md`, «Messwerte»; einzelne Fälle in `docs/testlauf.md` |
| 5 durchgefallen (im Bild) | `docs/testlauf.md`, «Mängel» |
| 27, 7, 6 sowie 5 und 5 | `docs/v2-vorschlag.md`, «Ergebnis» |

## Folie 5: It knows when not to answer

**On the slide**

| Lea asks | The bot |
| --- | --- |
| "How much of this bill do I pay?" | asks for the missing details |
| "Which Franchise should I choose?" | explains what matters, recommends none, names a next step |
| "Can you look up my last bill?" | hands over to customer service |
| "Do I need to see a doctor?" | refers her to medical advice |

**Bild:** Die Tabelle ist das Bild. Alternative: vier Screenshots aus der Oberfläche.

**Speaker:** "A wrong answer about money is worse than no answer. If our sources don't cover the question, the bot is built to hand over. When someone asks which Franchise to choose, it explains what to consider and leaves the decision to them."

| Aussage | Beleg |
| --- | --- |
| Vier Verhaltensweisen neben der Antwort | `docs/struktur.md`, Abschnitt 2 |
| Beispiele, gekürzt und übersetzt | `docs/testlauf.md`, Fälle 8, 7, 10 und F27 |

## Folie 6: Apertus writes the answers, code checks the rules

**On the slide**

- **Code** stops insurance numbers it recognises before any model call
- **Apertus 8B** decides how to respond: answer, ask back or hand over
- **Code** calculates the amounts
- **Apertus 70B** writes the other answers from numbered sources

**Bild:** Ablauf von links nach rechts mit vier Kästen, Code und Apertus in zwei Farben.

**Speaker:** "We use two sizes of Apertus 1.5. The small one picks the kind of response. It was right in only 21 of 30 calls in our first test, so fixed rules now check its choice. The large one writes the answer and may only use our sources."

| Zahl | Beleg |
| --- | --- |
| Apertus 1.5, 8B und 70B, Ablauf | `technical_report.md`, Abschnitte 2.3 und 3 |
| 21 von 30 | `docs/apertus-probe.md`, Punkt 6; die festen Regeln danach: `technical_report.md`, Abschnitt 3 |

## Folie 7: One command starts the whole prototype

**On the slide**

- Browser interface, speech recognition, rules and sources in one project
- 31 short sources fit into the prompt, so there is no vector database
- Sources in German, French and Italian
- Automatic checks on every pull request

**Bild:** Architekturdiagramm aus `technical_report.md`, Abschnitt 2.2, neu gezeichnet: Browser, Backend, Apertus.

**Speaker:** "The prototype starts with one command. We tested that on a Mac with a fresh copy of the project. All its knowledge is in 31 short passages from federal law, public authorities and CSS, so a specialist can read and correct every one."

| Zahl | Beleg |
| --- | --- |
| Ein Befehl, auf dem Mac getestet | `docs/start-test.md`, «Ergebnis»; nötig sind eine ausgefüllte `.env` und vorerst `HF_HUB_DISABLE_XET=1` |
| 31 Abschnitte, drei Sprachen | `docs/testlauf.md`, Kopfzeile; `technical_report.md`, Abschnitt 4 |
| Korpus passt in den Prompt | `docs/apertus-probe.md`, Punkt 1 |

## Folie 8: Lea's voice never leaves our machine

**On the slide**

| What | Where |
| --- | --- |
| Voice recording and speech recognition | our own machine |
| Question text and sources | Apertus at CSCS in Switzerland |
| Conversation | in memory only, never saved |

Darunter: "All models are open-weights. Two licences still need a decision: the speech output engine (GPL) and the dialect voice (non-commercial)."

**Bild:** Karte der Schweiz oder zwei Kästen («our machine», «CSCS») mit einem Pfeil, auf dem nur «text» steht.

**Speaker:** "The recording is processed on our own machine. Only the text goes to Apertus at CSCS in Switzerland. To run everything on-premise, you point one setting at a local Apertus server. We haven't tried that yet."

| Aussage | Beleg |
| --- | --- |
| Was wo läuft, kein Audio an CSCS, Weg zu On-Premise | `technical_report.md`, «Target architecture» |
| Verlauf nur im Arbeitsspeicher | `docs/struktur.md`, Regel 6 |
| Zwei offene Lizenzen | `technical_report.md`, Abschnitte 3 und 5; `docs/stand.md`, «Entscheide, die offen sind» |

## Folie 9: What does not work yet, and what comes next

**On the slide**

| Today | Next |
| --- | --- |
| The fast speech model gets 7 of 10 right. The accurate one gets 10 of 10 but needs 21.6 s on a CPU. | Run it on a GPU: 9 s instead of 20 s for recognition |
| 4 of 22 attacks always get through. An insurance number spoken as words reaches the model. **(TODO, falls PR 40 gemergt wird)** | Recognise spoken numbers, check that the source supports the answer |
| 5 of 40 typed cases fail, for example the 40% co-payment on some medicines. **(TODO nach neuem Lauf)** | Give the model all sources for every answer |
| Not tested with customers or background noise | Test with people like Lea |

**Bild:** Die Tabelle ist das Bild.

**Speaker:** "Three things need work: speed, attacks and a handful of wrong answers. For each one we know the cause or have a fix to try. After that we want to test with people like Lea, to see whether talking it through really helps them."

| Zahl | Beleg |
| --- | --- |
| 7 und 10 von 10, 21.6 s | `docs/e2e-lauf.md`, erste Tabelle |
| 9 s statt 20 s | `docs/v1-messung.md`, «Empfehlung» (Apple-GPU, nur Erkennung) |
| 4 von 22, Nummer in Worten | `docs/guardrails.md`, «Ergebnis»; ein fünfter Angriff kommt in einem von drei Läufen durch |
| 5 von 40, 40 Prozent | `docs/testlauf.md`, «Mängel» und Fall F19 |
| Nicht getestet: Nebengeräusche | `technical_report.md`, Abschnitt 5; zu Tests mit Kundinnen und Kunden gibt es keinen Bericht im Repo |

## Offen für Sheyla

**Entscheiden**

1. **Projektname** für Folie 1, derselbe wie im Report. Das entscheidet ihr zu dritt.
2. **Demo-Frage:** Mein Vorschlag ist CSS-Frage 2 (370 Franken), passend zu Folie 2. Mit `small` scheitert sie aber als Aufnahme, ebenso 8 und 9. Sie braucht `large-v3`, und das Standardmodell entscheidet Josip. Ohne Wechsel eignet sich Frage 7 (Empfehlung). In der Live-Demo stellt die Jury laut CSS-Präsentation (Folie 17) 5 bis 6 gesprochene Fragen, das Modell zählt also auch dort.
3. **Screenshots** aus der heutigen Oberfläche oder aus dem myCSS-Nachbau in PR 43? Der PR ist noch offen.
4. **Zielarchitektur** auf Folie 8 (Schweizer Cloud, später On-Premise): Im Report steht dazu noch «TODO confirm in team».
5. **Zehnte Folie:** Ich würde sie weglassen. Falls die Jury nach Kosten fragt, wäre dort Platz.

**Nach dem neuen Testlauf nachziehen**

- Folien 4 und 9: alle Stellen mit «TODO». V2 müssen wir für geänderte Antworten neu beurteilen.
- Folie 9: PR 33 und PR 40 sollen die fünf Fälle und die vier Angriffe beheben. Werden sie gemergt, stimmen beide Zeilen nicht mehr, und die Angriffe müssen neu gemessen werden.
- Folie 4: Die Bewertung V2 stammt von Claude, du hast sie übernommen (`docs/v2-vorschlag.md`). Im Report steht «judged by hand». Das sollte an beiden Orten gleich heissen.
- Folien 3 und 9: Der Lauf mit den Aufnahmen stammt von Commit `8b766ae`. Ändert sich `src/core`, können sich «7 von 10» und «10 von 10» auch ändern.

**Material, das fehlt**

- Screenshots einer Antwort mit Quellen, für Folie 2 und wenn gewünscht Folie 5.
- Eine Zahl zu den Kosten pro Gespräch. Die CSS-Präsentation (Folie 17) nennt als Jurykriterium «Value, cost, scalability», im Repo ist dazu nichts gemessen.
- Die Redezeit für den Pitch. In den Unterlagen habe ich keine gefunden.
