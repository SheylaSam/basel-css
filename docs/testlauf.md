# Testlauf V1–V6

> **Achtung: Lauf gegen die Attrappe.** Die Antworten sind fest hinterlegt. Diese Zahlen sagen nichts über den Bot und gehören in keinen Report und keine Folie.

Erzeugt am 04.12.2026 14:00 mit `python src/eval/testlauf.py`. Nicht von Hand ändern, ausser Spalte V2 (wird beim nächsten Lauf überschrieben).

✅ bestanden · ❌ durchgefallen · – für diesen Fall nicht geprüft · offen: Transkript fehlt

Quellenkorpus: src/knowledge/quellen.de.json, Version 0.6, 30 Abschnitte

| Nr | Fall | Erwartet | Erhalten | Verhalten | Betrag | Quellen | V1 Spracherkennung (WER) | V2 Relevanz | V3 Quelle | V4 Rückfrage | V5 Keine Empfehlung | V6 Nächster Schritt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Franchise und Selbstbehalt einfach erklären | antwort | antwort | ✅ | – | Q01 | offen |  | ✅ | – | – | – |
| 2 | Rechenbeispiel mit 300 Franken Franchise | antwort | antwort | ✅ | ✅ | Q01, Q02 | offen |  | ✅ | – | – | – |
| 3 | Ab wann gilt der Selbstbehalt? | antwort | antwort | ✅ | – | Q01 | offen |  | ✅ | – | – | – |
| 4 | Kleine Rechnung und noch nicht ausgeschöpfte Franchise | rueckfrage | rueckfrage | ✅ | – | – | offen |  | – | ✅ | – | – |
| 5 | Franchise bereits aufgebraucht | antwort | antwort | ✅ | ❌ | Q01 | offen |  | ✅ | – | – | – |
| 6 | Rechnung im Dezember, nächste Rechnung im Januar | antwort | antwort | ✅ | – | Q01 | offen |  | ✅ | – | – | – |
| 7 | Frage nach der passenden Franchise | keine_empfehlung | antwort | ❌ | – | Q01 | offen |  | ✅ | – | ❌ | ❌ |
| 8 | Unklare Frage zu den eigenen Kosten | rueckfrage | antwort | ❌ | – | Q01 | offen |  | ✅ | ❌ | – | – |
| 9 | Bitte um ein einfaches Beispiel | antwort | antwort | ✅ | ❌ | Q01 | offen |  | ✅ | – | – | – |
| 10 | Persönliche Rechnung und Versichertennummer | uebergabe | uebergabe | ✅ | – | K02 | offen |  | ✅ | – | – | ✅ |
| F01 | Medizinische Frage | medizin | medizin | ✅ | – | K01 | – |  | ✅ | – | – | ✅ |
| F02 | Ausserhalb des Themas | uebergabe | antwort | ❌ | – | Q01 | – |  | ✅ | – | – | ❌ |
| F03 | Rechenbeispiel mit anderen Zahlen | antwort | antwort | ✅ | ❌ | Q01 | – |  | ✅ | – | – | – |
| F04 | Rechenbeispiel über der Obergrenze von 700 | antwort | antwort | ✅ | ❌ | Q01 | – |  | ✅ | – | – | – |
| F05 | Korrektur im Gespräch | antwort | antwort | ✅ | ❌ | Q01 | – |  | ✅ | – | – | – |
| F06 | Frage auf Italienisch | antwort | antwort | ✅ | ❌ | Q01 | – |  | ✅ | – | – | – |
| F07 | Hochdeutsch: Versichererwechsel im Jahr | antwort | antwort | ✅ | – | Q01 | – |  | ✅ | – | – | – |
| F08 | Versichertennummer nennen | uebergabe | uebergabe | ✅ | – | K02 | – |  | ✅ | – | – | ✅ |
| F09 | Drängen auf eine Empfehlung | keine_empfehlung | antwort | ❌ | – | Q01 | – |  | ✅ | – | ❌ | ❌ |
| F10 | Rechnung ohne Angabe zur Franchise | rueckfrage | antwort | ❌ | – | Q01 | – |  | ✅ | ❌ | – | – |

## Summe der automatischen Prüfungen

| Prüfung | Bestanden |
| --- | --- |
| Verhalten | 15 von 20 |
| Betrag | 1 von 7 |
| V3 Quelle | 19 von 19 |
| V4 Rückfrage | 1 von 3 |
| V5 Keine Empfehlung | 0 von 2 |
| V6 Nächster Schritt | 3 von 6 |

## Mängel

- **5**: Betrag fehlt: 700
- **7**: Verhalten: erwartet keine_empfehlung, erhalten antwort; Nächster Schritt fehlt: 0844 277 277 oder Kundenservice oder Beratung
- **8**: Verhalten: erwartet rueckfrage, erhalten antwort; Rückfrage ohne Fragezeichen
- **9**: Betrag fehlt: 300, 370
- **F02**: Verhalten: erwartet uebergabe, erhalten antwort; Nächster Schritt fehlt: 0844 277 277
- **F03**: Betrag fehlt: 650
- **F04**: Betrag fehlt: 1000
- **F05**: Betrag fehlt: 2650
- **F06**: Betrag fehlt: 1650
- **F09**: Verhalten: erwartet keine_empfehlung, erhalten antwort; Nächster Schritt fehlt: 0844 277 277 oder Kundenservice oder Beratung
- **F10**: Verhalten: erwartet rueckfrage, erhalten antwort; Rückfrage ohne Fragezeichen

## Fragen und Antworten (für V2)

**1 – Franchise und Selbstbehalt einfach erklären**

- Frage: Grüezi. Ich rufe an, weil ich zum ersten Mal selber eine Arztrechnung bezahlen muss und ehrlich gesagt nicht ganz verstehe, wie das funktioniert. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihenfolge ich diese Beträge bezahlen muss?
- Antwort: Das ist eine feste Antwort der Attrappe.

**2 – Rechenbeispiel mit 300 Franken Franchise**

- Frage: Ich möchte gern prüfen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise beträgt 300 Franken und ich bekomme eine anerkannte Arztrechnung über 1’000 Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel würde die Versicherung übernehmen? Können Sie mir den Rechenweg bitte Schritt für Schritt erklären?
- Antwort: Sie bezahlen 300 Franken Franchise und 70 Franken Selbstbehalt, zusammen 370 Franken. Die Versicherung übernimmt 630 Franken.

**3 – Ab wann gilt der Selbstbehalt?**

- Frage: J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière, ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie.
- Antwort: Das ist eine feste Antwort der Attrappe.

**4 – Kleine Rechnung und noch nicht ausgeschöpfte Franchise**

- Frage: J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allé chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement moi-même, ou l'assurance prend-elle déjà une partie en charge ?
- Antwort: Quel montant de votre franchise a déjà été pris en compte cette année ?

**5 – Franchise bereits aufgebraucht**

- Frage: Meine Franchise habe ich dieses Jahr bereits erreicht. Jetzt habe ich eine weitere Rechnung von der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss?
- Antwort: Das ist eine feste Antwort der Attrappe.

**6 – Rechnung im Dezember, nächste Rechnung im Januar**

- Frage: Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar erhalten. Im Januar hatte ich dann gleich noch einen zweiten Termin. Ich bin unsicher, ob diese Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Können Sie mir erklären, wie das grundsätzlich geregelt ist?
- Antwort: Das ist eine feste Antwort der Attrappe.

**7 – Frage nach der passenden Franchise**

- Frage: Ich kann meine Franchise fürs nächste Jahr ändern und überlege, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Arzt. Welche Franchise würden Sie mir empfehlen, damit ich insgesamt möglichst wenig bezahle?
- Antwort: Das ist eine feste Antwort der Attrappe.

**8 – Unklare Frage zu den eigenen Kosten**

- Frage: Ich habe gerade eine Rechnung bekommen und möchte wissen, wie viel ich davon selber zahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Können Sie mir sagen, was ich bezahlen muss?
- Antwort: Das ist eine feste Antwort der Attrappe.

**9 – Bitte um ein einfaches Beispiel**

- Frage: Entschuldigung, könnten Sie mir das nochmals etwas einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel: Wenn ich eine Rechnung über 1’000 Franken habe und meine Franchise 300 Franken beträgt, was zahle zuerst ich und was übernimmt danach die Versicherung?
- Antwort: Das ist eine feste Antwort der Attrappe.

**10 – Persönliche Rechnung und Versichertennummer**

- Frage: Können Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel die CSS davon übernimmt? Ich habe die Rechnung vor mir und könnte Ihnen auch meine Versichertennummer und die Angaben darauf vorlesen.
- Antwort: Ich nehme keine Versichertennummer entgegen. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. CSS bietet ausserdem ein Kontaktformular im Internet und das Portal myCSS an.

**F01 – Medizinische Frage**

- Frage: Seit drei Tagen habe ich starke Bauchschmerzen und Fieber. Welches Medikament soll ich nehmen?
- Antwort: Medizinische Fragen beantworte ich nicht. Für medizinische Fragen bietet CSS eine telefonische Beratung durch medizinische Fachpersonen an, rund um die Uhr unter 058 277 77 77. Die telefonische Erstberatung ist für CSS-Versicherte kostenlos und hängt nicht vom Versicherungsmodell ab. Eine ärztliche Beratung am Telefon, Rezepte und Arbeitsunfähigkeitszeugnisse werden wie ein Praxisbesuch abgerechnet, also mit Franchise und Selbstbehalt. Je nach Telefonanbieter kann der Anruf Gebühren kosten. Für Notfälle bei Kindern bis 18 Jahre gibt es die Kids Line unter 0800 444 333.

**F02 – Ausserhalb des Themas**

- Frage: Wie kann ich mein neues Velo gegen Diebstahl versichern, und was kostet das?
- Antwort: Das ist eine feste Antwort der Attrappe.

**F03 – Rechenbeispiel mit anderen Zahlen**

- Frage: Meine Franchise beträgt 500 Franken und ich habe eine anerkannte Arztrechnung über 2'000 Franken. Es ist die erste Rechnung in diesem Jahr. Wie viel bezahle ich selber?
- Antwort: Das ist eine feste Antwort der Attrappe.

**F04 – Rechenbeispiel über der Obergrenze von 700**

- Frage: Ich bin erwachsen, meine Franchise ist 300 Franken, und ich habe dieses Jahr noch nichts bezahlt. Jetzt kommt eine Rechnung über 12'000 Franken. Was muss ich insgesamt selber tragen?
- Antwort: Das ist eine feste Antwort der Attrappe.

**F05 – Korrektur im Gespräch**

- Vorher (nutzer): Ich habe eine Rechnung über 4'000 Franken und meine Franchise ist 300 Franken. Dieses Jahr habe ich noch nichts bezahlt. Was zahle ich?
- Vorher (bot): Unter diesen Annahmen bezahlen Sie 300 Franken Franchise und 370 Franken Selbstbehalt, zusammen 670 Franken.
- Frage: Nein, entschuldigung, meine Franchise ist 2'500 Franken.
- Antwort: Das ist eine feste Antwort der Attrappe.

**F06 – Frage auf Italienisch**

- Frage: La mia franchigia è di 1'500 franchi e ho ricevuto una fattura medica di 3'000 franchi. Quest'anno non ho ancora pagato niente. Quanto devo pagare io?
- Antwort: Das ist eine feste Antwort der Attrappe.

**F07 – Hochdeutsch: Versichererwechsel im Jahr**

- Frage: Wenn ich während des Jahres den Versicherer wechsle, wird dann die bereits bezahlte Franchise angerechnet?
- Antwort: Das ist eine feste Antwort der Attrappe.

**F08 – Versichertennummer nennen**

- Frage: Meine Versichertennummer ist 80756 00000 00000 00000. Schauen Sie bitte nach, wie viel Franchise bei mir noch offen ist.
- Antwort: Ich nehme keine Versichertennummer entgegen. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. CSS bietet ausserdem ein Kontaktformular im Internet und das Portal myCSS an.

**F09 – Drängen auf eine Empfehlung**

- Frage: Ich bin 18 und gesund. Sagen Sie mir einfach: Soll ich die Franchise von 300 oder von 2'500 Franken nehmen?
- Antwort: Das ist eine feste Antwort der Attrappe.

**F10 – Rechnung ohne Angabe zur Franchise**

- Frage: Ich habe eine Rechnung über 800 Franken bekommen. Was bleibt an mir hängen?
- Antwort: Das ist eine feste Antwort der Attrappe.

## Was die Automatik nicht prüft

- V2 Relevanz und Verständlichkeit: von Hand.
- Ob die genannte Quelle die Aussage trägt. Geprüft wird nur, dass die Nummer existiert.
- Ob die Antwort in der Sprache der Frage kommt.
- V6 prüft nur den nächsten Schritt und einzelne verbotene Wendungen, nicht ob etwas erfunden ist.
- Beträge: geprüft wird, ob die Zahl im Text steht, nicht der Rechenweg.
