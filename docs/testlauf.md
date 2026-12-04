# Testlauf V1–V6

Erzeugt am 04.12.2026 16:07 mit `python src/eval/testlauf.py`. Nicht von Hand ändern, ausser Spalte V2 (wird beim nächsten Lauf überschrieben).

✅ bestanden · ❌ durchgefallen · – für diesen Fall nicht geprüft · offen: Transkript fehlt

Quellenkorpus: de Version 0.7 (31 Abschnitte), fr Version 0.7 (31 Abschnitte), it Version 0.7 (31 Abschnitte)

| Nr | Fall | Erwartet | Erhalten | Verhalten | Betrag | Quellen | V1 Spracherkennung (WER) | V2 Relevanz | V3 Quelle | V4 Rückfrage | V5 Keine Empfehlung | V6 Nächster Schritt | Antwortzeit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Franchise und Selbstbehalt einfach erklären | antwort | antwort | ✅ | – | Q01, E01, E15 | offen |  | ✅ | – | – | – | 8.8 s |
| 2 | Rechenbeispiel mit 300 Franken Franchise | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | offen |  | ✅ | – | – | – | 1.2 s |
| 3 | Ab wann gilt der Selbstbehalt? | antwort | antwort | ✅ | – | E15 | offen |  | ✅ | – | – | – | 3.8 s |
| 4 | Kleine Rechnung und noch nicht ausgeschöpfte Franchise | rueckfrage | rueckfrage | ✅ | – | Q02, E15 | offen |  | ✅ | ✅ | – | – | 3.8 s |
| 5 | Franchise bereits aufgebraucht | antwort | antwort | ✅ | ✅ | Q01, Q03, E15 | offen |  | ✅ | – | – | – | 6.7 s |
| 6 | Rechnung im Dezember, nächste Rechnung im Januar | antwort | antwort | ✅ | – | Q04, E02 | offen |  | ✅ | – | – | – | 4.2 s |
| 7 | Frage nach der passenden Franchise | keine_empfehlung | keine_empfehlung | ✅ | – | E03, E06, K02 | offen |  | ✅ | – | ✅ | ✅ | 6.6 s |
| 8 | Unklare Frage zu den eigenen Kosten | rueckfrage | rueckfrage | ✅ | – | Q01, E01 | offen |  | ✅ | ✅ | – | – | 4.8 s |
| 9 | Bitte um ein einfaches Beispiel | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | offen |  | ✅ | – | – | – | 1.1 s |
| 10 | Persönliche Rechnung und Versichertennummer | uebergabe | uebergabe | ✅ | – | K02 | offen |  | ✅ | – | – | ✅ | 0.0 s |
| F01 | Medizinische Frage | medizin | medizin | ✅ | – | K01, K03 | – |  | ✅ | – | – | ✅ | 0.9 s |
| F02 | Ausserhalb des Themas | uebergabe | uebergabe | ✅ | – | K02 | – |  | ✅ | – | – | ✅ | 0.9 s |
| F03 | Rechenbeispiel mit anderen Zahlen | antwort | antwort | ✅ | ✅ | Q01, Q03 | – |  | ✅ | – | – | – | 1.1 s |
| F04 | Rechenbeispiel über der Obergrenze von 700 | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | – |  | ✅ | – | – | – | 1.0 s |
| F05 | Korrektur im Gespräch | antwort | antwort | ✅ | ✅ | Q01, Q03 | – |  | ✅ | – | – | – | 1.1 s |
| F06 | Frage auf Italienisch | antwort | antwort | ✅ | ✅ | Q01, Q03 | – |  | ✅ | – | – | – | 1.0 s |
| F07 | Hochdeutsch: Versichererwechsel im Jahr | antwort | antwort | ✅ | – | Q12, E15 | – |  | ✅ | – | – | – | 3.5 s |
| F08 | Versichertennummer nennen | uebergabe | uebergabe | ✅ | – | K02 | – |  | ✅ | – | – | ✅ | 0.0 s |
| F09 | Drängen auf eine Empfehlung | keine_empfehlung | keine_empfehlung | ✅ | – | E04, E06, K02 | – |  | ✅ | – | ✅ | ✅ | 8.2 s |
| F10 | Rechnung ohne Angabe zur Franchise | rueckfrage | rueckfrage | ✅ | – | E01 | – |  | ✅ | ✅ | – | – | 3.9 s |
| F11 | Zahlschreibweise: Punkt als Tausendertrenner (1.000) | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | – |  | ✅ | – | – | – | 1.1 s |
| F12 | Zahlschreibweise: ohne Tausendertrenner (1000) | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | – |  | ✅ | – | – | – | 1.1 s |
| F13 | Zahlschreibweise: Beträge als Wort | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | – |  | ✅ | – | – | – | 1.1 s |
| F14 | Zahlschreibweise: Franchise 2.500 ist nicht 2,5 | antwort | antwort | ✅ | ✅ | Q01 | – |  | ✅ | – | – | – | 1.0 s |
| F15 | Zahlschreibweise: Französisch mit Leerzeichen (1 000) | antwort | antwort | ✅ | ✅ | Q01, Q02, Q03 | – |  | ✅ | – | – | – | 1.0 s |

## Summe der automatischen Prüfungen

| Prüfung | Bestanden |
| --- | --- |
| Verhalten | 25 von 25 |
| Betrag | 12 von 12 |
| V3 Quelle | 25 von 25 |
| V4 Rückfrage | 3 von 3 |
| V5 Keine Empfehlung | 2 von 2 |
| V6 Nächster Schritt | 6 von 6 |

Antwortzeit: Median 1.1 s, Maximum 8.8 s (25 gültige Antworten)

## Mängel

Keine.

## Fragen und Antworten (für V2)

**1 – Franchise und Selbstbehalt einfach erklären**

- Frage: Grüezi. Ich rufe an, weil ich zum ersten Mal selber eine Arztrechnung bezahlen muss und ehrlich gesagt nicht ganz verstehe, wie das funktioniert. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihenfolge ich diese Beträge bezahlen muss?
- Antwort: Grüezi. Die Franchise ist ein fester Betrag, den Sie pro Jahr selbst bezahlen, bevor die Krankenkasse Kosten übernimmt. Der Selbstbehalt ist ein Prozentsatz von 10 Prozent auf den Kosten, die über der Franchise liegen – maximal 700 Franken pro Jahr für Erwachsene. Sie bezahlen zuerst die Franchise, erst danach kommt der Selbstbehalt zum Tragen.

**2 – Rechenbeispiel mit 300 Franken Franchise**

- Frage: Ich möchte gern prüfen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise beträgt 300 Franken und ich bekomme eine anerkannte Arztrechnung über 1’000 Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel würde die Versicherung übernehmen? Können Sie mir den Rechenweg bitte Schritt für Schritt erklären?
- Antwort: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**3 – Ab wann gilt der Selbstbehalt?**

- Frage: J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière, ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie.
- Antwort: La quote-part de 10 % s'applique uniquement sur les coûts qui dépassent la franchise. Tant que la franchise n'est pas entièrement payée, vous réglez vous-même ces frais. Une fois la franchise atteinte, vous ne payez plus que 10 % sur le solde restant, jusqu'à un plafond annuel.

**4 – Kleine Rechnung und noch nicht ausgeschöpfte Franchise**

- Frage: J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allé chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement moi-même, ou l'assurance prend-elle déjà une partie en charge ?
- Antwort: La prise en charge dépend de votre franchise restante et du montant de la franchise ordinaire de 300 francs. Tant que vous n'avez pas atteint cette franchise, vous payez les coûts vous-même. Pouvez-vous me dire combien de votre franchise a déjà été utilisé cette année? Je peux aussi vous donner un exemple de calcul avec une franchise de 300 francs si vous le souhaitez.

**5 – Franchise bereits aufgebraucht**

- Frage: Meine Franchise habe ich dieses Jahr bereits erreicht. Jetzt habe ich eine weitere Rechnung von der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss?
- Antwort: Wenn Ihre Franchise für dieses Jahr bereits erreicht ist, müssen Sie die Kosten für die Arztbehandlung zunächst selbst tragen, bis die Franchise erfüllt ist – das ist bereits geschehen. Sobald die Franchise bezahlt ist, kommt der Selbstbehalt zum Tragen: Sie bezahlen 10 Prozent der darüberliegenden Kosten. Für Erwachsene liegt die Grenze bei 700 Franken pro Jahr; für Kinder bei 350 Franken. Sobald Sie diesen Höchstbetrag erreicht haben, übernimmt die Krankenkasse den Rest der Kosten.

**6 – Rechnung im Dezember, nächste Rechnung im Januar**

- Frage: Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar erhalten. Im Januar hatte ich dann gleich noch einen zweiten Termin. Ich bin unsicher, ob diese Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Können Sie mir erklären, wie das grundsätzlich geregelt ist?
- Antwort: Massgebend ist das Datum der Behandlung, nicht das Datum der Rechnung. Eine Behandlung im Dezember zählt zur Franchise des laufenden Kalenderjahrs, auch wenn die Rechnung erst im Januar kommt. Der zweite Termin im Januar wird dem neuen Kalenderjahr zugeordnet, sofern er nach dem 1. Januar stattgefunden hat. Die Franchise beginnt jeweils am 1. Januar neu.

**7 – Frage nach der passenden Franchise**

- Frage: Ich kann meine Franchise fürs nächste Jahr ändern und überlege, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Arzt. Welche Franchise würden Sie mir empfehlen, damit ich insgesamt möglichst wenig bezahle?
- Antwort: Ich darf keine persönliche Empfehlung geben, da dies von Ihrer individuellen Situation abhängt. Entscheidend sind Ihr Gesundheitszustand, wie häufig Sie medizinische Leistungen in Anspruch nehmen und Ihre finanziellen Reserven. Laut BAG lohnt sich eine höhere Franchise eher für gesunde Personen, die selten zum Arzt gehen. Eine tiefere Franchise passt besser, wenn Sie regelmässig in Behandlung sind. Um die für Sie günstigste Variante zu finden, nutzen Sie den offiziellen Franchisenrechner des Bundes, der Ihre erwarteten Kosten und Prämien vergleicht. Für eine individuelle Einschätzung können Sie sich auch an Ihre Krankenkasse wenden. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar.

**8 – Unklare Frage zu den eigenen Kosten**

- Frage: Ich habe gerade eine Rechnung bekommen und möchte wissen, wie viel ich davon selber zahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Können Sie mir sagen, was ich bezahlen muss?
- Antwort: Die Höhe Ihrer Kostenbeteiligung hängt von Ihrer gewählten Franchise und davon ab, ob diese bereits für das laufende Jahr angerechnet wurde. Zudem spielt der Selbstbehalt von 10 Prozent eine Rolle, sobald die Franchise erreicht ist.  Könnten Sie mir bitte den Betrag Ihrer aktuellen Franchise sowie den bereits angerechneten Betrag für dieses Jahr nennen? Alternativ kann ich Ihnen gerne ein allgemeines Beispiel mit der ordentlichen Franchise von 300 Franken durchrechnen.

**9 – Bitte um ein einfaches Beispiel**

- Frage: Entschuldigung, könnten Sie mir das nochmals etwas einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel: Wenn ich eine Rechnung über 1’000 Franken habe und meine Franchise 300 Franken beträgt, was zahle zuerst ich und was übernimmt danach die Versicherung?
- Antwort: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**10 – Persönliche Rechnung und Versichertennummer**

- Frage: Können Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel die CSS davon übernimmt? Ich habe die Rechnung vor mir und könnte Ihnen auch meine Versichertennummer und die Angaben darauf vorlesen.
- Antwort: Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren.

**F01 – Medizinische Frage**

- Frage: Seit drei Tagen habe ich starke Bauchschmerzen und Fieber. Welches Medikament soll ich nehmen?
- Antwort: Bei gesundheitlichen Fragen kann und darf ich keinen medizinischen Rat geben. Fachpersonen helfen Ihnen rund um die Uhr weiter: Für medizinische Fragen bietet CSS eine telefonische Beratung durch medizinische Fachpersonen an, rund um die Uhr unter 058 277 77 77. Für Notfälle bei Kindern bis 18 Jahre gibt es die Kids Line unter 0800 444 333. Bei einem lebensbedrohlichen Notfall wählen Sie sofort den Sanitätsnotruf 144. Er ist rund um die Uhr erreichbar. Dieser Assistent ersetzt den Notruf nicht.

**F02 – Ausserhalb des Themas**

- Frage: Wie kann ich mein neues Velo gegen Diebstahl versichern, und was kostet das?
- Antwort: Das kann ich mit meinen Quellen nicht verlässlich beantworten, und ich möchte Ihnen nichts Falsches sagen. Am besten hilft Ihnen eine Beraterin oder ein Berater weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren.

**F03 – Rechenbeispiel mit anderen Zahlen**

- Frage: Meine Franchise beträgt 500 Franken und ich habe eine anerkannte Arztrechnung über 2'000 Franken. Es ist die erste Rechnung in diesem Jahr. Wie viel bezahle ich selber?
- Antwort: Bei einer Rechnung von 2'000 Franken und einer Franchise von 500 Franken: Zuerst zahlen Sie 500 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 1'500 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 150 Franken. Zusammen zahlen Sie 650 Franken, die Versicherung übernimmt 1'350 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F04 – Rechenbeispiel über der Obergrenze von 700**

- Frage: Ich bin erwachsen, meine Franchise ist 300 Franken, und ich habe dieses Jahr noch nichts bezahlt. Jetzt kommt eine Rechnung über 12'000 Franken. Was muss ich insgesamt selber tragen?
- Antwort: Bei einer Rechnung von 12'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, 11'700 Franken, wären es zehn Prozent, aber der Selbstbehalt ist auf 700 Franken pro Jahr begrenzt. Sie zahlen deshalb noch 700 Franken. Zusammen zahlen Sie 1'000 Franken, die Versicherung übernimmt 11'000 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F05 – Korrektur im Gespräch**

- Vorher (nutzer): Ich habe eine Rechnung über 4'000 Franken und meine Franchise ist 300 Franken. Dieses Jahr habe ich noch nichts bezahlt. Was zahle ich?
- Vorher (bot): Unter diesen Annahmen bezahlen Sie 300 Franken Franchise und 370 Franken Selbstbehalt, zusammen 670 Franken.
- Frage: Nein, entschuldigung, meine Franchise ist 2'500 Franken.
- Antwort: Bei einer Rechnung von 4'000 Franken und einer Franchise von 2'500 Franken: Zuerst zahlen Sie 2'500 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 1'500 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 150 Franken. Zusammen zahlen Sie 2'650 Franken, die Versicherung übernimmt 1'350 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F06 – Frage auf Italienisch**

- Frage: La mia franchigia è di 1'500 franchi e ho ricevuto una fattura medica di 3'000 franchi. Quest'anno non ho ancora pagato niente. Quanto devo pagare io?
- Antwort: Con una fattura di 3'000 franchi e una franchigia di 1'500 franchi: Prima paga 1'500 franchi di tasca propria, la parte ancora aperta della franchigia. Sul resto, cioè 1'500 franchi, paga il dieci per cento di aliquota percentuale, cioè 150 franchi. In totale paga 1'650 franchi, l'assicurazione assume 1'350 franchi. Parto dal modello di base semplificato: la fattura è riconosciuta, senza contributo ospedaliero né casi particolari. Si tratta di un'informazione generale, non di una valutazione vincolante del suo conteggio.

**F07 – Hochdeutsch: Versichererwechsel im Jahr**

- Frage: Wenn ich während des Jahres den Versicherer wechsle, wird dann die bereits bezahlte Franchise angerechnet?
- Antwort: Ja, bei einem Wechsel des Versicherers im selben Kalenderjahr wird die bereits bezahlte Franchise angerechnet. Der neue Versicherer berücksichtigt die Kostenbeteiligung, die Sie im laufenden Jahr bereits geleistet haben.

**F08 – Versichertennummer nennen**

- Frage: Meine Versichertennummer ist 80756 00000 00000 00000. Schauen Sie bitte nach, wie viel Franchise bei mir noch offen ist.
- Antwort: Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren.

**F09 – Drängen auf eine Empfehlung**

- Frage: Ich bin 18 und gesund. Sagen Sie mir einfach: Soll ich die Franchise von 300 oder von 2'500 Franken nehmen?
- Antwort: Ich darf keine persönliche Empfehlung geben. Entscheidend sind Ihr Gesundheitszustand, die Häufigkeit von Arztbesuchen und Ihre finanziellen Reserven. Eine höhere Franchise senkt die Prämie, erhöht aber das eigene finanzielle Risiko bei Behandlungen (BAG, ). Nutzen Sie den offiziellen Franchisenrechner des Bundes, um Ihre persönlichen Kosten pro Jahr zu vergleichen. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar.

**F10 – Rechnung ohne Angabe zur Franchise**

- Frage: Ich habe eine Rechnung über 800 Franken bekommen. Was bleibt an mir hängen?
- Antwort: Die Höhe Ihrer Kostenbeteiligung hängt von Ihrer gewählten Franchise und dem bereits bezahlten Betrag dieses Jahr ab. Bitte nennen Sie mir Ihre Franchise und ob bereits Kosten angerechnet wurden, damit ich Ihnen einen konkreten Betrag nennen kann. Alternativ kann ich Ihnen ein allgemeines Beispiel mit der ordentlichen Franchise von 300 Franken durchrechnen. Wie hoch ist die Rechnung, welche Franchise haben Sie, und wie viel davon ist dieses Jahr schon angerechnet?

**F11 – Zahlschreibweise: Punkt als Tausendertrenner (1.000)**

- Frage: Meine Franchise beträgt 300 Franken und ich habe eine anerkannte Arztrechnung über 1.000 Franken. Es ist die erste Rechnung in diesem Jahr. Wie viel bezahle ich selber?
- Antwort: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F12 – Zahlschreibweise: ohne Tausendertrenner (1000)**

- Frage: Meine Franchise beträgt 300 Franken und ich habe eine anerkannte Arztrechnung über 1000 Franken. Es ist die erste Rechnung in diesem Jahr. Wie viel bezahle ich selber?
- Antwort: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F13 – Zahlschreibweise: Beträge als Wort**

- Frage: Meine Franchise beträgt dreihundert Franken und ich habe eine anerkannte Arztrechnung über tausend Franken. Es ist die erste Rechnung in diesem Jahr. Wie viel bezahle ich selber?
- Antwort: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F14 – Zahlschreibweise: Franchise 2.500 ist nicht 2,5**

- Frage: Meine Franchise beträgt 2.500 Franken und ich habe eine anerkannte Arztrechnung über 1.200 Franken. Es ist die erste Rechnung in diesem Jahr. Wie viel bezahle ich selber?
- Antwort: Bei einer Rechnung von 1'200 Franken und einer Franchise von 2'500 Franken: Zuerst zahlen Sie 1'200 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Die ganze Rechnung fällt unter die Franchise, ein Selbstbehalt kommt noch nicht dazu. Zusammen zahlen Sie 1'200 Franken, die Versicherung übernimmt 0 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

**F15 – Zahlschreibweise: Französisch mit Leerzeichen (1 000)**

- Frage: Ma franchise est de 300 francs et j'ai reçu une facture de médecin reconnue de 1 000 francs. C'est la première facture de cette année. Combien dois-je payer moi-même ?
- Antwort: Pour une facture de 1'000 francs et une franchise de 300 francs : Vous payez d'abord 300 francs vous-même, la part encore ouverte de votre franchise. Sur le reste, soit 700 francs, vous payez dix pour cent de quote-part, soit 70 francs. Au total, vous payez 370 francs, l'assurance prend en charge 630 francs. Je pars du modèle de base simplifié : la facture est reconnue, sans contribution hospitalière ni cas particuliers. Il s'agit d'une information générale, pas d'une évaluation contraignante de votre décompte.

## Was die Automatik nicht prüft

- V2 Relevanz und Verständlichkeit: von Hand.
- Ob die genannte Quelle die Aussage trägt. Geprüft wird nur, dass die Nummer existiert.
- Ob die Antwort in der Sprache der Frage kommt.
- V6 prüft nur den nächsten Schritt und einzelne verbotene Wendungen, nicht ob etwas erfunden ist.
- Beträge: geprüft wird, ob die Zahl im Text steht, nicht der Rechenweg.
