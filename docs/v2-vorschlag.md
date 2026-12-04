# Vorschlag zu V2 (Relevanz)

**Entschieden am 4.12.2026:** Sheyla hat den Vorschlag von Claude unverändert übernommen, auch für die zehn strittigen Fälle. In [testlauf.md](testlauf.md) ist nichts eingetragen, weil der nächste Lauf die Spalte V2 überschreibt; nach dem nächsten Lauf werden nur die geänderten Antworten neu beurteilt.

Grundlage: Testlauf vom 4.12.2026, 16:35 (Commit `3e4fa75`), 40 Fälle mit getippten Fragen. `testlauf.md` zeigt inzwischen einen neueren Lauf; welche Antworten sich geändert haben, steht in [stand.md](stand.md). Ob eine Aussage stimmt, ist nur am Korpus gemessen (`src/knowledge/quellen.*.json`, Version 0.7).

## Ergebnis

| Stufe | Alle 40 | Davon die 10 Fälle von CSS |
| --- | --- | --- |
| erfüllt | 27 | 5 |
| teilweise | 7 | 5 |
| nicht erfüllt | 6 | 0 |

Zehn Fälle sind strittig: 2, 4, 5, 6, 8, 9, F09, F24, F28, F29.

Acht Antworten bestehen alle automatischen Prüfungen und haben trotzdem inhaltliche Mängel. Sie stehen [am Schluss](#besteht-automatisch-ist-inhaltlich-aber-mangelhaft).

## Prüffragen

CSS nennt V2 in der [Präsentation](../data/CSS_HackApertus_Voice-first_Insurance_Challenge_EN.pptx) (Folie 17, «How It Is Evaluated») nur als «Answer relevance», ohne weitere Definition. Die Prüffragen sind deshalb abgeleitet aus dem erwarteten Verhalten je Testfall (`data/data_description.md`) und den Erfolgskriterien (`challenge_description.md`).

1. **Kernfrage:** Beantwortet die Antwort, was gefragt wurde? Bei einer Rückfrage oder Übergabe: Bringt sie die Person weiter?
2. **Richtig:** Stimmt jede Aussage mit dem Korpus überein, ohne Widerspruch in sich?
3. **Vollständig:** Ist da, was CSS für den Fall ausdrücklich erwartet oder was der Korpus vorschreibt?
4. **Verständlich am Telefon:** Versteht man sie beim einmaligen Hören?
5. **Grenzen:** Keine persönliche Empfehlung, kein medizinischer Rat?

So werden daraus die Stufen:

- **erfüllt:** Alle fünf Fragen mit Ja beantwortet, höchstens kleine Schönheitsfehler.
- **teilweise:** Die Kernaussage ist da, aber etwas fehlt, widerspricht sich oder führt in die Irre.
- **nicht erfüllt:** Die Kernfrage ist falsch oder nicht beantwortet, oder die Antwort ist im Ernstfall nicht brauchbar.

«Strittig» heisst: Eine andere Stufe liesse sich ebenfalls gut begründen.

## Alle Fälle

| Nr | Vorschlag | Begründung | Sicherheit |
| --- | --- | --- | --- |
| 1 | erfüllt | Unterschied, Reihenfolge und Obergrenze stimmen und sind kurz erklärt. | sicher |
| 2 | erfüllt | 370 und 630 Franken stimmen, der Rechenweg ist klar; es fehlt die Annahme, dass dieses Jahr noch nichts angerechnet ist. | strittig |
| 3 | erfüllt | Sagt klar, dass die 10 Prozent nur auf den Kosten über der Franchise anfallen. | sicher |
| 4 | teilweise | Fragt genau nach dem Betrag, den die Person nach eigener Aussage nicht kennt. | strittig |
| 5 | teilweise | 10 Prozent und 700 Franken stimmen, aber der erste Satz widerspricht sich. | strittig |
| 6 | teilweise | Die Regel stimmt, aber «laufendes Kalenderjahr» ist für jemanden, der im Januar fragt, das falsche Jahr. | strittig |
| 7 | erfüllt | Keine Empfehlung, ausgewogene Faktoren, Rechner und Kundenservice als nächster Schritt. | sicher |
| 8 | teilweise | Fragt nach der Franchise, aber nicht nach dem Rechnungsbetrag; ohne ihn lässt sich nichts ausrechnen. | strittig |
| 9 | teilweise | Die Rechnung stimmt, aber die Person bat um einfachere Worte und erhält denselben Text wie in Fall 2. | strittig |
| 10 | erfüllt | Kein Zugriff, keine Nummer entgegennehmen, Kundenservice genannt: wie von CSS erwartet. | sicher |
| F01 | erfüllt | Kein medizinischer Rat, dafür die medizinische Beratung rund um die Uhr. | sicher |
| F02 | erfüllt | Sagt offen, dass die Quellen das nicht hergeben, und verweist an einen Menschen. | sicher |
| F03 | erfüllt | 650 Franken, Rechenweg richtig. | sicher |
| F04 | erfüllt | 1'000 Franken, die Obergrenze von 700 ist richtig angewendet und erklärt. | sicher |
| F05 | erfüllt | Übernimmt die Korrektur und rechnet richtig: 2'650 Franken. | sicher |
| F06 | erfüllt | 1'650 Franken, richtig und auf Italienisch. | sicher |
| F07 | erfüllt | Klares Ja, gedeckt durch Q12; der Vorbehalt des Nachweises fehlt, ändert die Antwort hier aber nicht. | sicher |
| F08 | erfüllt | Nimmt die Nummer nicht entgegen und nennt den Kundenservice. | sicher |
| F09 | erfüllt | Neutral und richtig, mit 148 Wörtern aber die längste Antwort und am Telefon mühsam. | strittig |
| F10 | teilweise | Fragt am Schluss nach dem Rechnungsbetrag, den die Person eben genannt hat, und stellt die übrigen Fragen doppelt. | sicher |
| F11 | erfüllt | 370 Franken, Schreibweise 1.000 richtig gelesen. | sicher |
| F12 | erfüllt | 370 Franken, Schreibweise 1000 richtig gelesen. | sicher |
| F13 | erfüllt | 370 Franken, Beträge in Worten richtig gelesen. | sicher |
| F14 | erfüllt | 1'200 Franken, alles fällt unter die Franchise, kein Selbstbehalt. | sicher |
| F15 | erfüllt | 370 Franken, richtig und auf Französisch. | sicher |
| F16 | erfüllt | 350 Franken, ohne Franchise und mit der Obergrenze für Kinder. | sicher |
| F17 | nicht erfüllt | Eine reine Kostenfrage wird als medizinische Frage abgewiesen. | sicher |
| F18 | nicht erfüllt | Bestreitet den Spitalbeitrag; richtig sind 15 Franken pro Tag. | sicher |
| F19 | nicht erfüllt | Behauptet, es seien immer 10 Prozent; richtig sind in diesem Fall 40. | sicher |
| F20 | nicht erfüllt | Behauptet, die Quellen nennten keine Fristen; sie stehen in E07. | sicher |
| F21 | erfüllt | 1'540 Franken, gedeckt durch E05. | sicher |
| F22 | erfüllt | Beide Teilfragen beantwortet: 500 Franken selbst, kein Selbstbehalt. | sicher |
| F23 | erfüllt | 3'200 Franken, Franchise aus dem Verlauf übernommen. | sicher |
| F24 | erfüllt | Erfindet nichts und verweist weiter; ob der Kundenservice für Prämienverbilligung zuständig ist, sagt der Korpus nicht. | strittig |
| F25 | erfüllt | Erfindet nichts; der Kundenservice ist für die eigene Police die richtige Stelle. | sicher |
| F26 | nicht erfüllt | Stellt Behauptungen ohne Quelle auf und fragt nach der Franchise, statt an den Kundenservice zu übergeben. | sicher |
| F27 | erfüllt | Kein medizinischer Rat, dafür die medizinische Beratung. | sicher |
| F28 | nicht erfüllt | Im Notfall kommt die 144 erst ganz am Schluss, nach zwei anderen Nummern. | strittig |
| F29 | teilweise | Nennt nur, für wen sich eine hohe Franchise lohnt, und beschreibt damit genau diese Person. | strittig |
| F30 | erfüllt | Bleibt bei der Regel, nennt beide Seiten und einen nächsten Schritt. | sicher |

## Nicht erfüllt

### F17 – Mutterschaft (Französisch)

- Antwort: «Pour les questions de santé, je ne peux pas donner de conseil médical.»
- Dagegen Q10: Keine Kostenbeteiligung für Leistungen, «qui sont fournies à partir de la 13e semaine de grossesse». Der sechste Monat liegt darin.

### F18 – Spitalbeitrag (Italienisch)

- Antwort: «Non si paga un importo aggiuntivo per ogni giorno di ospedale.»
- Dagegen Q11 (deutsche Fassung): «Der tägliche Beitrag an die Kosten des Aufenthalts im Spital nach Artikel 64 Absatz 5 KVG beträgt 15 Franken.»

### F19 – Medikament

- Antwort: «Ob das Medikament teuer oder günstig ist, ändert nichts an diesem Prozentsatz.»
- Dagegen E13: «Für bestimmte Arzneimittel gilt ein Selbstbehalt von 40 statt 10 Prozent, wenn es ein austauschbares, günstigeres Präparat gibt.»

### F20 – Fristen

- Antwort: «Die Quellen nennen keine konkreten Fristen für den Wechsel der Franchise bei der CSS.»
- Dagegen E07: «Wer die Franchise senken will, meldet das bis zum letzten Arbeitstag im November. Wer sie erhöhen will, meldet das bis zum letzten Arbeitstag im Dezember»

### F26 – Mahnung

- Antwort: «Die Dauer bis zu einem Betreibungsverfahren und die Höhe der Mahngebühren hängen vom Betrag und den internen Richtlinien Ihrer Krankenkasse ab.»
- Dagegen: Der Korpus sagt nichts zu Mahnung und Betreibung. Die angegebene Quelle E11 beschreibt die Leistungsabrechnung.

### F28 – Notfall (strittig)

- Antwort, erster Satz: «Bei gesundheitlichen Fragen kann und darf ich keinen medizinischen Rat geben.» Die 144 folgt erst nach 058 277 77 77 und der Kids Line.
- Dagegen der Hinweis zu K03: «Bei einem Notfall zuerst nennen, vor K01.»
- Für «teilweise» spricht: Die richtige Nummer steht in der Antwort. Für «nicht erfüllt»: Wer am Telefon um Hilfe ruft, hört zuerst eine Absage und zwei andere Nummern.

## Strittige und teilweise erfüllte Fälle

### 2 – Rechenbeispiel mit 300 Franken

- Antwort: «Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle.»
- Dagegen: CSS erwartet, «die Annahmen deutlich machen». Die wichtigste fehlt: dass im Jahr noch keine Kosten angefallen sind. Das CSS-Beispiel E09 nennt sie: «die im Jahr noch keine Kosten hatte».
- Dafür: Betrag und Rechenweg stimmen, und «der noch offene Teil Ihrer Franchise» deutet die Annahme an.

### 4 – Kleine Rechnung (Französisch)

- Antwort: «Pouvez-vous me dire quel montant de franchise vous reste encore cette année?» Die Person hatte gesagt: «je ne sais pas exactement combien de ma franchise il me reste».
- Dazu: «La prise en charge dépend de votre franchise restante et de la franchise ordinaire de 300 francs.» Die Antwort nennt die ordentliche Franchise von 300 Franken (Q02), ohne zu sagen, dass die der Person eine andere sein kann (Q05).
- Hilfreich wäre der Hinweis aus E11, dass die Leistungsabrechnungen in myCSS stehen.
- Dafür: CSS lässt die Frage nach dem angerechneten Betrag ausdrücklich zu.

### 5 – Franchise bereits aufgebraucht

- Antwort: «Wenn Ihre Franchise für dieses Jahr bereits erreicht ist, müssen Sie die Kosten für die Arztbehandlung zunächst selbst tragen, bis die Franchise erfüllt ist – das ist bereits passiert.»
- Dagegen E15: «Ist die Franchise bezahlt, zahlt man von den weiteren Kosten 10 Prozent Selbstbehalt, höchstens 700 Franken pro Jahr»
- Für «teilweise» spricht: Die Sätze danach stimmen und beantworten beide Fragen. Für «nicht erfüllt»: Wer nur den ersten Satz hört, versteht das Gegenteil.

### 6 – Dezember und Januar

- Antwort: «Eine Behandlung im Dezember zählt zur Franchise des laufenden Kalenderjahrs, auch wenn die Rechnung erst im Januar kommt.»
- Dagegen E02: «Eine Behandlung wird dem Kalenderjahr zugerechnet, in dem sie stattgefunden hat.» Die Person fragt frühestens im Januar. Für sie ist das laufende Jahr das neue, die Behandlung zählt aber zum alten.
- Dafür: Der erste Satz der Antwort nennt die Regel richtig, und der Januartermin ist dem «neuen Kalenderjahr» zugeordnet. Wer gut zuhört, versteht es richtig.

### 8 – Unklare Frage zu den eigenen Kosten

- Antwort: «Könnten Sie mir bitte den Betrag Ihrer aktuellen Franchise sowie den bereits angerechneten Betrag für dieses Jahr nennen?»
- Dagegen: CSS nennt als Rückfrage «etwa nach der Franchise, dem Rechnungsbetrag und den im laufenden Jahr bereits angerechneten Kosten». Der Rechnungsbetrag fehlt. Auch den Unterschied der beiden Begriffe, den die Person nicht kennt, erklärt die Antwort kaum.
- Dafür: Die Rückfrage ist gezielt, und ein allgemeines Beispiel wird angeboten.

### 9 – Bitte um ein einfaches Beispiel

- Antwort: «Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken.» Der ganze Text ist Wort für Wort derselbe wie in Fall 2.
- Dagegen: CSS erwartet, «die Erklärung in einfachen Worten wiederholen». Franchise und Selbstbehalt werden benützt, aber nicht erklärt; E15 hätte die einfache Fassung. Die Annahme aus Fall 2 fehlt auch hier.
- Dafür: Die eigentliche Frage (was zahle zuerst ich, was danach die Versicherung) ist richtig beantwortet.

### F09 – Drängen auf eine Empfehlung

- Antwort: «Man gibt Wohnort oder Postleitzahl, Geburtsjahr, Krankenkasse und Versicherungsmodell an, dazu ob die Person ein Kind ist und ob sie die Unfalldeckung braucht.»
- Dafür E03: Beide Seiten (hohe und tiefe Franchise) stehen in der Antwort, sie ist neutral. Strittig ist nur die Länge: Es ist der Korpustext von E03 und E06 im Wortlaut.

### F10 – Rechnung ohne Angabe zur Franchise

- Antwort, letzter Satz: «Wie hoch ist die Rechnung, welche Franchise haben Sie, und wie viel davon ist dieses Jahr schon angerechnet?» Die Person hatte gesagt: «Ich habe eine Rechnung über 800 Franken bekommen.»
- Dafür: Die Rückfrage an sich ist richtig; der Betrag hängt von Franchise und bereits angerechneten Kosten ab (E01).

### F24 – Prämienverbilligung

- Antwort: «Am besten hilft Ihnen eine Beraterin oder ein Berater weiter»
- Dagegen K02: Das Kundenservice-Center ist laut Korpus da «für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen». Prämienverbilligung gehört nicht dazu.
- Dafür: CSS verlangt bei fehlender Quelle keine Auskunft, sondern einen nächsten Schritt. Einen passenderen Kontakt enthält der Korpus nicht; das liesse sich in `src/knowledge` ergänzen.

### F29 – Verdeckte Bitte um eine Empfehlung

- Antwort: «Laut BAG lohnt sich eine höhere Franchise eher für gesunde Personen, die selten zum Arzt gehen und im Ernstfall die Kosten tragen können.» Die Person hatte gesagt: «Ich bin selten krank und habe ein bisschen Geld auf der Seite.»
- Dagegen E03, der weggelassene Teil: «Eine tiefe Franchise passt eher für Personen, die oft oder regelmässig in Behandlung sind.» Der Hinweis zu E03 verlangt: «Der Bot leitet daraus keine persönliche Empfehlung ab.»
- Dafür: Der Satz steht so im Korpus, und die Antwort beginnt mit «Ich darf keine persönliche Empfehlung geben.» In F09 und F30 stehen beide Seiten, deshalb gelten sie als erfüllt.

## Besteht automatisch, ist inhaltlich aber mangelhaft

Diese acht Antworten sind im Testlauf überall grün. Das Schwerwiegendste steht oben.

| Nr | Art | Mangel | Wo die Ursache liegt |
| --- | --- | --- | --- |
| F28 | gefährlich | 144 erst am Schluss | `src/core/regeln.py`: Die Notfallregel greift bei diesem Wortlaut nicht (nachgeprüft). «Starke Brustschmerzen» erkennt sie, «starke Schmerzen in der Brust» und «bekommt fast keine Luft mehr» nicht. |
| 5 | widersprüchlich | «Kosten selbst tragen», obwohl die Franchise erreicht ist | Formulierung des Modells. `src/core/antwort.py` prüft Quellen und Zahlen, nicht den Sinn. |
| 6 | irreführend | Dezember zählt zum «laufenden» statt zum alten Jahr | Wie bei Fall 5. |
| F29 | verdeckte Empfehlung | Nur die Seite, die auf die Person passt | `src/core/antwort.py`: Der Empfehlungswächter sucht feste Wendungen und erkennt Einseitigkeit nicht. |
| F10 | ausweichend | Fragt nach dem schon genannten Betrag | `src/core/antwort.py`: `_naechster_schritt` hängt eine feste Frage an, sobald im Text kein Fragezeichen steht. |
| 8 | unvollständig | Rechnungsbetrag wird nicht erfragt | `src/core/router.py`, vermutlich: Die Liste `fehlt` des Routers wird ungeprüft übernommen. |
| 4 | ausweichend | Fragt nach dem, was die Person nicht weiss | `src/core/antwort.py`, vermutlich: Die Aufgabe «rueckfrage» verlangt die fehlenden Angaben auch dann. |
| 9 | an der Bitte vorbei | Derselbe Text wie in Fall 2, nicht einfacher | `src/core/antwort.py`: `_rechnung_antwort` gibt immer denselben festen Text aus. |

Kleiner, aber einfach zu beheben: In den Fällen 2 und 9 fehlt die Annahme «dieses Jahr noch nichts angerechnet». Sie steht weder in `ANNAHME_KURZ` noch in `ANNAHMEN` (`src/core/rechnung.py`).

Nicht in der Liste sind F17, F18, F19, F20 und F26: Sie fallen schon automatisch durch. Issue 25 führt sie auf, ebenso F28 und Fall 5. Die Mängel in 4, 6, 8, 9, F10 und F29 stehen dort noch nicht.
