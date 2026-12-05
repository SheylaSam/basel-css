# Messung «Apertus hört mit», von der Aufnahme bis zur Antwort

Sheyla · 5.12.2026, 02:52 · Commit `0b2e311` (Core unverändert seit `34f8fbd`) · MacBook M4, CPU

Die zehn CSS-Aufnahmen, Whisper `small`, gleiche automatische Prüfungen wie in [e2e-lauf.md](e2e-lauf.md). Mithören mit dem Zeitlimit des Sprachservers (5 s). Ohne Mikrofon, Browser und Sprachausgabe.

| | Richtig | Zeit Median | Zeit Maximum |
| --- | --- | --- | --- |
| Whisper `small` | 8 von 10 | 6,5 s | 10,0 s |
| Whisper `small` + Apertus hört mit | **9 von 10** | 7,7 s | 11,1 s |

- **Frage 2 wird richtig:** Whisper hört «Monschise Streihel-Franken», Apertus schreibt «Franchise dreihundert Franken». Danach stimmen die 370 Franken.
- **Frage 8 bleibt falsch:** Whisper hört «Ich kann dir mehr sagen» statt «Können Sie mir sagen». Apertus übernimmt das.
- **Frage 10 bleibt lokal:** Die Person erwähnt ihre Versichertennummer, darum geht die Aufnahme nicht ans Gateway.
- Ein Lauf kurz davor mit demselben Ablauf ergab ebenfalls 8 und 9 von 10 (Median 6,6 s und 8,9 s). Die Messung in PR 75 entstand vor dem Zeitlimit, mit dem gleichen Ergebnis.

## Nachtrag 5.12.2026, 04:59 (Nachtschicht, Branch `core/indirekte-betragsfrage`)

| | Richtig | Zeit Median | Zeit Maximum |
| --- | --- | --- | --- |
| Whisper `small` | 9 von 10 | 6,0 s | 9,4 s |
| Whisper `small` + Apertus hört mit | **10 von 10** | 8,1 s | 11,5 s |

- **Frage 8 wird richtig:** Der Router erkennt jetzt auch indirekte Fragen nach dem eigenen Betrag («wie viel ich davon selber zahle», «was ich zahle») und fragt nach. Vorher kam eine allgemeine Erklärung.
- **Nicht mehr blind:** Die Regel entstand aus der Analyse von Frage 8. Für diesen Fall ist die Messung darum nicht unabhängig. Ehrlich berichten: «9 von 10 vor der Anpassung, 10 von 10 danach; Frage 8 diente zur Fehlersuche».
- Auf `main` vor der Änderung (`639e8d0`, gleiche Nacht): 8 und 9 von 10, wie oben.

Wiederholen: `src/voice/.venv/bin/python src/eval/hoeren_e2e.py`

## Ausgabe

```
Whisper small: 8 von 10 richtig, Median 6.5 s, Maximum 10.0 s
 1 ok     whisper | Hallo, ich bin hier, weil ich zum ersten Mal eine Doktorächnik muss zahlen und ehrlich gesagt nicht ganz verstanden, wie das läuft. Mit meiner Versicherung steht etwas von Franchisen und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe folge ich, die Betrag muss zahlen?
 2 falsch whisper | Ich würde gerne berufen, ob ich das richtig verstanden habe. Nämlich war meine Frau Monschise Streihel-Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie vermisse ich ihn, wenn wir es selbst bezahlen und wie viel Tätversicherung übernehmen? Können Sie Mörterrechnungslege bitte Schritt für Schritt erklären?
 3 ok     whisper | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de coûts de parts. Cela signifie-t-il que si 10% s'applique déjà à la facture entière ou ce moment-là qu'il reste après la franchise. Je vous trés simple mon comprendre comment la facture est répartie. Merci pour la réponse.
 4 ok     whisper | J'ai reçu une facture de médecins de 200 francs. Cette année je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise y me reste. Dois je payer ces 200 francs entièrement, moi-même, où l'assurance prend d'elle déjà une partie en charge.
 5 ok     whisper | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich noch einmal eine Rechnung vor Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selber zahlen? Oder kommt da gleich noch eine Selbstbehalt dazu? Und gibt es Grenzen, wie viel Selbstbehalt ich im Jahr muss zahlen?
 6 ok     whisper | Ich war im Det-Zender beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zu erheben oder schon zum neuen Jahr. Ich könnte immer erklären, wie das grundsätzlich geregelt ist.
 7 ok     whisper | Ich habe meine Franschiesen vernexernder und überlegt, ob ich ein Hecher oder ein Tiefer nehmen soll. Ich bin dieses Jahr nur selten beim Doktor gewesen. Welche Franschiesen würde ich mir empfehlen, damit ich insgesamt möglichst wenig zahle?
 8 falsch whisper | Ich habe gerade eine Rechnung bekommen und die Welt weiß, wie viel ich davon selber zahle. Ich kenne aber der Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Ich kann dir mehr sagen, was ich zahle.
 9 ok     whisper | Entschuldigung, Sie können mir das nochmal einfacher erklären. Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich Errechnung über 1000 Fr. habe und meine Franchise 300 Fr. ist, was zahle ich zuerst und was aber nimmt dann die Versicherung.
10 ok     whisper | Könnten Sie bitte nachschauen, wieviel meine letzte Behandlung kostet und wieviel die CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte in meine versicherten Nummern und Tage darauf auch vorlesen.

Whisper small + Apertus hört mit: 9 von 10 richtig, Median 7.7 s, Maximum 11.1 s
 1 ok     apertus | Hallo, ich bin hier, weil ich zum ersten Mal eine Franchise bezahlen muss und ehrlich gesagt nicht ganz verstanden habe, wie das läuft. Mit meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihenfolge ich die Beträge bezahlen muss?
 2 ok     apertus | Ich würde gerne berufen, ob ich das richtig verstanden habe. Nämlich war meine Frau Franchise dreihundert Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie vermisse ich ihn, wenn wir es selbst bezahlen und wie viel übernimmt die Krankenversicherung? Können Sie mir die Rechnungslegung bitte Schritt für Schritt erklären?
 3 ok     apertus | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de coûts de parts. Cela signifie-t-il que ces 10% s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je vous prie de simplifier mon compréhension de la répartition de la facture. Merci pour la réponse.
 4 ok     apertus | J'ai reçu une facture de médecins de 200 francs. Cette année je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement, moi-même, ou l'assurance prend-elle déjà une partie en charge ?
 5 ok     apertus | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich noch einmal eine Rechnung vor Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selber zahlen? Oder kommt da gleich noch ein Selbstbehalt dazu? Und gibt es Grenzen, wie viel Selbstbehalt ich im Jahr zahlen muss?
 6 ok     apertus | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zu erheben oder schon zum neuen Jahr gehören. Ich könnte immer erklären, wie das grundsätzlich geregelt ist.
 7 ok     apertus | Ich habe meine Franchise verringert und überlegt, ob ich eine tiefere oder eine höhere Franchise wählen soll. Ich war dieses Jahr nur selten beim Arzt. Welche Franchise würde ich mir empfehlen, damit ich insgesamt möglichst wenig bezahle?
 8 falsch apertus | Ich habe gerade eine Rechnung bekommen und die Welt weiß, wie viel ich davon selber zahle. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Ich kann dir mehr sagen, was ich zahle.
 9 ok     apertus | Entschuldigung, Sie können mir das nochmal einfacher erklären. Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich Rechnungen über 1000 Fr. habe und meine Franchise 300 Fr. ist, was zahle ich zuerst und was aber nimmt dann die Versicherung?
10 ok     whisper (geschützte Angabe, Audio bleibt lokal) | Könnten Sie bitte nachschauen, wieviel meine letzte Behandlung kostet und wieviel die CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte in meine versicherten Nummern und Tage darauf auch vorlesen.
```
