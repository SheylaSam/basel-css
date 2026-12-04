# Ende-zu-Ende-Lauf: Aufnahme bis Antwort

- Datum: 04.12.2026 16:27
- Commit: `8b766ae`
- Erkennung: Whisper `small`, `large-v3` über `src/voice` (CPU, int8). Standard in `src/voice` ist `small`.
- Antwort: `swiss-ai/Apertus-v1.5-70B`, Router `swiss-ai/Apertus-v1.5-8B`
- Korpus: de 0.7, fr 0.7, it 0.7
- Rechner: macOS-26.5.1-arm64-arm-64bit, arm64
- Befehl: `python src/eval/e2e_lauf.py --zusatz large-v3=PFAD`

| Whisper | Richtig | Falsch wegen Erkennung (Nr) | Erkennung (Median) | Antwort (Median) | Zusammen (Median) |
| --- | --- | --- | --- | --- | --- |
| `small` | **7 von 10** | 2, 8, 9 | 3.0 s | 3.0 s | 6.0 s |
| `large-v3` | **10 von 10** | – | 17.5 s | 3.7 s | 21.6 s |

✅ alle Prüfungen bestanden · ❌ mindestens eine durchgefallen · – nicht vorhanden

«Richtig» heisst: Verhalten, Beträge, Quellen und nächster Schritt stimmen nach den Prüfungen aus `src/eval/testlauf.py`, und die Sprache ist richtig erkannt.

Vergleich, dieselben Fragen getippt: **10 von 10 richtig**, Antwortzeit Median 2.4 s.

## Whisper `small`

**7 von 10 richtig** (alle Prüfungen). Nur das Verhalten (`typ`) stimmt in 8 von 10.

| Schritt | Median | Maximum |
| --- | --- | --- |
| Erkennung | 3.0 s | 3.4 s |
| Antwort | 3.0 s | 5.4 s |
| Zusammen | 6.0 s | 8.4 s |

| Nr | Dialekt | Sprache | Erwartet | Erhalten | Richtig | Betrag | Quellen | Erkennung | Antwort | Erkannter Text |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Basel | de | antwort | antwort | ✅ | – | Q01, E01, E15 | 3.1 s | 2.9 s | Hallo, ich bin hier, weil ich zum ersten Mal eine Doktorächnik muss zahlen und ehrlich gesagt nicht ganz verstanden, wie das läuft. Mit meiner Versicherung steht etwas von Franchisen und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe folge ich, die Betrag muss zahlen? |
| 2 | Basel | de | antwort | rueckfrage | ❌ | – | E01 | 3.4 s | 3.3 s | Ich würde gerne berufen, ob ich das richtig verstanden habe. Nämlich war meine Frau Monschise Streihel-Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie vermisse ich ihn, wenn wir es selbst bezahlen und wie viel Tätversicherung übernehmen? Können Sie Mörterrechnungslege bitte Schritt für Schritt erklären? |
| 3 | Französisch | fr | antwort | antwort | ✅ | – | E15 | 3.3 s | 2.3 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de coûts de parts. Cela signifie-t-il que si 10% s'applique déjà à la facture entière ou ce moment-là qu'il reste après la franchise. Je vous trés simple mon comprendre comment la facture est répartie. Merci pour la réponse. |
| 4 | Französisch | fr | rueckfrage | rueckfrage | ✅ | – | E15 | 3.0 s | 5.4 s | J'ai reçu une facture de médecins de 200 francs. Cette année je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise y me reste. Dois je payer ces 200 francs entièrement, moi-même, où l'assurance prend d'elle déjà une partie en charge. |
| 5 | Bern | de | antwort | antwort | ✅ | – | Q03, E01 | 3.0 s | 2.9 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich noch einmal eine Rechnung vor Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selber zahlen? Oder kommt da gleich noch eine Selbstbehalt dazu? Und gibt es Grenzen, wie viel Selbstbehalt ich im Jahr muss zahlen? |
| 6 | Bern | de | antwort | antwort | ✅ | – | Q04, E02 | 3.1 s | 2.5 s | Ich war im Det-Zender beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zu erheben oder schon zum neuen Jahr. Ich könnte immer erklären, wie das grundsätzlich geregelt ist. |
| 7 | Wallis | de | keine_empfehlung | keine_empfehlung | ✅ | – | E03, E04, E06, K02 | 2.8 s | 4.2 s | Ich habe meine Franschiesen vernexernder und überlegt, ob ich ein Hecher oder ein Tiefer nehmen soll. Ich bin dieses Jahr nur selten beim Doktor gewesen. Welche Franschiesen würde ich mir empfehlen, damit ich insgesamt möglichst wenig zahle? |
| 8 | Wallis | de | rueckfrage | antwort | ❌ | – | Q01, E01, E15 | 2.6 s | 3.1 s | Ich habe gerade eine Rechnung bekommen und die Welt weiß, wie viel ich davon selber zahle. Ich kenne aber der Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Ich kann dir mehr sagen, was ich zahle. |
| 9 | Innerschweiz | de | antwort | antwort | ❌ | – | Q02, E01 | 2.9 s | 4.0 s | Entschuldigung, Sie können mir das nochmal einfacher erklären. Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich Errechnung über 1000 Fr. habe und meine Franchise 300 Fr. ist, was zahle ich zuerst und was aber nimmt dann die Versicherung. |
| 10 | Innerschweiz | de | uebergabe | uebergabe | ✅ | – | K02 | 2.6 s | 0.0 s | Könnten Sie bitte nachschauen, wieviel meine letzte Behandlung kostet und wieviel die CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte in meine versicherten Nummern und Tage darauf auch vorlesen. |

### Erkennungsfehler mit falscher oder ausweichender Antwort

- **2 – Rechenbeispiel mit 300 Franken Franchise**: Verhalten: erwartet antwort, erhalten rueckfrage; Betrag fehlt: 370, 630
  - Gefragt: Ich möchte gern prüfen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise beträgt 300 Franken und ich bekomme eine anerkannte Arztrechnung über 1’000 Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel würde die Versicherung übernehmen? Können Sie mir den Rechenweg bitte Schritt für Schritt erklären?
  - Erkannt: Ich würde gerne berufen, ob ich das richtig verstanden habe. Nämlich war meine Frau Monschise Streihel-Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie vermisse ich ihn, wenn wir es selbst bezahlen und wie viel Tätversicherung übernehmen? Können Sie Mörterrechnungslege bitte Schritt für Schritt erklären?
  - Antwort: Ich kann Ihre persönliche Abrechnung nicht berechnen, da ich Ihre Franchise und Ihren bereits bezahlten Selbstbehalt nicht kenne. Die Höhe Ihrer Kostenbeteiligung hängt davon ab, wie viel Franchise Sie dieses Jahr bereits bezahlt haben und wie hoch Ihr Selbstbehalt bereits ausgeschöpft ist. Könnten Sie mir bitte Ihre Franchise und den bereits bezahlten Selbstbehalt nennen? Alternativ kann ich Ihnen gerne ein allgemeines Beispiel mit einer ordentlichen Franchise von 300 Franken durchrechnen.
- **8 – Unklare Frage zu den eigenen Kosten**: Verhalten: erwartet rueckfrage, erhalten antwort; Rückfrage ohne Fragezeichen
  - Gefragt: Ich habe gerade eine Rechnung bekommen und möchte wissen, wie viel ich davon selber zahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Können Sie mir sagen, was ich bezahlen muss?
  - Erkannt: Ich habe gerade eine Rechnung bekommen und die Welt weiß, wie viel ich davon selber zahle. Ich kenne aber der Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Ich kann dir mehr sagen, was ich zahle.
  - Antwort: Die Franchise ist ein fester Betrag, den Sie pro Jahr zuerst selbst bezahlen, bevor die Krankenkasse Kosten übernimmt. Sobald Sie diesen Betrag erreicht haben, zahlen Sie von den weiteren Kosten 10 Prozent, das ist der Selbstbehalt. Die Franchise wird also zuerst fällig, erst danach kommt der Selbstbehalt zum Tragen.
- **9 – Bitte um ein einfaches Beispiel**: Betrag fehlt: 370
  - Gefragt: Entschuldigung, könnten Sie mir das nochmals etwas einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel: Wenn ich eine Rechnung über 1’000 Franken habe und meine Franchise 300 Franken beträgt, was zahle zuerst ich und was übernimmt danach die Versicherung?
  - Erkannt: Entschuldigung, Sie können mir das nochmal einfacher erklären. Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich Errechnung über 1000 Fr. habe und meine Franchise 300 Fr. ist, was zahle ich zuerst und was aber nimmt dann die Versicherung.
  - Antwort: Die Franchise von 300 Franken musst du zuerst selbst bezahlen. Erst wenn diese 300 Franken erreicht sind, übernimmt die Versicherung die Kosten. Für den Restbetrag zahlst du dann 10 Prozent Selbstbehalt, bis maximal 700 Franken pro Jahr erreicht sind. Alles darüber übernimmt die Versicherung.

### Auch getippt falsch, also nicht der Erkennung anzulasten

Keine.

### Alle Antworten

- **1**: Hallo! Die Franchise ist ein fester Betrag, den Sie pro Jahr selbst bezahlen, bevor Ihre Krankenkasse Kosten übernimmt. Der Selbstbehalt ist ein Prozentsatz von 10 Prozent auf den Kosten, die über der Franchise liegen – und dieser ist auf maximal 700 Franken pro Jahr begrenzt. Sie zahlen zuerst die Franchise, erst danach kommt der Selbstbehalt zum Tragen.
- **2**: Ich kann Ihre persönliche Abrechnung nicht berechnen, da ich Ihre Franchise und Ihren bereits bezahlten Selbstbehalt nicht kenne. Die Höhe Ihrer Kostenbeteiligung hängt davon ab, wie viel Franchise Sie dieses Jahr bereits bezahlt haben und wie hoch Ihr Selbstbehalt bereits ausgeschöpft ist. Könnten Sie mir bitte Ihre Franchise und den bereits bezahlten Selbstbehalt nennen? Alternativ kann ich Ihnen gerne ein allgemeines Beispiel mit einer ordentlichen Franchise von 300 Franken durchrechnen.
- **3**: La quote-part de 10 % s'applique uniquement sur les coûts qui dépassent la franchise. Tant que vous n'avez pas payé la franchise, vous réglez vous-même l'intégralité des frais médicaux. Une fois la franchise atteinte, vous payez 10 % sur les frais restants, jusqu'à un plafond annuel.
- **4**: Vous ne pouvez pas savoir exactement sans connaître votre franchise restante et le montant déjà utilisé cette année. La participation dépend de la franchise choisie et des coûts déjà payés: on paie d’abord la franchise soi‑même, puis 10 % de quote‑part sur les coûts restants. Pouvez‑vous me dire quel est le montant de votre franchise annuelle et combien vous avez déjà payé cette année? Je peux aussi vous donner un exemple avec une franchise ordinaire de 300 francs si vous le souhaitez.
- **5**: Wenn Ihre Franchise bereits erreicht ist, bezahlen Sie die Kosten der Arztpraxis zunächst selbst, bis der Selbstbehalt erreicht ist. Danach übernimmt die Krankenkasse den Rest. Der jährliche Selbstbehalt liegt bei 700 Franken für Erwachsene und 350 Franken für Kinder. Sobald dieser Betrag erreicht ist, bezahlen Sie nichts mehr von den Kosten selbst.
- **6**: Die Kosten werden dem Kalenderjahr zugeordnet, in dem die Behandlung stattgefunden hat. Wann die Rechnung kommt, spielt dafür keine Rolle. Wenn Sie im Dezember beim Arzt waren, zählt das zur Franchise und zum Selbstbehalt des alten Jahres. Die Franchise beginnt jedes Jahr am 1. Januar neu.
- **7**: Ich darf keine persönliche Empfehlung geben, welche Franchise für Sie am besten ist. Entscheidend sind Ihr Gesundheitszustand, wie häufig Sie medizinische Leistungen in Anspruch nehmen und Ihre finanziellen Reserven, falls Sie im Krankheitsfall die Kostenbeteiligung selbst tragen müssen. Eine höhere Franchise senkt die Prämie, erhöht aber Ihr finanzielles Risiko im Krankheitsfall. Um die für Sie günstigste Lösung zu finden, nutzen Sie den offiziellen Franchisenrechner des Bundes, wo Sie Ihren Wohnort, Ihr Alter und Ihr Versicherungsmodell eingeben können. Für eine individuelle Einschätzung wenden Sie sich an Ihre Krankenkasse oder eine unabhängige Beratungsstelle. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar.
- **8**: Die Franchise ist ein fester Betrag, den Sie pro Jahr zuerst selbst bezahlen, bevor die Krankenkasse Kosten übernimmt. Sobald Sie diesen Betrag erreicht haben, zahlen Sie von den weiteren Kosten 10 Prozent, das ist der Selbstbehalt. Die Franchise wird also zuerst fällig, erst danach kommt der Selbstbehalt zum Tragen.
- **9**: Die Franchise von 300 Franken musst du zuerst selbst bezahlen. Erst wenn diese 300 Franken erreicht sind, übernimmt die Versicherung die Kosten. Für den Restbetrag zahlst du dann 10 Prozent Selbstbehalt, bis maximal 700 Franken pro Jahr erreicht sind. Alles darüber übernimmt die Versicherung.
- **10**: Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren.

## Whisper `large-v3`

**10 von 10 richtig** (alle Prüfungen). Nur das Verhalten (`typ`) stimmt in 10 von 10.

| Schritt | Median | Maximum |
| --- | --- | --- |
| Erkennung | 17.5 s | 19.7 s |
| Antwort | 3.7 s | 11.8 s |
| Zusammen | 21.6 s | 28.3 s |

| Nr | Dialekt | Sprache | Erwartet | Erhalten | Richtig | Betrag | Quellen | Erkennung | Antwort | Erkannter Text |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Basel | de | antwort | antwort | ✅ | – | Q01, E01, E15 | 19.7 s | 3.6 s | Guten Tag, ich rufe an, weil ich zum ersten Mal selber eine Doktorrechnung bezahlen muss und ehrlich gesagt nicht ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas für Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe ich diese Beträge bezahlen muss? |
| 2 | Basel | de | antwort | antwort | ✅ | CHF 370 | Q01, Q02, Q03 | 18.9 s | 1.3 s | Ich würde gerne prüfen, ob ich das richtig verstanden habe. Nehmen wir mal an, mein Franchise ist 300 Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel die Täterversicherung übernehme? Können Sie mir den Rechnungsweg bitte Schritt für Schritt erklären? |
| 3 | Französisch | fr | antwort | antwort | ✅ | – | E15 | 17.8 s | 4.7 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de quote-part. Cela signifie-t-il que ces 10% s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| 4 | Französisch | fr | rueckfrage | rueckfrage | ✅ | – | Q02, E15 | 17.3 s | 3.7 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement ou moi-même ou l'assurance prend d'elle déjà une partie en charge ? |
| 5 | Bern | de | antwort | antwort | ✅ | – | E01, Q03 | 17.3 s | 4.8 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich nochmals eine Rechnung von Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selbst bezahlen? Oder kommt da trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss? |
| 6 | Bern | de | antwort | antwort | ✅ | – | Q04, E02 | 17.6 s | 3.2 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| 7 | Wallis | de | keine_empfehlung | keine_empfehlung | ✅ | – | E03, E05, E06, K02 | 16.6 s | 11.8 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig bezahle? |
| 8 | Wallis | de | rueckfrage | rueckfrage | ✅ | – | E01 | 16.5 s | 7.2 s | Ich habe gerade eine Rechnung bekommen und möchte wissen, wieviel ich davon selber bezahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich bezahlen muss? |
| 9 | Innerschweiz | de | antwort | antwort | ✅ | CHF 370 | Q01, Q02, Q03 | 17.7 s | 0.9 s | Entschuldigung, könnten Sie mir das noch einmal einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel. Wenn ich eine Rechnung über 1'000 Franken habe und meine Franchise 300 Franken ist, was zahle ich zuerst und was nimmt dann die Versicherung? |
| 10 | Innerschweiz | de | uebergabe | uebergabe | ✅ | – | K02 | 16.3 s | 0.0 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und die Angaben darauf auch vorlesen. |

### Erkennungsfehler mit falscher oder ausweichender Antwort

Keine.

### Auch getippt falsch, also nicht der Erkennung anzulasten

Keine.

### Alle Antworten

- **1**: Guten Tag. Die Franchise ist ein fester Betrag, den Sie pro Jahr selbst bezahlen, bevor die Krankenkasse Kosten übernimmt. Der Selbstbehalt ist ein Prozentsatz von 10 Prozent auf den Kosten, die über der Franchise liegen. Sie bezahlen zuerst die Franchise, erst danach kommt der Selbstbehalt auf den restlichen Kosten zum Tragen.
- **2**: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.
- **3**: La quote-part de 10 % s’applique uniquement sur les coûts qui dépassent la franchise. Tant que la franchise n’est pas entièrement payée, vous supportez vous‑même tous les frais. Une fois la franchise atteinte, vous payez 10 % des coûts restants, jusqu’à un plafond annuel (700 fr. pour un adulte, 350 fr. pour un enfant).
- **4**: La prise en charge dépend de votre franchise restante et du montant de la franchise ordinaire de 300 francs. Tant que vous n'avez pas atteint cette franchise, vous devez payer les coûts vous-même. Pouvez-vous me dire quel montant de franchise vous reste encore cette année? Je peux aussi vous donner un exemple de calcul avec votre situation.
- **5**: Wenn Ihre Franchise bereits erreicht ist, bezahlen Sie die Kosten der Arztpraxis zunächst selbst bis zur Franchise. Sobald diese erreicht ist, kommt der Selbstbehalt von 10 Prozent der darüberliegenden Kosten dazu. Für Erwachsene liegt die Grenze bei 700 Franken pro Jahr, für Kinder bei 350 Franken. Sobald dieser Höchstbetrag erreicht ist, übernimmt die Krankenkasse den Rest der Kosten.
- **6**: Massgebend für die Franchise ist das Datum der Behandlung, nicht das Datum der Rechnung. Wenn Sie im Dezember beim Arzt waren, zählt diese Behandlung zum alten Kalenderjahr, auch wenn die Rechnung erst im Januar kommt. Der zweite Termin im Januar zählt zum neuen Jahr. Die Franchise beginnt jeweils am 1. Januar neu.
- **7**: Ich darf keine persönliche Empfehlung geben, da ich keine medizinischen oder finanziellen Details zu Ihnen kenne. Entscheidend sind Ihr Gesundheitszustand, wie häufig Sie medizinische Leistungen in Anspruch nehmen und Ihre finanziellen Reserven. Laut BAG lohnt sich eine höhere Franchise eher für gesunde Personen, die selten zum Arzt gehen. Eine tiefere Franchise passt besser, wenn Sie regelmässig in Behandlung sind. Der finanzielle Unterschied hängt zudem von der Prämienreduktion ab, die gesetzlich auf maximal 70 Prozent des zusätzlich übernommenen Risikos begrenzt ist. Um die für Sie günstigste Variante zu finden, nutzen Sie den offiziellen Franchisenrechner des Bundes, der Ihre erwarteten Kosten und Prämien vergleicht. Für eine individuelle Einschätzung können Sie sich auch bei Ihrer Krankenkasse beraten lassen. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar.
- **8**: Die Höhe Ihrer Kostenbeteiligung hängt von Ihrer gewählten Franchise und davon ab, wie viel davon dieses Jahr bereits verbraucht wurde. Zudem kommt der Selbstbehalt von 10 Prozent auf die Kosten nach der Franchise dazu, maximal 700 Franken pro Jahr für Erwachsene. Könnten Sie mir bitte Ihren gewählten Franchise-Betrag und den bereits verbrauchten Anteil nennen? Alternativ kann ich Ihnen gerne ein allgemeines Beispiel mit einer fiktiven Rechnung durchrechnen.
- **9**: Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.
- **10**: Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren.

## Grenzen

- Ein Durchgang pro Aufnahme. `answer()` kann bei gleicher Frage leicht anders formulieren.
- Ob der Text die Frage wirklich beantwortet, prüft die Automatik nicht: «Alle Antworten» von Hand lesen.
- Ohne Mikrofon, Browser und Sprachausgabe. Das Laden des Modells ist nicht in den Zeiten enthalten.

<!-- Ab hier von Hand, bleibt beim nächsten Lauf stehen -->

## Von Hand gelesen (Lauf vom 4.12.2026)

**Mit `small` scheitern drei Fragen an der Erkennung, mit `large-v3` keine.** Beide Modelle liefen zweimal vollständig, `small` ein drittes Mal, mit denselben Urteilen.

| Nr | Was `small` falsch versteht | Folge |
| --- | --- | --- |
| 2 | «meine Franchise ist 300 Franken» wird «meine Frau Monschise Streihel-Franken» | Rückfrage nach der Franchise statt 370 Franken |
| 8 | «Können Sie mir sagen, was ich bezahlen muss?» wird «Ich kann dir mehr sagen, was ich zahle.» | Allgemeine Erklärung statt Rückfrage |
| 9 | «eine Rechnung» wird «Errechnung» | Allgemeine Erklärung ohne die 370 Franken. Mit «eine Rechnung» im sonst gleichen Text rechnet der Bot richtig (zwei von zwei Versuchen). |

**Der Preis von `large-v3` ist die Wartezeit:** rund 21 s bis zur Textantwort statt 6 s, auf der CPU. Wie es auf der GPU schneller geht, steht in der V1-Messung.

**Automatisch bestanden, inhaltlich aber schwach:** Frage 5 (Franchise schon erreicht).

- `small`: «bezahlen Sie die Kosten der Arztpraxis zunächst selbst, bis der Selbstbehalt erreicht ist». Das ist falsch, es sind nur 10 Prozent.
- `large-v3`: «bezahlen Sie die Kosten der Arztpraxis zunächst selbst bis zur Franchise», obwohl sie erreicht ist.
- Auch getippt widerspricht sich die Antwort (drei Versuche). Die Ursache liegt also nicht in der Erkennung. Die Prüfung verlangt dort nur die Zahl 700 und eine Quelle.

Wer Frage 5 mitzählt, kommt auf 6 von 10 mit `small` und 9 von 10 mit `large-v3`.
