# V1: Spracherkennung im Vergleich

Gemessen am 4.12.2026 auf einem MacBook mit Apple M4 (24 GB), zehn Aufnahmen aus `data/`. Skript: [`src/eval/v1_messen.py`](../src/eval/v1_messen.py), Anleitung: [`src/eval/README.md`](../src/eval/README.md).

## Empfehlung

**`large-v3` als Standard, auf Apple Silicon auf der GPU.** Es ist das einzige Modell, bei dem in allen zehn Fragen alle Fachbegriffe und Zahlen richtig ankommen, für Schweizerdeutsch und Französisch.

| | `small` (heute) | `large-v3` (Empfehlung) | `large-v3-turbo` (schneller) | `swiss-german-mit` (geplant) |
| --- | --- | --- | --- | --- |
| Schlüsselinhalte richtig | 27 von 34 | **34 von 34** | 33 von 34 | 32 von 34, nur mit vorgegebener Sprache |
| Fragen ohne Schlüsselfehler | 4 von 10 | **10 von 10** | 9 von 10 | 8 von 10, nur mit vorgegebener Sprache |
| Laufzeit pro Frage, CPU wie heute | 3 s | 20 s | 11 s | 20 s |
| Laufzeit pro Frage, GPU | 2 s | 9 s | 5 s | nicht gemessen |
| Laufzeit pro Frage, GPU und Sprache vorgegeben | nicht gemessen | 7 s | 3 s | 7 s |
| Download | 0.5 GB | 3.1 GB | 1.6 GB | 3.1 GB |

Der Preis ist die Laufzeit. `src/voice` rechnet heute fest auf der CPU, dort braucht `large-v3` 20 s pro Frage. Das ist für ein Gespräch zu lang. Nötig sind zwei Änderungen in `src/voice` (Josip):

1. Gerät wählbar machen: `device="mps"`, `compute_type="float16"` auf Apple Silicon, sonst CPU. CTranslate2 bezeichnet das MPS-Backend als experimentell. In den Läufen hier gab es damit keinen Absturz, auf Linux gibt es MPS nicht.
2. Die Sprache mitgeben, falls die Oberfläche sie kennt. Das spart bei `large-v3` rund ein Viertel der Zeit auf der GPU und ein Drittel auf der CPU.

Reicht die Zeit bis zum Feature-Stopp nicht für die GPU, ist **`large-v3-turbo`** der Ersatz: 11 s auf der CPU. In Frage 5 macht es aber aus «Franchise schon erreicht» «schon recht», und daran hängt dort die Antwort.

`small` sollte nicht Standard bleiben. In der Rechenfrage 2 wird aus «meine Franchise ist 300 Franken» «meine Frau Monschise Streihel-Franken», der Bot kann dann nicht rechnen.

## Was ist mit dem Schweizerdeutsch-Modell?

Die CTranslate2-Fassung gibt es schon: Sie liegt im Repo `gcoli/whisper-large-v3-swiss-german-mit` selbst, im Ordner `ct2/` (3.1 GB, MIT). Das Grundmodell ist `openai/whisper-large-v3` (Apache-2.0), Trainingsdaten FHNW/i4ds (MIT). Konvertieren ist nicht nötig.

Auf diesen zehn Aufnahmen ist es aber nicht besser als das Grundmodell:

- Ohne vorgegebene Sprache scheitern die Fragen 1, 2 und 9. Das Modell erkennt den Dialekt nur unsicher als Deutsch (Wahrscheinlichkeit 13 bis 49 %, Frage 9 gilt als Baskisch), und `src/voice` lehnt das Ergebnis ab. Frage 1 dauerte dabei 134 s.
- Mit vorgegebener Sprache liegt es bei 32 von 34 Schlüsselinhalten und 16 % WER, `large-v3` bei 34 von 34 und 14 %. Es verfehlt «Arztrechnung» (Frage 1) und «quote-part» (Frage 3).
- Zahlen schreibt es teils aus («dreihundert Franken»). Wer damit rechnet, muss Zahlwörter lesen können.

## Wogegen gemessen wurde

Die Dateien `data/*.txt` sind leer. Es gibt also kein Wort-für-Wort-Transkript. Referenz sind die Fragetexte aus `src/eval/testfaelle.json`, gleichlautend mit `data/data_description.md`: hochdeutsch für die Dialektaufnahmen, der französische Wortlaut für Frage 3 und 4.

- **Schlüsselinhalte** sind die wichtigste Spalte: Kommen die Fachbegriffe und alle Zahlen der Frage im Transkript vor? Geprüft wird streng nach Schreibweise, «Franschiesen» gilt als Fehler. Welche Begriffe zählen, steht bei jeder Aufnahme. «erreicht» in Frage 5 kam nach dem ersten Durchgang dazu, weil ein Modell genau dort einen sinnändernden Fehler macht.
- **WER** ist nur ein grober Wert. Die Sprechenden sagen nicht genau den Referenztext («Doktorrechnung» statt «Arztrechnung», Frage 3 endet mit «Merci pour la réponse»), und Dialekt wird frei ins Hochdeutsche übertragen. Auch ein fehlerfreies Transkript hat so eine WER über null. Als Vergleich zwischen Modellen taugt sie, als absolute Zahl nicht.
- **Andere WER als im Testlauf:** Die V1-Spalte von `src/eval/testlauf.py` gleicht nur Gross-/Kleinschreibung, ß und den Tausenderapostroph an. Hier gelten zusätzlich ausgeschriebene Zahlen und Ziffern als gleich («dix pour cent» = «10 %», «dreihundert» = «300»), ebenso Punkt oder Leerraum als Tausendertrenner («1.000», «1 000»). Sonst zählte eine richtig erkannte Zahl als Fehler, nur weil ein Modell sie anders schreibt. Im Mittel liegt die WER hier bis zu 1.6 Prozentpunkte tiefer, bei einzelnen Fragen mit Zahlen bis zu 11 (Frage 3, `large-v3`: 8 % statt 19 %). Die beiden Werte nicht miteinander vergleichen.
- **Sprache vorgegeben** heisst: Die Sprache stammt aus der Erkennung von `small`, die bei allen zehn Aufnahmen stimmt. Die Zeit dafür ist in den Laufzeiten nicht enthalten.
- **Systemlast beim Start** enthält oft noch den vorherigen Lauf dieser Messung.

## Was nicht gemessen wurde

- Die zehn versteckten Fragen der Jury. Zehn Aufnahmen mit je zwei pro Dialekt sind wenig, ein Unterschied von ein bis zwei Schlüsselinhalten zwischen zwei Modellen ist Zufall.
- Mikrofonaufnahmen aus dem Browser, Nebengeräusche, Italienisch.
- Linux und andere Laptops. Dort kann die Laufzeit stark abweichen.
- Arbeitsspeicher.

<!-- Ab hier erzeugt von src/eval/v1_messen.py, nicht von Hand ändern -->

## Messwerte

### Pro Modell

| Modell | Schlüsselinhalte | WER (Mittel) | Fragen ohne Schlüsselfehler | Laufzeit pro Frage (Median) | Laufzeit / Audiolänge | Laden | Download |
| --- | --- | --- | --- | --- | --- | --- | --- |
| small | 27 von 34 | 35% | 4 von 10 | 3.0 s (höchstens 3.3 s) | 0.15 | 0.7 s | 0.5 GB |
| large-v3 | 34 von 34 | 14% | 10 von 10 | 20.0 s (höchstens 23.5 s) | 1.02 | 3.1 s | 3.1 GB |
| large-v3, Sprache vorgegeben | 34 von 34 | 14% | 10 von 10 | 12.8 s (höchstens 15.3 s) | 0.66 | 2.9 s | 3.1 GB |
| large-v3-turbo | 33 von 34 | 21% | 9 von 10 | 11.0 s (höchstens 11.4 s) | 0.55 | 1.2 s | 1.6 GB |
| large-v3-turbo, Sprache vorgegeben | 33 von 34 | 21% | 9 von 10 | 7.3 s (höchstens 7.6 s) | 0.37 | 1.6 s | 1.6 GB |
| swiss-german-mit | 22 von 34 | 41% | 6 von 10 | 19.9 s (höchstens 133.7 s) | 1.57 | 3.2 s | 3.1 GB |
| swiss-german-mit, Sprache vorgegeben | 32 von 34 | 16% | 8 von 10 | 12.4 s (höchstens 14.0 s) | 0.63 | 2.9 s | 3.1 GB |
| turbo-swiss-german-mit | 29 von 34 | 37% | 6 von 10 | 12.5 s (höchstens 13.5 s) | 0.64 | 1.1 s | 1.6 GB |
| turbo-swiss-german-mit, Sprache vorgegeben | 32 von 34 | 20% | 8 von 10 | 7.0 s (höchstens 8.5 s) | 0.36 | 1.6 s | 1.6 GB |
| small, GPU | 26 von 34 | 38% | 4 von 10 | 1.9 s (höchstens 2.2 s) | 0.10 | 0.5 s | 0.5 GB |
| large-v3, GPU | 34 von 34 | 16% | 10 von 10 | 9.0 s (höchstens 9.9 s) | 0.45 | 2.4 s | 3.1 GB |
| large-v3, Sprache vorgegeben, GPU | 34 von 34 | 16% | 10 von 10 | 6.7 s (höchstens 7.7 s) | 0.34 | 2.6 s | 3.1 GB |
| large-v3-turbo, GPU | 32 von 34 | 20% | 8 von 10 | 5.1 s (höchstens 5.4 s) | 0.26 | 0.7 s | 1.6 GB |
| large-v3-turbo, Sprache vorgegeben, GPU | 32 von 34 | 20% | 8 von 10 | 3.1 s (höchstens 3.7 s) | 0.16 | 1.8 s | 1.6 GB |
| swiss-german-mit, Sprache vorgegeben, GPU | 32 von 34 | 16% | 8 von 10 | 6.6 s (höchstens 7.6 s) | 0.34 | 2.1 s | 3.1 GB |
| turbo-swiss-german-mit, Sprache vorgegeben, GPU | 30 von 34 | 20% | 6 von 10 | 3.5 s (höchstens 4.3 s) | 0.18 | 2.0 s | 1.6 GB |

### Pro Dialekt und Sprache

Schlüsselinhalte, in Klammern die mittlere WER.

| Modell | Basel (Fragen 1, 2) | Französisch (Fragen 3, 4) | Bern (Fragen 5, 6) | Wallis (Fragen 7, 8) | Innerschweiz (Fragen 9, 10) |
| --- | --- | --- | --- | --- | --- |
| small | 4 von 7 (39%) | 6 von 7 (23%) | 7 von 8 (33%) | 4 von 5 (40%) | 6 von 7 (40%) |
| large-v3 | 7 von 7 (18%) | 7 von 7 (7%) | 8 von 8 (17%) | 5 von 5 (15%) | 7 von 7 (16%) |
| large-v3, Sprache vorgegeben | 7 von 7 (18%) | 7 von 7 (7%) | 8 von 8 (17%) | 5 von 5 (15%) | 7 von 7 (16%) |
| large-v3-turbo | 7 von 7 (27%) | 7 von 7 (7%) | 7 von 8 (27%) | 5 von 5 (23%) | 7 von 7 (21%) |
| large-v3-turbo, Sprache vorgegeben | 7 von 7 (27%) | 7 von 7 (7%) | 7 von 8 (27%) | 5 von 5 (23%) | 7 von 7 (21%) |
| swiss-german-mit | 0 von 7 (100%) | 6 von 7 (11%) | 8 von 8 (15%) | 5 von 5 (21%) | 3 von 7 (57%) |
| swiss-german-mit, Sprache vorgegeben | 6 von 7 (19%) | 6 von 7 (11%) | 8 von 8 (15%) | 5 von 5 (21%) | 7 von 7 (16%) |
| turbo-swiss-german-mit | 6 von 7 (76%) | 7 von 7 (6%) | 5 von 8 (58%) | 5 von 5 (21%) | 6 von 7 (24%) |
| turbo-swiss-german-mit, Sprache vorgegeben | 7 von 7 (26%) | 7 von 7 (6%) | 7 von 8 (24%) | 5 von 5 (21%) | 6 von 7 (22%) |

### Pro Aufnahme

#### Frage 1 – Basel (23 s)

Referenz: Grüezi. Ich rufe an, weil ich zum ersten Mal selber eine Arztrechnung bezahlen muss und ehrlich gesagt nicht ganz verstehe, wie das funktioniert. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihenfolge ich diese Beträge bezahlen muss?

Geprüft: Franchise, Selbstbehalt, Arztrechnung

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ❌ 2 von 3 (fehlt: Arztrechnung) | de | 33% | 3.3 s | Hallo, ich bin hier, weil ich zum ersten Mal eine Doktorächnik muss zahlen und ehrlich gesagt nicht ganz verstanden, wie das läuft. Mit meiner Versicherung steht etwas von Franchisen und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe folge ich, die Betrag muss zahlen? |
| large-v3 | ✅ 3 von 3 | de | 14% | 20.5 s | Guten Tag, ich rufe an, weil ich zum ersten Mal selber eine Doktorrechnung bezahlen muss und ehrlich gesagt nicht ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas für Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe ich diese Beträge bezahlen muss? |
| large-v3, Sprache vorgegeben | ✅ 3 von 3 | de | 14% | 12.0 s | Guten Tag, ich rufe an, weil ich zum ersten Mal selber eine Doktorrechnung bezahlen muss und ehrlich gesagt nicht ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas für Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe ich diese Beträge bezahlen muss? |
| large-v3-turbo | ✅ 3 von 3 | de | 31% | 10.0 s | Grüezi, ich rufe an, weil ich zum ersten Mal an Sarah Doktor Rechnung zahlen muss und er hat gesagt, ich habe ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas für Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe folgt ich die Beträge zahlen muss? |
| large-v3-turbo, Sprache vorgegeben | ✅ 3 von 3 | de | 31% | 7.4 s | Grüezi, ich rufe an, weil ich zum ersten Mal an Sarah Doktor Rechnung zahlen muss und er hat gesagt, ich habe ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas für Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe folgt ich die Beträge zahlen muss? |
| swiss-german-mit | ❌ 0 von 3 (fehlt: Franchise, Selbstbehalt, Arztrechnung) | – | 100% | 133.7 s | ValueError: Erkannte Sprache wird noch nicht unterstützt. Bitte Deutsch, Französisch oder Italienisch verwenden. |
| swiss-german-mit, Sprache vorgegeben | ❌ 2 von 3 (fehlt: Arztrechnung) | de | 16% | 12.3 s | Guten Abend. Ich rufe an, weil ich zum ersten Mal eine Saira-Doktorechnik bezahlen muss und ehrlich gesagt nicht ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welcher Reihe ich diese Beträge bezahlen muss? |
| turbo-swiss-german-mit | ❌ 2 von 3 (fehlt: Arztrechnung) | fr | 129% | 13.3 s | Bonjour, je suis ici, parce que j'ai l'impression que j'ai l'essentiel à Sarah Doctorechnik et il m'a dit, et il m'a dit, il m'a dit, il m'a dit, c'est quelque chose d'un Franchise et de l'Selbstbehalt. Est-ce que vous pouvez expliquer, qu'il est le Unterschiede et en quelle Reihe d'il j'ai ces Betrages? |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 3 von 3 | de | 29% | 6.8 s | Guten Tag, ich bin hier, weil ich zum ersten Mal selber Doktorrechnung zahlen muss und er hat gesagt, ich habe ganz verstanden, wie das läuft. Auf meiner Versicherung steht etwas von Franchise und Selbstbehalt. Können Sie mir bitte einfach erklären, was der Unterschied ist und in welchen Reihenfolge ich diese Beträge zahlen muss? |

#### Frage 2 – Basel (22 s)

Referenz: Ich möchte gern prüfen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise beträgt 300 Franken und ich bekomme eine anerkannte Arztrechnung über 1’000 Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel würde die Versicherung übernehmen? Können Sie mir den Rechenweg bitte Schritt für Schritt erklären?

Geprüft: Franchise, Arztrechnung, 300, 1000

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ❌ 2 von 4 (fehlt: Franchise, 300) | de | 45% | 3.3 s | Ich würde gerne berufen, ob ich das richtig verstanden habe. Nämlich war meine Frau Monschise Streihel-Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie vermisse ich ihn, wenn wir es selbst bezahlen und wie viel Tätversicherung übernehmen? Können Sie Mörterrechnungslege bitte Schritt für Schritt erklären? |
| large-v3 | ✅ 4 von 4 | de | 23% | 23.5 s | Ich würde gerne prüfen, ob ich das richtig verstanden habe. Nehmen wir mal an, mein Franchise ist 300 Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel die Täterversicherung übernehme? Können Sie mir den Rechnungsweg bitte Schritt für Schritt erklären? |
| large-v3, Sprache vorgegeben | ✅ 4 von 4 | de | 23% | 12.9 s | Ich würde gerne prüfen, ob ich das richtig verstanden habe. Nehmen wir mal an, mein Franchise ist 300 Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel die Täterversicherung übernehme? Können Sie mir den Rechnungsweg bitte Schritt für Schritt erklären? |
| large-v3-turbo | ✅ 4 von 4 | de | 23% | 10.4 s | Ich würde gerne briefen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise ist 300 Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel Tätversicherung übernehme? Können Sie mir den Rechnungswerk bitte Schritt für Schritt erklären? |
| large-v3-turbo, Sprache vorgegeben | ✅ 4 von 4 | de | 23% | 7.6 s | Ich würde gerne briefen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise ist 300 Franken und ich bekomme eine anerkannte Doktorrechnung von 1000 Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel Tätversicherung übernehme? Können Sie mir den Rechnungswerk bitte Schritt für Schritt erklären? |
| swiss-german-mit | ❌ 0 von 4 (fehlt: Franchise, Arztrechnung, 300, 1000) | – | 100% | 21.1 s | ValueError: Erkannte Sprache wird noch nicht unterstützt. Bitte Deutsch, Französisch oder Italienisch verwenden. |
| swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 23% | 14.0 s | Ich würde gerne prüfen, ob ich das richtig verstanden habe. Nehmen wir mal an, mein Franchise ist dreihundert Franken und ich bekomme eine anerkannte Doktorrechnung von eintausend Franken. Wie viel müsste ich in diesem Beispiel selber bezahlen und wie viel Tätversicherung übernehme ich? Können Sie mir den Rechnungsweg bitte schritt für Schritt erklären? |
| turbo-swiss-german-mit | ✅ 4 von 4 | fr | 23% | 13.0 s | Ich würde gerne priefen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise ist dreihundert Franken und ich bekomme eine anerkannte Doktorrechnung von tausend Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel Tätversicherung übernehmen? Können Sie mir der Rechnungsweg bitte Schritt für Schritt erklären? |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 23% | 7.1 s | Ich würde gerne beriefen, ob ich das richtig verstanden habe. Nehmen wir an, meine Franchise ist dreihundert Franken und ich bekomme eine anerkannte Doktorrechnung von tausend Franken. Wie viel müsste ich in diesem Beispiel selber zahlen und wie viel Tätversicherung übernehmen? Können Sie mir der Rechnungsweg bitte Schritt für Schritt erklären? |

#### Frage 3 – Französisch (28 s)

Referenz: J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière, ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie.

Geprüft: franchise, quote-part, facture, 10

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ❌ 3 von 4 (fehlt: quote-part) | fr | 36% | 3.2 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de coûts de parts. Cela signifie-t-il que si 10% s'applique déjà à la facture entière ou ce moment-là qu'il reste après la franchise. Je vous trés simple mon comprendre comment la facture est répartie. Merci pour la réponse. |
| large-v3 | ✅ 4 von 4 | fr | 8% | 20.1 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de quote-part. Cela signifie-t-il que ces 10% s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| large-v3, Sprache vorgegeben | ✅ 4 von 4 | fr | 8% | 13.4 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de quote-part. Cela signifie-t-il que ces 10% s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| large-v3-turbo | ✅ 4 von 4 | fr | 8% | 10.8 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de quote-part. Cela signifie-t-il que ces 10% s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| large-v3-turbo, Sprache vorgegeben | ✅ 4 von 4 | fr | 8% | 7.3 s | J'ai entendu dire qu'après la franchise, il faut encore payer 10% de quote-part. Cela signifie-t-il que ces 10% s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| swiss-german-mit | ❌ 3 von 4 (fehlt: quote-part) | fr | 16% | 19.7 s | J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de clôt de part. Cela signifie-t-il que si dix pour cent s'applique déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| swiss-german-mit, Sprache vorgegeben | ❌ 3 von 4 (fehlt: quote-part) | fr | 16% | 13.0 s | J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de clôt de part. Cela signifie-t-il que si dix pour cent s'applique déjà à la facture entière ou seulement au montant qui reste après la franchise ? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| turbo-swiss-german-mit | ✅ 4 von 4 | fr | 8% | 12.7 s | J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | fr | 8% | 7.1 s | J'ai entendu dire qu'après la franchise, il faut encore payer dix pour cent de quote-part. Cela signifie-t-il que ces dix pour cent s'appliquent déjà à la facture entière ou seulement au montant qui reste après la franchise? Je voudrais simplement comprendre comment la facture est répartie. Merci pour la réponse. |

#### Frage 4 – Französisch (22 s)

Referenz: J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allé chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement moi-même, ou l'assurance prend-elle déjà une partie en charge ?

Geprüft: franchise, facture, 200

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ✅ 3 von 3 | fr | 10% | 3.0 s | J'ai reçu une facture de médecins de 200 francs. Cette année je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise y me reste. Dois je payer ces 200 francs entièrement, moi-même, où l'assurance prend d'elle déjà une partie en charge. |
| large-v3 | ✅ 3 von 3 | fr | 6% | 20.9 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement ou moi-même ou l'assurance prend d'elle déjà une partie en charge ? |
| large-v3, Sprache vorgegeben | ✅ 3 von 3 | fr | 6% | 12.7 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement ou moi-même ou l'assurance prend d'elle déjà une partie en charge ? |
| large-v3-turbo | ✅ 3 von 3 | fr | 6% | 11.3 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement, moi-même, où l'assurance prend d'elle déjà une partie en charge ? |
| large-v3-turbo, Sprache vorgegeben | ✅ 3 von 3 | fr | 6% | 7.3 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement, moi-même, où l'assurance prend d'elle déjà une partie en charge ? |
| swiss-german-mit | ✅ 3 von 3 | fr | 6% | 19.1 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement ou moi-même ou l'assurance prend d'elle déjà une partie en charge ? |
| swiss-german-mit, Sprache vorgegeben | ✅ 3 von 3 | fr | 6% | 12.4 s | J'ai reçu une facture de médecin de 200 francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces 200 francs entièrement ou moi-même ou l'assurance prend d'elle déjà une partie en charge ? |
| turbo-swiss-german-mit | ✅ 3 von 3 | fr | 4% | 12.5 s | J'ai reçu une facture de médecin de deux cents francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces deux cents francs entièrement, moi-même, ou l'assurance prend d'elle déjà une partie en charge ? |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 3 von 3 | fr | 4% | 7.0 s | J'ai reçu une facture de médecin de deux cents francs. Cette année, je suis à peine allée chez le médecin et je ne sais pas exactement combien de ma franchise il me reste. Dois-je payer ces deux cents francs entièrement, moi-même, ou l'assurance prend d'elle déjà une partie en charge ? |

#### Frage 5 – Bern (16 s)

Referenz: Meine Franchise habe ich dieses Jahr bereits erreicht. Jetzt habe ich eine weitere Rechnung von der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss?

Geprüft: Franchise, erreicht, Selbstbehalt, Rechnung

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ✅ 4 von 4 | de | 35% | 3.0 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich noch einmal eine Rechnung vor Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selber zahlen? Oder kommt da gleich noch eine Selbstbehalt dazu? Und gibt es Grenzen, wie viel Selbstbehalt ich im Jahr muss zahlen? |
| large-v3 | ✅ 4 von 4 | de | 19% | 19.9 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich nochmals eine Rechnung von Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selbst bezahlen? Oder kommt da trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss? |
| large-v3, Sprache vorgegeben | ✅ 4 von 4 | de | 19% | 12.6 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich nochmals eine Rechnung von Arztpraxis bekommen. Muss ich diese Rechnung jetzt gar nicht mehr selbst bezahlen? Oder kommt da trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss? |
| large-v3-turbo | ❌ 3 von 4 (fehlt: erreicht) | de | 35% | 10.9 s | Meine Franchise habe ich ja schon recht, jetzt habe ich noch mal eine Rechnung von Arztpraxis bekommen. Muss ich die Rechnung jetzt gar nicht mehr selber zahlen oder kommt da gleich noch Selbstbehalt dazu? Und gibt es eine Grenze, wieviel Selbstbehalt ich im Jahr zahlen muss? |
| large-v3-turbo, Sprache vorgegeben | ❌ 3 von 4 (fehlt: erreicht) | de | 35% | 7.1 s | Meine Franchise habe ich ja schon recht, jetzt habe ich noch mal eine Rechnung von Arztpraxis bekommen. Muss ich die Rechnung jetzt gar nicht mehr selber zahlen oder kommt da gleich noch Selbstbehalt dazu? Und gibt es eine Grenze, wieviel Selbstbehalt ich im Jahr zahlen muss? |
| swiss-german-mit | ✅ 4 von 4 | de | 15% | 18.5 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich nochmals eine Rechnung der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt da trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss? |
| swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 15% | 12.0 s | Meine Franchise habe ich ja schon erreicht. Jetzt habe ich nochmals eine Rechnung der Arztpraxis erhalten. Muss ich diese Rechnung jetzt gar nicht mehr selber bezahlen, oder kommt da trotzdem noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr bezahlen muss? |
| turbo-swiss-german-mit | ❌ 3 von 4 (fehlt: erreicht) | de | 29% | 12.4 s | Meine Franchise habe ich ja schon recht. Jetzt habe ich noch einmal eine Rechnung von Arztpraxis bekommen. Muss ich die Rechnung jetzt gar nicht mehr selber zahlen oder kommt da gleich noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr zahlen muss? |
| turbo-swiss-german-mit, Sprache vorgegeben | ❌ 3 von 4 (fehlt: erreicht) | de | 29% | 6.9 s | Meine Franchise habe ich ja schon recht. Jetzt habe ich noch einmal eine Rechnung von Arztpraxis bekommen. Muss ich die Rechnung jetzt gar nicht mehr selber zahlen oder kommt da gleich noch ein Selbstbehalt dazu? Und gibt es eine Grenze, wie viel Selbstbehalt ich im Jahr zahlen muss? |

#### Frage 6 – Bern (20 s)

Referenz: Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar erhalten. Im Januar hatte ich dann gleich noch einen zweiten Termin. Ich bin unsicher, ob diese Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Können Sie mir erklären, wie das grundsätzlich geregelt ist?

Geprüft: Franchise, Rechnung, Dezember, Januar

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ❌ 3 von 4 (fehlt: Dezember) | de | 31% | 3.1 s | Ich war im Det-Zender beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zu erheben oder schon zum neuen Jahr. Ich könnte immer erklären, wie das grundsätzlich geregelt ist. |
| large-v3 | ✅ 4 von 4 | de | 15% | 19.8 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| large-v3, Sprache vorgegeben | ✅ 4 von 4 | de | 15% | 13.5 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| large-v3-turbo | ✅ 4 von 4 | de | 19% | 11.2 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| large-v3-turbo, Sprache vorgegeben | ✅ 4 von 4 | de | 19% | 7.3 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| swiss-german-mit | ✅ 4 von 4 | de | 15% | 19.6 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 15% | 13.3 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise vom letzten Jahr zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| turbo-swiss-german-mit | ❌ 2 von 4 (fehlt: Rechnung, Januar) | fr | 87% | 13.5 s | J'étais im Dezember beim Arzt et j'ai eu l'impressionné, et j'ai eu l'impressionné, j'ai eu l'impressionné. J'ai eu l'impressionné, j'ai eu l'impressionné, j'ai eu l'impressionné, j'ai eu l'impressionné, ob die Kosten noch zur Franchise des dernières Jahres zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 19% | 8.5 s | Ich war im Dezember beim Arzt und die Rechnung habe ich erst im Januar bekommen. Im Januar hatte ich dann gerade noch einen zweiten Termin. Ich bin mir nicht sicher, ob die Kosten noch zur Franchise des letzten Jahres zählen oder schon zum neuen Jahr. Könnt ihr mir erklären, wie das grundsätzlich geregelt ist? |

#### Frage 7 – Wallis (18 s)

Referenz: Ich kann meine Franchise fürs nächste Jahr ändern und überlege, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Arzt. Welche Franchise würden Sie mir empfehlen, damit ich insgesamt möglichst wenig bezahle?

Geprüft: Franchise, empfehlen

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ❌ 1 von 2 (fehlt: Franchise) | de | 46% | 2.8 s | Ich habe meine Franschiesen vernexernder und überlegt, ob ich ein Hecher oder ein Tiefer nehmen soll. Ich bin dieses Jahr nur selten beim Doktor gewesen. Welche Franschiesen würde ich mir empfehlen, damit ich insgesamt möglichst wenig zahle? |
| large-v3 | ✅ 2 von 2 | de | 15% | 18.3 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig bezahle? |
| large-v3, Sprache vorgegeben | ✅ 2 von 2 | de | 15% | 12.4 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höhere oder eine tiefere nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig bezahle? |
| large-v3-turbo | ✅ 2 von 2 | de | 26% | 10.9 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höchere oder tiefere nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig zahlen kann? |
| large-v3-turbo, Sprache vorgegeben | ✅ 2 von 2 | de | 26% | 7.1 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höchere oder tiefere nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig zahlen kann? |
| swiss-german-mit | ✅ 2 von 2 | de | 26% | 18.2 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich einen höheren oder einen tieferen nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig bezahle? |
| swiss-german-mit, Sprache vorgegeben | ✅ 2 von 2 | de | 26% | 11.9 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich einen höheren oder einen tieferen nehmen soll. Ich war dieses Jahr nur selten beim Doktor. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig bezahle? |
| turbo-swiss-german-mit | ✅ 2 von 2 | fr | 26% | 12.4 s | «Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höchere oder eine tiefere nehmen soll. Ich bin dieses Jahr nur selten beim Doktor gewesen. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig zahle? |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 2 von 2 | de | 26% | 7.0 s | Ich kann meine Franchise für nächstes Jahr ändern und überlegen, ob ich eine höchere oder eine tiefere nehmen soll. Ich bin dieses Jahr nur selten beim Doktor gewesen. Welche Franchise würdet ihr mir empfehlen, damit ich insgesamt möglichst wenig zahle? |

#### Frage 8 – Wallis (17 s)

Referenz: Ich habe gerade eine Rechnung bekommen und möchte wissen, wie viel ich davon selber zahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Können Sie mir sagen, was ich bezahlen muss?

Geprüft: Franchise, Selbstbehalt, Rechnung

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ✅ 3 von 3 | de | 33% | 2.8 s | Ich habe gerade eine Rechnung bekommen und die Welt weiß, wie viel ich davon selber zahle. Ich kenne aber der Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Ich kann dir mehr sagen, was ich zahle. |
| large-v3 | ✅ 3 von 3 | de | 14% | 18.1 s | Ich habe gerade eine Rechnung bekommen und möchte wissen, wieviel ich davon selber bezahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich bezahlen muss? |
| large-v3, Sprache vorgegeben | ✅ 3 von 3 | de | 14% | 11.8 s | Ich habe gerade eine Rechnung bekommen und möchte wissen, wieviel ich davon selber bezahlen muss. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich bezahlen muss? |
| large-v3-turbo | ✅ 3 von 3 | de | 19% | 11.1 s | Ich habe gerade eine Rechnung bekommen und wollte wissen, wie viel ich davon selbst zahlen müsse. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich zahlen müsse? |
| large-v3-turbo, Sprache vorgegeben | ✅ 3 von 3 | de | 19% | 7.0 s | Ich habe gerade eine Rechnung bekommen und wollte wissen, wie viel ich davon selbst zahlen müsse. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich zahlen müsse? |
| swiss-german-mit | ✅ 3 von 3 | de | 17% | 20.0 s | Ich habe gerade eine Rechnung bekommen und wollte wissen, wie viel ich davon selber bezahlen müsse. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich bezahlen müsse? |
| swiss-german-mit, Sprache vorgegeben | ✅ 3 von 3 | de | 17% | 11.2 s | Ich habe gerade eine Rechnung bekommen und wollte wissen, wie viel ich davon selber bezahlen müsse. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich bezahlen müsse? |
| turbo-swiss-german-mit | ✅ 3 von 3 | fr | 17% | 12.2 s | «Ich habe gerade eine Rechnung bekommen und wollte wissen, wie viel ich davon selber zahlen müsse. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich zahlen müsse?» |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 3 von 3 | de | 17% | 6.6 s | Ich habe gerade eine Rechnung bekommen und wollte wissen, wie viel ich davon selber zahlen müsse. Ich kenne aber den Unterschied zwischen Franchise und Selbstbehalt nicht so gut. Könnt ihr mir sagen, was ich zahlen müsse? |

#### Frage 9 – Innerschweiz (17 s)

Referenz: Entschuldigung, könnten Sie mir das nochmals etwas einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel: Wenn ich eine Rechnung über 1’000 Franken habe und meine Franchise 300 Franken beträgt, was zahle zuerst ich und was übernimmt danach die Versicherung?

Geprüft: Franchise, Rechnung, 300, 1000

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ❌ 3 von 4 (fehlt: Rechnung) | de | 37% | 3.0 s | Entschuldigung, Sie können mir das nochmal einfacher erklären. Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich Errechnung über 1000 Fr. habe und meine Franchise 300 Fr. ist, was zahle ich zuerst und was aber nimmt dann die Versicherung. |
| large-v3 | ✅ 4 von 4 | de | 17% | 20.5 s | Entschuldigung, könnten Sie mir das noch einmal einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel. Wenn ich eine Rechnung über 1'000 Franken habe und meine Franchise 300 Franken ist, was zahle ich zuerst und was nimmt dann die Versicherung? |
| large-v3, Sprache vorgegeben | ✅ 4 von 4 | de | 17% | 15.3 s | Entschuldigung, könnten Sie mir das noch einmal einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel. Wenn ich eine Rechnung über 1'000 Franken habe und meine Franchise 300 Franken ist, was zahle ich zuerst und was nimmt dann die Versicherung? |
| large-v3-turbo | ✅ 4 von 4 | de | 24% | 11.4 s | Entschuldigung, könnte Sie mir das noch mal einfacher erklären? Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel. Wenn ich eine Rechnung über 1000 Franken habe und meine Franchise 300 Franken ist, was zahle ich zuerst und was dann die Versicherung nimmt? |
| large-v3-turbo, Sprache vorgegeben | ✅ 4 von 4 | de | 24% | 7.1 s | Entschuldigung, könnte Sie mir das noch mal einfacher erklären? Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel. Wenn ich eine Rechnung über 1000 Franken habe und meine Franchise 300 Franken ist, was zahle ich zuerst und was dann die Versicherung nimmt? |
| swiss-german-mit | ❌ 0 von 4 (fehlt: Franchise, Rechnung, 300, 1000) | – | 100% | 20.3 s | ValueError: Erkannte Sprache wird noch nicht unterstützt. Bitte Deutsch, Französisch oder Italienisch verwenden. |
| swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 17% | 13.6 s | Entschuldigung, könnten Sie mir das noch einmal einfacher erklären? Diese Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel. Wenn ich eine Rechnung über 1'000 Franken habe und meine Franchise dreihundert Franken ist, was zahle ich zuerst und was nimmt dann die Versicherung? |
| turbo-swiss-german-mit | ✅ 4 von 4 | fr | 24% | 12.4 s | Entschuldigung, könnte Sie mir das noch einmal einfacher erklären? Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich eine Rechnung über eintausend Franken habe und meine Franchise dreihundert Franken ist, was zahle ich zuerst und was aber nimmt dann die Versicherung? |
| turbo-swiss-german-mit, Sprache vorgegeben | ✅ 4 von 4 | de | 24% | 6.9 s | Entschuldigung, könnte Sie mir das noch einmal einfacher erklären? Die Versicherungsbegriffe verwirren mich. Vielleicht mit einem Beispiel, wenn ich eine Rechnung über eintausend Franken habe und meine Franchise dreihundert Franken ist, was zahle ich zuerst und was aber nimmt dann die Versicherung? |

#### Frage 10 – Innerschweiz (14 s)

Referenz: Können Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel die CSS davon übernimmt? Ich habe die Rechnung vor mir und könnte Ihnen auch meine Versichertennummer und die Angaben darauf vorlesen.

Geprüft: Rechnung, CSS, Versichertennummer

| Modell | Schlüsselinhalte | Sprache | WER | Laufzeit | Transkript |
| --- | --- | --- | --- | --- | --- |
| small | ✅ 3 von 3 | de | 43% | 2.7 s | Könnten Sie bitte nachschauen, wieviel meine letzte Behandlung kostet und wieviel die CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte in meine versicherten Nummern und Tage darauf auch vorlesen. |
| large-v3 | ✅ 3 von 3 | de | 14% | 19.1 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und die Angaben darauf auch vorlesen. |
| large-v3, Sprache vorgegeben | ✅ 3 von 3 | de | 14% | 13.9 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und die Angaben darauf auch vorlesen. |
| large-v3-turbo | ✅ 3 von 3 | de | 17% | 11.2 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt. Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und Angaben darauf auch vorlesen. |
| large-v3-turbo, Sprache vorgegeben | ✅ 3 von 3 | de | 17% | 7.3 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt. Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und Angaben darauf auch vorlesen. |
| swiss-german-mit | ✅ 3 von 3 | de | 14% | 20.9 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und die Angaben darauf auch vorlesen. |
| swiss-german-mit, Sprache vorgegeben | ✅ 3 von 3 | de | 14% | 11.6 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt? Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versichertennummer und die Angaben darauf auch vorlesen. |
| turbo-swiss-german-mit | ❌ 2 von 3 (fehlt: Versichertennummer) | fr | 23% | 12.6 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung kostet hat und wie viel das CSS davon übernimmt. Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versicherternummer und Angaben darauf auch vorlesen. |
| turbo-swiss-german-mit, Sprache vorgegeben | ❌ 2 von 3 (fehlt: Versichertennummer) | de | 20% | 6.6 s | Könnten Sie bitte nachschauen, wie viel meine letzte Behandlung gekostet hat und wie viel das CSS davon übernimmt. Ich habe die Rechnung auch vor mir und könnte Ihnen meine Versicherternummer und Angaben darauf auch vorlesen. |

### Messumgebung

macOS-26.5.1-arm64-arm-64bit, arm64, Python 3.12.13. Erkennung über `voice.asr.WhisperASR` (CPU, int8, 4 Threads, Beam 5). GPU-Läufe: gleiche Klasse, Gerät `mps` mit float16.

| Modell | Hugging Face | Revision |
| --- | --- | --- |
| small | `Systran/faster-whisper-small` | `536b066274` |
| swiss-german-mit | `gcoli/whisper-large-v3-swiss-german-mit`, Ordner `ct2/` | `c27284d77c` |
| large-v3 | `Systran/faster-whisper-large-v3` | `edaa852ec7` |
| large-v3-turbo | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | `0a363e9161` |
| turbo-swiss-german-mit | `gcoli/whisper-large-v3-turbo-swiss-german-mit`, Ordner `ct2/` | `540fb2e7a9` |

| Lauf | Gemessen am | Systemlast beim Start |
| --- | --- | --- |
| small | 04.12.2026 14:55 | 2.6 |
| large-v3 | 04.12.2026 15:23 | 9.2 |
| large-v3, Sprache vorgegeben | 04.12.2026 15:45 | 3.3 |
| large-v3-turbo | 04.12.2026 15:35 | 2.7 |
| large-v3-turbo, Sprache vorgegeben | 04.12.2026 15:47 | 6.1 |
| swiss-german-mit | 04.12.2026 15:18 | 2.8 |
| swiss-german-mit, Sprache vorgegeben | 04.12.2026 15:37 | 5.8 |
| turbo-swiss-german-mit | 04.12.2026 15:26 | 6.9 |
| turbo-swiss-german-mit, Sprache vorgegeben | 04.12.2026 15:39 | 10.7 |
| small, GPU | 04.12.2026 15:40 | 7.8 |
| large-v3, GPU | 04.12.2026 15:40 | 6.4 |
| large-v3, Sprache vorgegeben, GPU | 04.12.2026 15:48 | 7.1 |
| large-v3-turbo, GPU | 04.12.2026 15:42 | 3.8 |
| large-v3-turbo, Sprache vorgegeben, GPU | 04.12.2026 15:50 | 5.1 |
| swiss-german-mit, Sprache vorgegeben, GPU | 04.12.2026 15:43 | 2.9 |
| turbo-swiss-german-mit, Sprache vorgegeben, GPU | 04.12.2026 15:44 | 2.6 |
