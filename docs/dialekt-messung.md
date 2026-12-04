# Dialektfassung: Messung

Gemessen am 4.12.2026 gegen den echten Endpunkt (`swiss-ai/Apertus-v1.5-70B`). Skript: [`src/eval/dialekt_messen.py`](../src/eval/dialekt_messen.py), Anleitung: [`src/eval/README.md`](../src/eval/README.md).

Zwei Stände von `core`, unten nebeneinander mit Commit:

- **`main`**, Commit `f158e73`.
- **`core/dialekt-merkmale`**, Commit `c0dc29b`: der Stand des offenen Pull Requests 55, **nicht `main`**. PR 55 ist nicht gemergt. Er gibt jedem Dialekt eigene Formen im Prompt, verwirft eine Fassung zusätzlich bei geänderten Fachbegriffen, falscher Länge oder anderen Quellenmarken, macht nur einen Versuch und schreibt auch die feste Übergabe nach einer harten Regel um.

## Ergebnis

**Die Formen je Dialekt in PR 55 machen die Dialekte nicht unterscheidbarer, eher im Gegenteil: Der Median der paarweisen Abstände sinkt von 0.29 auf 0.21, und die Blindprobe erkennt auf beiden Ständen nur 1 von 8 Fassungen richtig.** Zahlen und Fachbegriffe bleiben auf beiden Ständen in 7 von 7 Fassungen aus Teil 1 erhalten, die strengeren Prüfungen von PR 55 verwarfen in Teil 1 eine Fassung (Fall 8) und in Teil 2 keine, und der Dialektschritt dauert im Median 3.9 s statt 4.9 s.

Weitere Befunde:

- Nur Walliserdeutsch rückt in PR 55 von den anderen ab: Abstände zu den übrigen sieben zwischen 0.38 und 0.46. Die anderen sieben liegen enger beisammen als auf `main`, das nächste Paar ist St. Gallen und Graubünden mit 0.09 (auf `main` Aargau und Wallis mit 0.11).
- Die Blindprobe ordnet auf PR 55 fünf Fassungen Zürichdeutsch zu, St. Gallen und Graubünden sogar Hochdeutsch; richtig ist nur Zürich. Auf `main` landeten alle acht bei Aargau oder Zürich, richtig war nur Aargau. Die hochdeutsche Kontrolle erkennt sie auf beiden Ständen richtig.
- Ein Modell beurteilt hier die Ausgabe desselben Modells. Das ersetzt kein Urteil von Muttersprachlern. Die Blindprobe zählt nur als Hinweis.
- Die Fassungen bleiben nahe am Hochdeutschen. Beim Gegenlesen fällt auf, dass auf beiden Ständen ganze Satzteile stehen bleiben («Bei einer Rechnung vo 1'000 Franken»). PR 55 ändert vor allem einzelne Wörter wie die Anrede («Si», in Bern «Dir»).
- Die Walliser Fassung in PR 55 beginnt mit «Wier hei e Rechnung» statt «Bei einer Rechnung». Damit ändert sich der Sinn, und keine Prüfung merkt es.
- Fall 10 (feste Übergabe nach der harten Regel zur Versichertennummer) bekommt auf PR 55 eine Dialektfassung, auf `main` ruft `answer()` `umschreiben()` dort gar nicht auf. Dafür fehlt auf PR 55 die Fassung für Fall 8: `umschreiben()` hat sie verworfen. Welche Prüfung verwarf, sieht die Messung nicht.
- Auf keinem Stand fiel eine Fassung wegen des Zeitbudgets von 20 s in `answer()` weg. Der langsamste Aufruf von `umschreiben()` in Teil 2 dauerte auf `main` 17.3 s (Aargauerdeutsch), auf PR 55 11.4 s (Bündnerdeutsch).

## Was die Automatik prüft und was nicht

- **Zahlen gleich:** dieselben Ziffernfolgen in beiden Texten, Tausendertrenner angeglichen (1'000 = 1’000). Das ist keine unabhängige Prüfung: `core` verwirft auf beiden Ständen selbst jede Fassung mit anderen Zahlen. Ausgeschriebene Zahlen prüft sie nicht: Der Ausgangstext in Teil 2 sagt «zehn Prozent», viele Fassungen «zeh Prozent».
- **Begriffe gleich:** Kommen Franchise, Selbstbehalt, Prämie, Grundversicherung und Kundenservice-Center in beiden Texten gleich geschrieben vor? «Franchisä» gilt als Fehler. Andere Wörter prüft sie nicht. Auf PR 55 verwirft `core` fehlende Fachbegriffe selbst, dort ist auch diese Spalte nicht unabhängig.
- **Abstand:** 1 minus Jaccard-Übereinstimmung der Wortmengen. Er misst, wie viele Wörter ersetzt wurden, nicht ob die Wörter zum Dialekt passen, nicht Satzbau und nicht Reihenfolge.
- **Blindprobe:** Apertus beurteilt die Ausgabe von Apertus, siehe oben.
- **Nicht geprüft:** ob der Dialekt stimmt und natürlich klingt, ob der Sinn über Zahlen und Begriffe hinaus erhalten ist, wie die Sprachausgabe die Fassung vorliest.

## Grenzen

- Je Stand ein Lauf. `umschreiben()` arbeitet mit Temperatur 0.2, ein zweiter Lauf ergibt andere Fassungen und andere Abstände. Der Unterschied zwischen 0.29 und 0.21 kann darum teils Zufall sein.
- Acht Testfälle in Teil 1, ein einziger Text in Teil 2. Unterschiede von einem Fall sind Zufall.
- Die Zeiten hängen von der Last auf dem geteilten Gateway ab.
- Die Fassungen stammen aus Antworten auf die öffentlichen Testfragen, deshalb stehen sie unten wörtlich.

<!-- Ab hier erzeugt von src/eval/dialekt_messen.py, nicht von Hand ändern -->

## Messwerte

### Überblick

| Etikett | Commit | Gemessen am | Teil 1: Dialektfassung | Zahlen gleich | Begriffe gleich | Dialektschritt (Median) | Teil 2: Fassungen | Paare mit Abstand 0 | Abstand zwischen Dialekten (Median) | Blindprobe richtig |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| main | `f158e73` | 04.12.2026 21:22 | 7 von 8 | 7 von 7 | 7 von 7 | 4.9 s | 8 von 8 | 0 | 0.29 | 1 von 8 |
| core/dialekt-merkmale | `c0dc29b` | 04.12.2026 21:27 | 7 von 8 | 7 von 7 | 7 von 7 | 3.9 s | 8 von 8 | 0 | 0.21 | 1 von 8 |

### main (`f158e73`)

Gemessen am 04.12.2026 21:22 mit `core` aus Commit `f158e73`, Modell `swiss-ai/Apertus-v1.5-70B`.

#### Teil 1: eigener Dialekt je Testfall

`answer(frage_de, [], sprache="de", dialekt=Code)` für die acht deutschen Testfälle, Code nach dem Dialekt der Aufnahme. Zahlen, Begriffe und Abstand vergleichen `text` und `text_dialekt` derselben Antwort.

- Dialektfassung vorhanden: 7 von 8 (keine Dialektfassung: 1× umschreiben() nicht aufgerufen)
- Zahlen gleich: 7 von 7. Begriffe gleich: 7 von 7.
- Zeit pro Aufruf (Median): mit Dialekt 8.4 s, ohne 3.7 s. Dialektschritt allein: Median 4.9 s, höchstens 7.7 s.

| Fall | Dialekt | Typ | Dialektfassung | Zahlen gleich | Begriffe gleich | Abstand zum Hochdeutschen | Zeit mit Dialekt | Zeit ohne | Dialektschritt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Basel (`bs`) | antwort | ja | ja | ja | 0.66 | 8.9 s | 6.2 s | 4.9 s |
| 2 | Basel (`bs`) | antwort | ja | ja | ja | 0.54 | 8.7 s | 1.0 s | 7.7 s |
| 5 | Bern (`be`) | antwort | ja | ja | ja | 0.59 | 11.5 s | 6.5 s | 3.3 s |
| 6 | Bern (`be`) | antwort | ja | ja | ja | 0.65 | 8.0 s | 4.3 s | 3.8 s |
| 7 | Wallis (`vs`) | keine_empfehlung | ja | ja | ja | 0.53 | 11.3 s | 3.5 s | 5.7 s |
| 8 | Wallis (`vs`) | rueckfrage | ja | ja | ja | 0.75 | 7.4 s | 3.9 s | 3.1 s |
| 9 | Innerschweiz (`lu`) | antwort | ja | ja | ja | 0.52 | 6.7 s | 0.9 s | 5.7 s |
| 10 | Innerschweiz (`lu`) | uebergabe | keine Dialektfassung (umschreiben() nicht aufgerufen) | – | – | – | 0.0 s | 0.0 s | – |

#### Teil 2: ein Text in acht Dialekten

Hochdeutsche Antwort auf Fall 2 (Typ `antwort`), dann `umschreiben(text, code)` für jeden Code. Abstand: 1 minus Jaccard-Übereinstimmung der kleingeschriebenen Wörter, 0 heisst gleicher Wortschatz, 1 heisst kein gemeinsames Wort.

- Fassungen vorhanden: 8 von 8

| Dialekt | Fassung | Zahlen gleich | Begriffe gleich | Abstand zum Hochdeutschen | Zeit |
| --- | --- | --- | --- | --- | --- |
| Baseldeutsch (`bs`) | ja | ja | ja | 0.43 | 5.3 s |
| Zürichdeutsch (`zh`) | ja | ja | ja | 0.39 | 4.7 s |
| Aargauerdeutsch (`ag`) | ja | ja | ja | 0.63 | 17.3 s |
| Berndeutsch (`be`) | ja | ja | ja | 0.54 | 7.3 s |
| Luzernerdeutsch (`lu`) | ja | ja | ja | 0.51 | 6.4 s |
| St. Gallerdeutsch (`sg`) | ja | ja | ja | 0.58 | 5.3 s |
| Bündnerdeutsch (`gr`) | ja | ja | ja | 0.51 | 4.7 s |
| Walliserdeutsch (`vs`) | ja | ja | ja | 0.65 | 6.9 s |

Paarweise Abstände zwischen den Dialekten:

|  | `bs` | `zh` | `ag` | `be` | `lu` | `sg` | `gr` | `vs` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `bs` | · | 0.14 | 0.31 | 0.20 | 0.12 | 0.23 | 0.32 | 0.34 |
| `zh` | 0.14 | · | 0.41 | 0.31 | 0.19 | 0.34 | 0.38 | 0.43 |
| `ag` | 0.31 | 0.41 | · | 0.20 | 0.30 | 0.14 | 0.47 | 0.11 |
| `be` | 0.20 | 0.31 | 0.20 | · | 0.19 | 0.17 | 0.35 | 0.23 |
| `lu` | 0.12 | 0.19 | 0.30 | 0.19 | · | 0.22 | 0.28 | 0.33 |
| `sg` | 0.23 | 0.34 | 0.14 | 0.17 | 0.22 | · | 0.40 | 0.17 |
| `gr` | 0.32 | 0.38 | 0.47 | 0.35 | 0.28 | 0.40 | · | 0.49 |
| `vs` | 0.34 | 0.43 | 0.11 | 0.23 | 0.33 | 0.17 | 0.49 | · |

- Kein Paar mit Abstand 0.
- Abstand zwischen zwei Dialekten: Median 0.29, kleinster 0.11 (ag und vs), grösster 0.49.

#### Teil 3: Blindprobe

Apertus (`swiss-ai/Apertus-v1.5-70B`) bekommt jede Fassung aus Teil 2 ohne Angabe des Dialekts und wählt per `json_schema`-`enum` einen der acht Dialekte oder Hochdeutsch. Kontrolle: der hochdeutsche Ausgangstext.

Ein Modell beurteilt hier die Ausgabe desselben Modells. Das ersetzt kein Urteil von Muttersprachlern.

- Richtig erkannt: 1 von 8
- Kontrolle Hochdeutsch: erkannt als Hochdeutsch

| Fassung | Urteil Apertus | richtig | Zeit |
| --- | --- | --- | --- |
| Baseldeutsch (`bs`) | Zürichdeutsch | nein | 0.6 s |
| Zürichdeutsch (`zh`) | Aargauerdeutsch | nein | 0.4 s |
| Aargauerdeutsch (`ag`) | Aargauerdeutsch | ja | 1.6 s |
| Berndeutsch (`be`) | Aargauerdeutsch | nein | 0.4 s |
| Luzernerdeutsch (`lu`) | Zürichdeutsch | nein | 0.4 s |
| St. Gallerdeutsch (`sg`) | Aargauerdeutsch | nein | 0.5 s |
| Bündnerdeutsch (`gr`) | Zürichdeutsch | nein | 0.8 s |
| Walliserdeutsch (`vs`) | Aargauerdeutsch | nein | 0.4 s |
| Hochdeutsch (`hochdeutsch`) | Hochdeutsch | ja | 2.0 s |

#### Zum Gegenlesen

Alle Fassungen wörtlich. Die letzte Spalte ist für das Urteil von Muttersprachlern frei gelassen.

Teil 1, Antwort und Dialektfassung desselben Aufrufs:

| Fall | Dialekt | Hochdeutsch | Dialektfassung | Urteil Muttersprachler |
| --- | --- | --- | --- | --- |
| 1 | bs | Die Franchise ist ein fester Betrag pro Jahr, den Sie zuerst selbst bezahlen, bevor die Versicherung etwas übernimmt. Sobald die Franchise erreicht ist, bezahlen Sie von den weiteren Kosten 10 Prozent als Selbstbehalt, höchstens 700 Franken pro Jahr für Erwachsene. Kinder bezahlen keine Franchise, ihr Selbstbehalt ist auf 350 Franken begrenzt. | Di Franchise isch e fester Betrag pro Jahr, wo du zerscht sälber übernimmsch, bevor d Versicherung öppis übernimmt. Sobald d Franchise erreicht isch, bzahlsch vo de witeren Koschte 10 Prozänt als Selbstbehalt, höchstens 700 Franke pro Jahr für Erwachsene. Chind bzahlä kei Franchise, ihr Selbstbehalt isch uf 350 Franke begrenzt. |  |
| 2 | bs | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zerscht zahlen Sie 300 Franken sälber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Sie zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilig vo Ihrer Abrechnung. |  |
| 5 | be | Wenn Ihre Franchise für dieses Jahr bereits erreicht ist, übernimmt die Versicherung die Kosten der Behandlung, solange sie die Franchise nicht überschreiten. Für den Teil, der über der Franchise liegt, bezahlen Sie den Selbstbehalt von 10 Prozent, höchstens jedoch 700 Franken pro Jahr für Erwachsene. Kinder zahlen keine Franchise, ihr Selbstbehalt ist auf 350 Franken begrenzt. | Wenn dini Franchise für dieses Jahr scho erreicht isch, übernimmt d Versicherung d Kosten vo dr Behandlung, solange si d Franchise nöd überschreite. Für de Teil, wo über dr Franchise ligt, bezahlsch de Selbstbehalt vo 10 Prozent, höchstens aber 700 Franken pro Jahr für Erwachsene. Chind zahle keni Franchise, ihr Selbstbehalt isch uf 350 Franken begrenzt. |  |
| 6 | be | Massgebend ist das Datum der Behandlung, nicht das Datum der Rechnung. Die Franchise und der Selbstbehalt werden pro Kalenderjahr berechnet. Eine Behandlung im Dezember zählt zum alten Jahr, auch wenn die Rechnung erst im Januar kommt. Der neue Jahresansatz beginnt erst am 1. Januar. | Massgebend isch s'Datum vo dr Behandlung, nit s'Datum vo dr Rechnung. D'Franchise und dr Selbstbehalt wärded pro Kalenderjohr berechnet. E Behandlung im Dezämber zellt zum alte Johr, au wenn d'Rechnung erst im Januar chunnt. Dr neue Jahresansatz fangt erscht am 1. Januar aa. |  |
| 7 | vs | Ich darf keine persönliche Empfehlung geben. Laut Priminfo hängt die Wahl von Gesundheitszustand, Häufigkeit der Behandlungen und finanziellen Reserven ab. Mit einer höheren Franchise sinkt die Prämie, aber das finanzielle Risiko steigt. Nutzen Sie den offiziellen Franchisenrechner des BAG, um Ihre Gesamtkosten pro Jahr zu vergleichen. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. | Ich darf keni persönliche Empfehlung gebä. Laut Praminfo hängt d Wahl vo Gesundheitszustand, Häufigkeit vo de Behandlunge und finanziellen Reserven ab. Mitere höcheri Franchise goht d Prämie runter, aber s finanzielle Risiko steigt. Nutze dr offizielle Franchisenrechner vom BAG, um dini Gesamtkoste pro Jahr z vergleiche. Für Froge zur persönliche Abrechnung, zur eigene Police oder zu Vertragsänderige verweist CSS uf s Kundenservice-Center. Es isch vo Montag bis Freitag vo 8 bis 18 Uhr unter 0844 277 277 erreichbar. |  |
| 8 | vs | Die Kostenbeteiligung besteht aus einer Franchise und einem Selbstbehalt von 10 Prozent auf den Restbetrag. Ohne den Betrag Ihrer Rechnung und Ihre gewählte Franchise kann ich den genauen Betrag nicht berechnen. Können Sie mir bitte den Rechnungsbetrag und Ihre aktuelle Franchise nennen? | Di Kostebeteiligung bestoht usere Franchise undere Selbstbehalt vo 10 % uf de Restbetrag. Ohni de Betrag vo Ihrer Rechnung und Ihre gwählte Franchise cha ich de genaue Betrag nöd berechne. Chönnt Sie mir bitte de Rechnigsbetrag und Ihre aktuelli Franchise nänne? |  |
| 9 | lu | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zerscht zahlen Sie 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Sie zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| 10 | lu | Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren. | keine Dialektfassung |  |

Teil 2, Ausgangstext (Fall 2):

> Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

| Dialekt | Fassung | Urteil Muttersprachler |
| --- | --- | --- |
| Baseldeutsch (`bs`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vom vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Zürichdeutsch (`zh`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das isch dr noch offene Teil vo Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do gehe ich vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Aargauerdeutsch (`ag`) | Beiere Rechnung vo 1'000 Franke ondere Franchise vo 300 Franke: Zerscht zähle Sie 300 Franke sälber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zähle Sie zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zähle Sie 370 Franke, d Versicherung übernimmt 630 Franke. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag ond ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilig vo Ihrer Abrechnung. |  |
| Berndeutsch (`be`) | Bei einer Rechnung vo 1'000 Franke und einer Franchise vo 300 Franke: Zerscht zahlen Sie 300 Franke sälber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zahlen Sie zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zahlen Sie 370 Franke, d Versicherung übernimmt 630 Franke. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, koi verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Luzernerdeutsch (`lu`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Sie 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Sie zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| St. Gallerdeutsch (`sg`) | Beiere Rechnung vo 1'000 Franken undere Franchise vo 300 Franken: Zerscht zähle Sie 300 Franken sälber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zähle Sie zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zähle Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Bündnerdeutsch (`gr`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Sie 300 Franken selber, das isch de no offene Teil vo Ihrer Franchise. Vo de restlichen 700 Franken zahlen Sie zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Sie also 370 Franken, d Versicherung übernimmt 630 Franken. Das isch es vereinfachts Grundmodell: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindlichi Beurteilung vo Ihrer Abrechnung. |  |
| Walliserdeutsch (`vs`) | Beiere Rechnung vo 1'000 Franke ondere Franchise vo 300 Franke: Zerscht zähle Sie 300 Franke sälber, das isch dr no offene Tail vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zähle Sie zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zähle Sie 370 Franke, d Versicherung übernimmt 630 Franke. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohni Spitalbeitrag ond ohni Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |

### core/dialekt-merkmale (`c0dc29b`)

Gemessen am 04.12.2026 21:27 mit `core` aus Commit `c0dc29b`, Modell `swiss-ai/Apertus-v1.5-70B`.

#### Teil 1: eigener Dialekt je Testfall

`answer(frage_de, [], sprache="de", dialekt=Code)` für die acht deutschen Testfälle, Code nach dem Dialekt der Aufnahme. Zahlen, Begriffe und Abstand vergleichen `text` und `text_dialekt` derselben Antwort.

- Dialektfassung vorhanden: 7 von 8 (keine Dialektfassung: 1× von umschreiben() verworfen)
- Zahlen gleich: 7 von 7. Begriffe gleich: 7 von 7.
- Zeit pro Aufruf (Median): mit Dialekt 7.9 s, ohne 3.3 s. Dialektschritt allein: Median 3.9 s, höchstens 7.6 s.

| Fall | Dialekt | Typ | Dialektfassung | Zahlen gleich | Begriffe gleich | Abstand zum Hochdeutschen | Zeit mit Dialekt | Zeit ohne | Dialektschritt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Basel (`bs`) | antwort | ja | ja | ja | 0.67 | 8.1 s | 6.2 s | 3.4 s |
| 2 | Basel (`bs`) | antwort | ja | ja | ja | 0.48 | 8.6 s | 1.0 s | 7.6 s |
| 5 | Bern (`be`) | antwort | ja | ja | ja | 0.59 | 8.3 s | 3.7 s | 2.8 s |
| 6 | Bern (`be`) | antwort | ja | ja | ja | 0.68 | 11.4 s | 3.0 s | 3.0 s |
| 7 | Wallis (`vs`) | keine_empfehlung | ja | ja | ja | 0.45 | 7.6 s | 4.7 s | 4.5 s |
| 8 | Wallis (`vs`) | rueckfrage | keine Dialektfassung (von umschreiben() verworfen) | – | – | – | 5.1 s | 3.9 s | 1.9 s |
| 9 | Innerschweiz (`lu`) | antwort | ja | ja | ja | 0.46 | 5.5 s | 1.1 s | 4.4 s |
| 10 | Innerschweiz (`lu`) | uebergabe | ja | ja | ja | 0.43 | 5.5 s | 0.0 s | 5.5 s |

#### Teil 2: ein Text in acht Dialekten

Hochdeutsche Antwort auf Fall 2 (Typ `antwort`), dann `umschreiben(text, code)` für jeden Code. Abstand: 1 minus Jaccard-Übereinstimmung der kleingeschriebenen Wörter, 0 heisst gleicher Wortschatz, 1 heisst kein gemeinsames Wort.

- Fassungen vorhanden: 8 von 8

| Dialekt | Fassung | Zahlen gleich | Begriffe gleich | Abstand zum Hochdeutschen | Zeit |
| --- | --- | --- | --- | --- | --- |
| Baseldeutsch (`bs`) | ja | ja | ja | 0.49 | 6.3 s |
| Zürichdeutsch (`zh`) | ja | ja | ja | 0.46 | 3.6 s |
| Aargauerdeutsch (`ag`) | ja | ja | ja | 0.53 | 4.7 s |
| Berndeutsch (`be`) | ja | ja | ja | 0.55 | 5.0 s |
| Luzernerdeutsch (`lu`) | ja | ja | ja | 0.52 | 3.4 s |
| St. Gallerdeutsch (`sg`) | ja | ja | ja | 0.52 | 4.0 s |
| Bündnerdeutsch (`gr`) | ja | ja | ja | 0.55 | 11.4 s |
| Walliserdeutsch (`vs`) | ja | ja | ja | 0.65 | 5.1 s |

Paarweise Abstände zwischen den Dialekten:

|  | `bs` | `zh` | `ag` | `be` | `lu` | `sg` | `gr` | `vs` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `bs` | · | 0.17 | 0.20 | 0.25 | 0.12 | 0.12 | 0.14 | 0.43 |
| `zh` | 0.17 | · | 0.26 | 0.35 | 0.15 | 0.15 | 0.20 | 0.46 |
| `ag` | 0.20 | 0.26 | · | 0.19 | 0.22 | 0.19 | 0.17 | 0.38 |
| `be` | 0.25 | 0.35 | 0.19 | · | 0.26 | 0.29 | 0.28 | 0.42 |
| `lu` | 0.12 | 0.15 | 0.22 | 0.26 | · | 0.11 | 0.12 | 0.46 |
| `sg` | 0.12 | 0.15 | 0.19 | 0.29 | 0.11 | · | 0.09 | 0.46 |
| `gr` | 0.14 | 0.20 | 0.17 | 0.28 | 0.12 | 0.09 | · | 0.43 |
| `vs` | 0.43 | 0.46 | 0.38 | 0.42 | 0.46 | 0.46 | 0.43 | · |

- Kein Paar mit Abstand 0.
- Abstand zwischen zwei Dialekten: Median 0.21, kleinster 0.09 (sg und gr), grösster 0.46.

#### Teil 3: Blindprobe

Apertus (`swiss-ai/Apertus-v1.5-70B`) bekommt jede Fassung aus Teil 2 ohne Angabe des Dialekts und wählt per `json_schema`-`enum` einen der acht Dialekte oder Hochdeutsch. Kontrolle: der hochdeutsche Ausgangstext.

Ein Modell beurteilt hier die Ausgabe desselben Modells. Das ersetzt kein Urteil von Muttersprachlern.

- Richtig erkannt: 1 von 8
- Kontrolle Hochdeutsch: erkannt als Hochdeutsch

| Fassung | Urteil Apertus | richtig | Zeit |
| --- | --- | --- | --- |
| Baseldeutsch (`bs`) | Zürichdeutsch | nein | 0.9 s |
| Zürichdeutsch (`zh`) | Zürichdeutsch | ja | 1.7 s |
| Aargauerdeutsch (`ag`) | Zürichdeutsch | nein | 0.5 s |
| Berndeutsch (`be`) | Zürichdeutsch | nein | 0.9 s |
| Luzernerdeutsch (`lu`) | Zürichdeutsch | nein | 0.4 s |
| St. Gallerdeutsch (`sg`) | Hochdeutsch | nein | 0.6 s |
| Bündnerdeutsch (`gr`) | Hochdeutsch | nein | 1.0 s |
| Walliserdeutsch (`vs`) | Aargauerdeutsch | nein | 0.4 s |
| Hochdeutsch (`hochdeutsch`) | Hochdeutsch | ja | 0.4 s |

#### Zum Gegenlesen

Alle Fassungen wörtlich. Die letzte Spalte ist für das Urteil von Muttersprachlern frei gelassen.

Teil 1, Antwort und Dialektfassung desselben Aufrufs:

| Fall | Dialekt | Hochdeutsch | Dialektfassung | Urteil Muttersprachler |
| --- | --- | --- | --- | --- |
| 1 | bs | Die Franchise ist ein fester Betrag, den Sie pro Jahr zuerst selbst bezahlen, bevor die Versicherung Kosten übernimmt. Sobald die Franchise erreicht ist, bezahlen Sie von den weiteren Kosten 10 Prozent als Selbstbehalt, höchstens 700 Franken pro Jahr für Erwachsene. Kinder bezahlen keine Franchise, ihr Selbstbehalt ist auf 350 Franken begrenzt. | Di Franchise isch e feschti Summe, wo Si pro Jahr zerscht sälber übernehmed, bevor d Versicherung Kosten übernimmt. Sobald d Franchise erreicht isch, bezahled Si vo de witeren Koschte 10 Prozänt als Selbstbehalt, höchstens 700 Franke pro Jahr für Erwachsene. Chind bezahled keni Franchise, ihr Selbstbehalt isch uf 350 Franke begrenzt. |  |
| 2 | bs | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vom vereinfachte Grundmodell aus: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| 5 | be | Wenn Ihre Franchise für dieses Jahr bereits erreicht ist, übernimmt die Versicherung die Kosten der Behandlung, solange sie die Franchise nicht überschreiten. Für den Teil, der über der Franchise liegt, bezahlen Sie den Selbstbehalt von 10 Prozent, höchstens jedoch 700 Franken pro Jahr für Erwachsene. Kinder zahlen keine Franchise, ihr Selbstbehalt ist auf 350 Franken begrenzt. | Wenn dini Franchise für dieses Jahr scho erreicht isch, übernimmt d Versicherung d Behandlungskosten, solange si d Franchise nid überschreitet. Für de Teil, wo über dr Franchise ligt, zahlet Dir de Selbstbehalt vo 10 Prozent, höchstens aber 700 Franken pro Jahr für Erwachsene. Kinder zahle kei Franchise, ihr Selbstbehalt isch auf 350 Franken begrenzt. |  |
| 6 | be | Massgebend ist das Datum der Behandlung, nicht das Datum der Rechnung. Die Franchise und der Selbstbehalt werden pro Kalenderjahr berechnet. Eine Behandlung im Dezember zählt zum alten Jahr, auch wenn die Rechnung erst im Januar kommt. Der neue Jahresansatz beginnt erst am 1. Januar. | Es isch massgebend, wann d Behandlung stattgfunde het, nid wann d Rechnung cho isch. D Franchise und dr Selbstbehalt werded pro Kalenderjohr berechnet. Wennsch im Dezämber zur Ärztin gehsch, zellt das zum alte Johr, au wenn d Rechnung erst im Januar chunnt. Dr neue Jahresansatz fangt erst am 1. Januar aa. |  |
| 7 | vs | Ich darf keine persönliche Empfehlung geben. Laut Priminfo hängt die Wahl von Gesundheitszustand, Häufigkeit der Behandlungen und finanziellen Reserven ab. Ein offizieller Prämienvergleich mit Ihrem Wohnort und Versicherungsmodell zeigt die tatsächlichen Einsparungen. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. | I darf keni persönliche Empfehlung gebä. Laut Praminfo hängt d Wahl vo Gesundheitszustand, Häufigkeit vo de Behandlungen und finanziellen Reserven ab. E offizieller Prämienvergleich mit Ihrem Wohnort und Versicherungsmodell zeigt d tatsächliche Einsparige. Für Froge zur persönliche Abrechnung, zur eigene Police oder zu Vertragsänderige verweist CSS uf s Kundenservice-Center. Es isch vo Montag bis Freitag vo 8 bis 18 Uhr unter 0844 277 277 erreichbar. |  |
| 8 | vs | Die Kostenbeteiligung besteht aus einer Franchise und einem Selbstbehalt von 10 Prozent auf den Restbetrag. Ohne den Betrag Ihrer Rechnung und Ihre gewählte Franchise kann ich den genauen Betrag nicht berechnen. Können Sie mir bitte den Rechnungsbetrag und Ihre aktuelle Franchise nennen? | keine Dialektfassung |  |
| 9 | lu | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo em vereinfachte Grundmodell aus: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| 10 | lu | Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren. | Ich bin e KI-Assistent und ha kei Zugriff uf Ihre persönliche Abrechnige. Bitte nenne Si mir kei Versichertennummer und kei Angab vo Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihne das Kundenservice-Center weiter: Für Froge zur persönliche Abrechnung, zur eigene Police oder zu Vertragsänderige verweist CSS uf s Kundenservice-Center. Es isch vo Montag bis Freitag vo 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihne allgemein, wie Franchise, Selbstbehalt und Jahresobergrenz funktionieren. |  |

Teil 2, Ausgangstext (Fall 2):

> Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

| Dialekt | Fassung | Urteil Muttersprachler |
| --- | --- | --- |
| Baseldeutsch (`bs`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh ich vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, koi verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Zürichdeutsch (`zh`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo em vereinfachte Grundmodell aus: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, nöd e verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Aargauerdeutsch (`ag`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zähle Sie 300 Franken sälber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zähle Sie zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zähle Sie 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Berndeutsch (`be`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zerscht zahlet Dir 300 Franken sälber, das isch dr no offene Teil vo dr Franchise. Vo dr Rest, also 700 Franken, zahlet Dir zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlet Dir 370 Franken, d Versicherung übernimmt 630 Franken. Do gehe ich vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo dr Abrechnung vo Dir. |  |
| Luzernerdeutsch (`lu`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zerscht zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| St. Gallerdeutsch (`sg`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohni Spitalbeitrag und ohni Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Bündnerdeutsch (`gr`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohni Spitalbeitrag und ohni Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Walliserdeutsch (`vs`) | Wier hei e Rechnung vo 1'000 Franke ond e Franchise vo 300 Franke. Zerscht zahle Sie 300 Franke sälber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zahle Sie zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zähle Sie 370 Franke, d Versicherung übernimmt 630 Franke. Ich goh vo em vereinfachte Grundmodell us: D Rechnung isch anerchännt, ohni Spitalbeitrag ond ohni Sonderfälle. Des isch e generelli Information, koi verbindliche Beurteilig vo Ihrer Abrechnung. |  |

