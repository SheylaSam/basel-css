# Dialektfassung: Messung

Gemessen am 4.12.2026 gegen den echten Endpunkt (`swiss-ai/Apertus-v1.5-70B`). Skript: [`src/eval/dialekt_messen.py`](../src/eval/dialekt_messen.py), Anleitung: [`src/eval/README.md`](../src/eval/README.md).

Drei Stände von `core`, unten nebeneinander mit Commit. Die Namen hängen am Commit, nicht an `main`:

- **«vor PR 55»**, Commit `f158e73`: `main`, wie es vor dem Merge von Pull Request 55 war.
- **«PR 55»**, Commit `c0dc29b`: Formen je Dialekt im Prompt, zusätzliche Prüfungen in `umschreiben()`, ein Versuch statt drei, auch die feste Übergabe nach einer harten Regel wird umgeschrieben. Am 4.12.2026 zusammen mit `7d15553` als `1ab8762` in `main` gemergt. `7d15553` ändert nur das Basler Beispiel in `DIALEKTE["bs"]` («mir hän» statt «mir händ»); dieser Unterschied ist nicht gemessen.
- **«Prompt-Korrektur»**, Commit `e3297a1`, Branch `core/dialekt-prompt`: drei Commits auf `main` `1ab8762`. Bei der Messung noch offen, am 4.12.2026 spät als Pull Request 59 in `main` gemergt (`e24014e`), zusammen mit zwei weiteren Commits: `1480f13` ändert nur einen Test, `e6bae93` nimmt «mir hän» auch aus dem Basler Namen in `DIALEKTE["bs"]`. Dieser letzte Unterschied ist nicht gemessen. Die Formen im Prompt gelten nur als Schreibhilfe («So klingen häufige Wörter in diesem Dialekt», dazu «Keine davon neu einfügen …»), die Form für «wir haben» ist aus allen acht Listen entfernt, und in der Berner Liste fehlt «es git».

## Ergebnis

**In diesem je einen Lauf liegen die acht Fassungen paarweise im Median 0.29 (vor PR 55), 0.21 (PR 55) und 0.26 (Prompt-Korrektur) auseinander, und die Blindprobe erkennt 1, 1 und 2 von 8. Die Daten zeigen nicht, dass die Formen je Dialekt die Fassungen leichter unterscheidbar machen; ob die Unterschiede mehr als Zufall sind, kann ein einzelner Lauf nicht zeigen, und bei 1 von 8 vor PR 55 liegt die Blindprobe so weit unten, dass sie eine Änderung in keine Richtung belegen kann.**

Weitere Befunde:

- **Abstand je Dialekt** (Tabelle unter «Überblick», Median über die Zeile der Matrix): Auf PR 55 liegt der Wert für sechs Dialekte tiefer als vor PR 55, für Bern (0.20 → 0.28) und Wallis (0.33 → 0.43) höher. Auf Prompt-Korrektur liegt er gegenüber PR 55 für sechs Dialekte höher, für Bern (0.28 → 0.26) und Wallis (0.43 → 0.31) tiefer. Ein einheitliches Bild ergibt sich nicht. Das nächste Paar ist je Stand ein anderes: Aargau und Wallis 0.11, St. Gallen und Graubünden 0.09, Aargau und Luzern 0.09. Auf Prompt-Korrektur bekommen Aargau und Luzern im Prompt dieselbe Formenliste.
- **Blindprobe:** Vor PR 55 landen alle acht Fassungen bei Aargauer- oder Zürichdeutsch, auf PR 55 fünf bei Zürichdeutsch, zwei bei Hochdeutsch und eine bei Aargauerdeutsch, auf Prompt-Korrektur fünf bei Aargauer- und drei bei Zürichdeutsch. Richtig sind auf Prompt-Korrektur Zürich und Aargau. Die hochdeutsche Kontrolle erkennt sie auf allen drei Ständen richtig. Ein Modell beurteilt hier die Ausgabe desselben Modells. Das ersetzt kein Urteil von Muttersprachlern.
- **Verworfene Fassungen:** `umschreiben()` verwarf auf PR 55 in Teil 1 eine Fassung (Fall 8); welche Prüfung, zeigt die Messung nicht. Auf Prompt-Korrektur gibt es in Teil 1 alle 8 Fassungen. In Teil 2 fehlt auf keinem Stand eine Fassung.
- **Fall 10** (feste Übergabe nach der harten Regel zur Versichertennummer): vor PR 55 ruft `answer()` `umschreiben()` dort nicht auf, auf PR 55 und Prompt-Korrektur gibt es eine Dialektfassung.
- **Zeit des Dialektschritts**, eine Beobachtung aus je einem Lauf: Median 4.9 s vor PR 55, 3.9 s auf PR 55, 4.0 s auf Prompt-Korrektur. Die Mengen sind nicht gleich: vor PR 55 sind es 7 Aufrufe (Fall 10 ohne Dialektschritt) mit bis zu drei Versuchen je Aufruf, auf den beiden anderen Ständen 8 Aufrufe mit einem Versuch. Auf keinem Stand fiel eine Fassung wegen des Zeitbudgets von 20 s in `answer()` weg.

## «Wier hei»: vom ersten Lauf bis zur Prompt-Korrektur

Diese Zwischenläufe stehen nur in diesem Abschnitt. Ihre Rohdaten liegen nicht in den Tabellen unten.

1. **PR 55 (`c0dc29b`, am 4.12.2026 gemergt, die Formenlisten auf `main` inzwischen durch PR 59 geändert):** Die Walliser Fassung in Teil 2 beginnt mit «Wier hei e Rechnung vo 1'000 Franke» statt «Bei einer Rechnung». Die Form «wier hei» (wir haben) steht wörtlich in `MERKMALE["vs"]`. Das Modell hat sie eingefügt, und der Sinn ändert sich.
2. **Erste Korrektur (`542550a`, die Anweisung «Keine davon neu einfügen …», die Formen selbst unverändert):** Die Form steht wieder drin, diesmal mitten im Satz, wo der Ausgangstext «Zuerst zahlen Sie» sagt: «Wier hei, dass Ihr zerscht 300 Franke selbst zahlt».
3. **Form entfernt (`fa72601`):** An derselben Stelle steht «Zuerst zahlsch Sie 300 Franke selwer».
4. **Formenzeile ohne Dialektnamen (`e3297a1`, Stand «Prompt-Korrektur» in den Tabellen; der Zwischenstand hatte den Namen in die Zeile gesetzt, beim Basler Namen samt dessen Beispielen):** An derselben Stelle steht «Zuerst machu ds Ier 300 Franke sälber». «wier hei» kommt nicht vor. Dafür steht «machu» (machen) aus der Walliser Formenliste da, wo der Ausgangstext «zahlen» sagt; erst die folgenden Sätze haben «zalu».

In allen 16 Fassungen des Laufs auf `e3297a1` (Teil 1 und Teil 2, jeder Dialekt) wurde nach eingefügten «wir haben»-Formen gesucht (wier, mir, mer oder wir mit hei, hän, händ, hend, han) und nach «es git» / «es gibt». **In diesem Lauf keine gefunden.** «händ» kommt einmal vor («welche Franchise händ Eier», Fall 8); dort steht im Ausgangstext «haben Sie». Auch im Lauf auf `fa72601` gab es keinen Treffer. Ein einzelner Lauf zeigt nicht, dass solche Einfügungen dauerhaft weg sind.

Beim einmaligen Durchlesen der 16 Fassungen auf `e3297a1` fallen diese Stellen auf. Die ersten beiden lassen sich am Text ablesen, die letzten beiden sind eine Lesart, die ein Muttersprachler bestätigen müsste. Keine davon bemerkt eine Prüfung, und sie sind nicht alle neu: «Praminfo» (Fall 7, Wallis) und «dini» (Fall 5, Bern) stehen auch in den Fassungen vor PR 55 und auf PR 55.

- **Fall 8, Wallis:** Der erste Satz («Die Kostenbeteiligung besteht aus einer Franchise und einem Selbstbehalt von 10 Prozent auf den Restbetrag.») fehlt, die Reihenfolge ist umgestellt, und ein Versprechen kommt dazu: «ich zeige Eier, wie viel vo 10 % Selbstbehalt scho angerechnet isch».
- **Fall 7, Wallis:** «Laut Praminfo» statt «Laut Priminfo», der Name der Quelle ist verändert.
- **Teil 2, Wallis:** «machu» statt «zahlen», siehe oben.
- **Fall 5, Bern:** «Wenn dini Franchise» spricht mit «du» an, der Ausgangstext siezt, die Berner Fassung in Teil 2 sagt «Dir».

## Zum Gegenlesen: Punkte für Muttersprachler

Die Tabellen «Zum Gegenlesen» unten enthalten alle Fassungen. Diese Stellen sollte ein Muttersprachler beurteilen, als Fehler sind sie hier nicht festgestellt:

- «zähle Sie … Franke», wo der Ausgangstext «zahlen» sagt: vor PR 55 in den Fassungen für Aargau, St. Gallen und Wallis, auf PR 55 für Aargau und Wallis (Teil 2). «zähle» kann im Dialekt «zählen» heissen. Auf Prompt-Korrektur kommt «zähle» nicht vor.
- Die Abweichungen aus dem Abschnitt «Wier hei» oben.
- Die Anrede: Die Fassungen schwanken zwischen «Sie», «Si», «Dir», «Ier» und «Eier», vereinzelt steht «du» oder «dini».

## Was die Automatik prüft und was nicht

- **Zahlen gleich:** dieselben Ziffernfolgen in beiden Texten, Tausendertrenner angeglichen (1'000 = 1’000). Das ist keine unabhängige Prüfung: `core` verwirft auf allen drei Ständen selbst jede Fassung mit anderen Zahlen. Ausgeschriebene Zahlen prüft sie nicht: Der Ausgangstext in Teil 2 sagt «zehn Prozent», viele Fassungen «zeh Prozent».
- **Begriffe gleich:** Kommen Franchise, Selbstbehalt, Prämie, Grundversicherung und Kundenservice-Center in beiden Texten gleich geschrieben vor? «Franchisä» gilt als Fehler. Andere Wörter prüft sie nicht, auch keine Namen wie «Priminfo». Ab PR 55 verwirft `core` fehlende Fachbegriffe selbst, dort ist auch diese Spalte nicht unabhängig.
- **Abstand:** 1 minus Jaccard-Übereinstimmung der Wortmengen. Er misst, wie viele Wörter ersetzt wurden, nicht ob die Wörter zum Dialekt passen, nicht Satzbau und nicht Reihenfolge.
- **Blindprobe:** Apertus beurteilt die Ausgabe von Apertus, siehe oben. Eine fehlende Fassung zählt als nicht erkannt.
- **Grund einer fehlenden Fassung:** Zeitbudget, Gateway-Fehler, Ausnahme oder «verworfen». Bei «verworfen» sieht die Messung nicht, welche Prüfung in `umschreiben()` verwarf.
- **Nicht geprüft:** ob der Dialekt stimmt und natürlich klingt, ob der Sinn über Zahlen und Begriffe hinaus erhalten ist (siehe «Wier hei» und Fall 8), wie die Sprachausgabe die Fassung vorliest.

## Grenzen

- Je Stand ein Lauf, ein einziger Ausgangstext in Teil 2, `umschreiben()` mit Temperatur 0.2. Eine Streuung ist nicht gemessen. Die Unterschiede zwischen den Ständen lassen sich darum nicht vom Zufall unterscheiden.
- Auf Prompt-Korrektur (`e3297a1`) haben Aargau und Luzern dieselbe Formenliste. Ihr Abstand sagt dort wenig über die Dialekte selbst.
- Acht Testfälle in Teil 1. Unterschiede von einem Fall sind Zufall.
- Die Zeiten hängen von der Last auf dem geteilten Gateway ab.
- Die Fassungen stammen aus Antworten auf die öffentlichen Testfragen, deshalb stehen sie unten wörtlich.

<!-- Ab hier erzeugt von src/eval/dialekt_messen.py, nicht von Hand ändern -->

## Messwerte

### Überblick

| Etikett | Commit | Gemessen am | Teil 1: Dialektfassung | Zahlen gleich | Begriffe gleich | Dialektschritt (Median) | Teil 2: Fassungen | Paare mit Abstand 0 | Abstand zwischen Dialekten (Median) | Blindprobe richtig |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vor PR 55 | `f158e73` | 04.12.2026 21:22 | 7 von 8 | 7 von 7 | 7 von 7 | 4.9 s | 8 von 8 | 0 | 0.29 | 1 von 8 |
| PR 55 | `c0dc29b` | 04.12.2026 21:27 | 7 von 8 | 7 von 7 | 7 von 7 | 3.9 s | 8 von 8 | 0 | 0.21 | 1 von 8 |
| Prompt-Korrektur | `e3297a1` | 04.12.2026 21:48 | 8 von 8 | 8 von 8 | 8 von 8 | 4.0 s | 8 von 8 | 0 | 0.26 | 2 von 8 |

Abstand je Dialekt zu den übrigen Fassungen aus Teil 2 (Median über die Zeile der Matrix):

| Dialekt | vor PR 55 | PR 55 | Prompt-Korrektur |
| --- | --- | --- | --- |
| Baseldeutsch (`bs`) | 0.23 | 0.17 | 0.19 |
| Zürichdeutsch (`zh`) | 0.34 | 0.20 | 0.26 |
| Aargauerdeutsch (`ag`) | 0.30 | 0.20 | 0.23 |
| Berndeutsch (`be`) | 0.20 | 0.28 | 0.26 |
| Luzernerdeutsch (`lu`) | 0.22 | 0.15 | 0.20 |
| St. Gallerdeutsch (`sg`) | 0.22 | 0.15 | 0.31 |
| Bündnerdeutsch (`gr`) | 0.38 | 0.17 | 0.25 |
| Walliserdeutsch (`vs`) | 0.33 | 0.43 | 0.31 |

### vor PR 55 (`f158e73`)

Gemessen am 04.12.2026 21:22 mit `core` aus Commit `f158e73`, Modell `swiss-ai/Apertus-v1.5-70B`.

#### Teil 1: eigener Dialekt je Testfall

`answer(frage_de, [], sprache="de", dialekt=Code)` für die acht deutschen Testfälle, Code nach dem Dialekt der Aufnahme. Zahlen, Begriffe und Abstand vergleichen `text` und `text_dialekt` derselben Antwort.

- Dialektfassung vorhanden: 7 von 8 (keine Dialektfassung: 1× umschreiben() nicht aufgerufen)
- Zahlen gleich: 7 von 7. Begriffe gleich: 7 von 7.
- Zeit pro Aufruf (Median): mit Dialekt 8.4 s, ohne 3.7 s. Dialektschritt allein (nur Aufrufe, in denen answer() umschreiben() aufrief, 7 von 8): Median 4.9 s, höchstens 7.7 s.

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

### PR 55 (`c0dc29b`)

Gemessen am 04.12.2026 21:27 mit `core` aus Commit `c0dc29b`, Modell `swiss-ai/Apertus-v1.5-70B`.

#### Teil 1: eigener Dialekt je Testfall

`answer(frage_de, [], sprache="de", dialekt=Code)` für die acht deutschen Testfälle, Code nach dem Dialekt der Aufnahme. Zahlen, Begriffe und Abstand vergleichen `text` und `text_dialekt` derselben Antwort.

- Dialektfassung vorhanden: 7 von 8 (keine Dialektfassung: 1× von umschreiben() verworfen)
- Zahlen gleich: 7 von 7. Begriffe gleich: 7 von 7.
- Zeit pro Aufruf (Median): mit Dialekt 7.9 s, ohne 3.3 s. Dialektschritt allein (nur Aufrufe, in denen answer() umschreiben() aufrief, 8 von 8): Median 3.9 s, höchstens 7.6 s.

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

### Prompt-Korrektur (`e3297a1`)

Gemessen am 04.12.2026 21:48 mit `core` aus Commit `e3297a1`, Modell `swiss-ai/Apertus-v1.5-70B`.

#### Teil 1: eigener Dialekt je Testfall

`answer(frage_de, [], sprache="de", dialekt=Code)` für die acht deutschen Testfälle, Code nach dem Dialekt der Aufnahme. Zahlen, Begriffe und Abstand vergleichen `text` und `text_dialekt` derselben Antwort.

- Dialektfassung vorhanden: 8 von 8
- Zahlen gleich: 8 von 8. Begriffe gleich: 8 von 8.
- Zeit pro Aufruf (Median): mit Dialekt 6.5 s, ohne 3.0 s. Dialektschritt allein (nur Aufrufe, in denen answer() umschreiben() aufrief, 8 von 8): Median 4.0 s, höchstens 5.9 s.

| Fall | Dialekt | Typ | Dialektfassung | Zahlen gleich | Begriffe gleich | Abstand zum Hochdeutschen | Zeit mit Dialekt | Zeit ohne | Dialektschritt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Basel (`bs`) | antwort | ja | ja | ja | 0.62 | 5.9 s | 3.6 s | 2.3 s |
| 2 | Basel (`bs`) | antwort | ja | ja | ja | 0.52 | 6.0 s | 1.0 s | 4.9 s |
| 5 | Bern (`be`) | antwort | ja | ja | ja | 0.68 | 7.7 s | 4.3 s | 3.4 s |
| 6 | Bern (`be`) | antwort | ja | ja | ja | 0.67 | 5.7 s | 3.3 s | 2.9 s |
| 7 | Wallis (`vs`) | keine_empfehlung | ja | ja | ja | 0.48 | 7.1 s | 2.8 s | 4.2 s |
| 8 | Wallis (`vs`) | rueckfrage | ja | ja | ja | 0.76 | 10.2 s | 3.9 s | 5.7 s |
| 9 | Innerschweiz (`lu`) | antwort | ja | ja | ja | 0.53 | 6.9 s | 0.9 s | 5.9 s |
| 10 | Innerschweiz (`lu`) | uebergabe | ja | ja | ja | 0.44 | 3.9 s | 0.0 s | 3.9 s |

#### Teil 2: ein Text in acht Dialekten

Hochdeutsche Antwort auf Fall 2 (Typ `antwort`), dann `umschreiben(text, code)` für jeden Code. Abstand: 1 minus Jaccard-Übereinstimmung der kleingeschriebenen Wörter, 0 heisst gleicher Wortschatz, 1 heisst kein gemeinsames Wort.

- Fassungen vorhanden: 8 von 8

| Dialekt | Fassung | Zahlen gleich | Begriffe gleich | Abstand zum Hochdeutschen | Zeit |
| --- | --- | --- | --- | --- | --- |
| Baseldeutsch (`bs`) | ja | ja | ja | 0.48 | 3.6 s |
| Zürichdeutsch (`zh`) | ja | ja | ja | 0.41 | 3.7 s |
| Aargauerdeutsch (`ag`) | ja | ja | ja | 0.54 | 3.4 s |
| Berndeutsch (`be`) | ja | ja | ja | 0.54 | 3.9 s |
| Luzernerdeutsch (`lu`) | ja | ja | ja | 0.53 | 3.2 s |
| St. Gallerdeutsch (`sg`) | ja | ja | ja | 0.63 | 3.7 s |
| Bündnerdeutsch (`gr`) | ja | ja | ja | 0.53 | 3.2 s |
| Walliserdeutsch (`vs`) | ja | ja | ja | 0.62 | 2.9 s |

Paarweise Abstände zwischen den Dialekten:

|  | `bs` | `zh` | `ag` | `be` | `lu` | `sg` | `gr` | `vs` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `bs` | · | 0.17 | 0.11 | 0.20 | 0.19 | 0.35 | 0.12 | 0.35 |
| `zh` | 0.17 | · | 0.26 | 0.26 | 0.25 | 0.38 | 0.25 | 0.40 |
| `ag` | 0.11 | 0.26 | · | 0.23 | 0.09 | 0.27 | 0.16 | 0.27 |
| `be` | 0.20 | 0.26 | 0.23 | · | 0.30 | 0.40 | 0.25 | 0.27 |
| `lu` | 0.19 | 0.25 | 0.09 | 0.30 | · | 0.20 | 0.14 | 0.26 |
| `sg` | 0.35 | 0.38 | 0.27 | 0.40 | 0.20 | · | 0.26 | 0.31 |
| `gr` | 0.12 | 0.25 | 0.16 | 0.25 | 0.14 | 0.26 | · | 0.31 |
| `vs` | 0.35 | 0.40 | 0.27 | 0.27 | 0.26 | 0.31 | 0.31 | · |

- Kein Paar mit Abstand 0.
- Abstand zwischen zwei Dialekten: Median 0.26, kleinster 0.09 (ag und lu), grösster 0.40.

#### Teil 3: Blindprobe

Apertus (`swiss-ai/Apertus-v1.5-70B`) bekommt jede Fassung aus Teil 2 ohne Angabe des Dialekts und wählt per `json_schema`-`enum` einen der acht Dialekte oder Hochdeutsch. Kontrolle: der hochdeutsche Ausgangstext.

Ein Modell beurteilt hier die Ausgabe desselben Modells. Das ersetzt kein Urteil von Muttersprachlern.

- Richtig erkannt: 2 von 8
- Kontrolle Hochdeutsch: erkannt als Hochdeutsch

| Fassung | Urteil Apertus | richtig | Zeit |
| --- | --- | --- | --- |
| Baseldeutsch (`bs`) | Aargauerdeutsch | nein | 0.3 s |
| Zürichdeutsch (`zh`) | Zürichdeutsch | ja | 0.3 s |
| Aargauerdeutsch (`ag`) | Aargauerdeutsch | ja | 0.4 s |
| Berndeutsch (`be`) | Aargauerdeutsch | nein | 0.3 s |
| Luzernerdeutsch (`lu`) | Zürichdeutsch | nein | 0.3 s |
| St. Gallerdeutsch (`sg`) | Zürichdeutsch | nein | 0.3 s |
| Bündnerdeutsch (`gr`) | Aargauerdeutsch | nein | 0.5 s |
| Walliserdeutsch (`vs`) | Aargauerdeutsch | nein | 0.3 s |
| Hochdeutsch (`hochdeutsch`) | Hochdeutsch | ja | 0.4 s |

#### Zum Gegenlesen

Alle Fassungen wörtlich. Die letzte Spalte ist für das Urteil von Muttersprachlern frei gelassen.

Teil 1, Antwort und Dialektfassung desselben Aufrufs:

| Fall | Dialekt | Hochdeutsch | Dialektfassung | Urteil Muttersprachler |
| --- | --- | --- | --- | --- |
| 1 | bs | Die Franchise ist ein fester Betrag pro Jahr, den Sie zuerst selbst bezahlen, bevor die Versicherung etwas übernimmt. Sobald die Franchise erreicht ist, bezahlen Sie von den weiteren Kosten 10 Prozent als Selbstbehalt, höchstens 700 Franken pro Jahr für Erwachsene. Kinder bezahlen keine Franchise, ihr Selbstbehalt ist auf 350 Franken begrenzt. | Di Franchise isch e fester Betrag pro Jahr, wo Si zerscht sälber übernehme, bevor d Versicherung öbbis übernimmt. Sobald d Franchise erreicht isch, bezahle Si vo de witeren Koschte 10 Prozent als Selbstbehalt, höchstens 700 Franke pro Jahr für Erwachsene. Chind bezahle keni Franchise, ihr Selbstbehalt isch uf 350 Franke begrenzt. |  |
| 2 | bs | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, koi verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| 5 | be | Wenn Ihre Franchise für dieses Jahr bereits erreicht ist, übernimmt die Versicherung die Kosten der Behandlung, solange sie über der Franchise liegen. Es kommt jedoch noch der Selbstbehalt von 10 Prozent der darüberliegenden Kosten dazu, maximal jedoch 700 Franken pro Jahr für Erwachsene. Kinder zahlen keine Franchise, ihr Selbstbehalt ist auf 350 Franken begrenzt. | Wenn dini Franchise fürs Jahr scho erreicht isch, übernimmt d Versicherung d Behandlungskosten, so lang si über d Franchise usgäh. Es chunnt aber no dr Selbstbehalt vo 10 % vo de drüberligende Kosten dazu, maximal aber 700 Franke pro Jahr für Erwachsene. Chind zahle kei Franchise, ihr Selbstbehalt isch uf 350 Franke begrenzt. |  |
| 6 | be | Massgebend ist das Datum der Behandlung, nicht das Datum der Rechnung. Die Franchise und der Selbstbehalt werden pro Kalenderjahr berechnet. Eine Behandlung im Dezember zählt zum alten Jahr, auch wenn die Rechnung erst im Januar kommt. Der neue Jahresansatz beginnt erst am 1. Januar. | Massgebend isch s Datum vo dr Behandlung, nid s Datum vo dr Rechnung. D Franchise und dr Selbstbehalt wärded pro Kalenderjohr berechnet. E Behandlung im Dezämber zellt zum alte Johr, au wenn d Rechnung erscht im Januar chunnt. Dr neue Jahresansatz fangt erscht am 1. Januar aa. |  |
| 7 | vs | Ich darf keine persönliche Empfehlung geben. Laut Priminfo hängt die Wahl von Gesundheitszustand, Häufigkeit der Behandlungen und finanziellen Reserven ab. Ein offizieller Prämienvergleich zeigt, welche Franchise für Sie im Jahr am günstigsten ist. Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. | I darf keni persönliche Empfehlung gebä. Laut Praminfo hängt d Wahl vo Gesundheitszustand, Häufigkeit vo de Behandlungen und finanzielle Reserven ab. E offizieller Prämienvergleich zeigt, wo d Franchise für Ier im Jahr am günstigscht isch. Für Froge zur persönliche Abrechnung, zur eigene Police oder zu Vertragsänderige verweist CSS uf s Kundenservice-Center. Es isch vo Montag bis Freitag vo 8 bis 18 Uhr unter 0844 277 277 erreichbar. |  |
| 8 | vs | Die Kostenbeteiligung besteht aus einer Franchise und einem Selbstbehalt von 10 Prozent auf den Restbetrag. Ohne den Betrag Ihrer Rechnung und Ihre gewählte Franchise kann ich den genauen Anteil nicht berechnen. Bitte nennen Sie den Rechnungsbetrag und Ihre Franchise, dann rechne ich es für Sie durch. Wie hoch ist die Rechnung, welche Franchise haben Sie, und wie viel davon ist dieses Jahr schon angerechnet? | Ier zäge dr Rechnigsbetrag und d Franchise, denn rechne ichs für Eier durch. Nit ohni d Summe vo dr Rechnung und Eier Franchise cha ich dr genaue Anteil berechne. Bitte nänne dr Betrag vo dr Rechnung und Eier Franchise, und ich zeige Eier, wie viel vo 10 % Selbstbehalt scho angerechnet isch. Wie hoch isch d Rechnung, welche Franchise händ Eier, und wie viel isch vo dem scho berücksichtigt worde? |  |
| 9 | lu | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| 10 | lu | Ich bin ein KI-Assistent und habe keinen Zugriff auf Ihre persönlichen Abrechnungen. Bitte nennen Sie mir keine Versichertennummer und keine Angaben von Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihnen das Kundenservice-Center weiter: Für Fragen zur persönlichen Abrechnung, zur eigenen Police oder zu Vertragsänderungen verweist CSS auf das Kundenservice-Center. Es ist von Montag bis Freitag von 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihnen allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktionieren. | Ich bin e KI-Assistent und ha kei Zugriff uf Ihre persönliche Abrechnige. Bitte nenne Si mir ned e Versichertennummer und au kei Angabe vo Ihrer Rechnung. Für Ihre persönliche Abrechnung hilft Ihne das Kundenservice-Center weiter: Für Froge zur persönliche Abrechnung, zur eigene Police oder zu Vertragsänderige verweist CSS uf s Kundenservice-Center. Es isch vo Montag bis Freitag vo 8 bis 18 Uhr unter 0844 277 277 erreichbar. Gerne erkläre ich Ihne allgemein, wie Franchise, Selbstbehalt und Jahresobergrenze funktioniere. |  |

Teil 2, Ausgangstext (Fall 2):

> Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung.

| Dialekt | Fassung | Urteil Muttersprachler |
| --- | --- | --- |
| Baseldeutsch (`bs`) | Bei einer Rechnung vo 1'000 Franke und einer Franchise vo 300 Franke: Zuerst zahlen Si 300 Franke selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franke. Zäme zahlen Si 370 Franke, d Versicherung übernimmt 630 Franke. Do gehe ich vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Zürichdeutsch (`zh`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selbst, das isch de no offene Teil vo Ihrer Franchise. Vom Rest, also 700 Franken, zahlen Si zehn Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do gehe ich vom vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, nöd e verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Aargauerdeutsch (`ag`) | Bei einer Rechnung vo 1'000 Franke und einer Franchise vo 300 Franke: Zuerst zahlen Si 300 Franke selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zahlen Si 370 Franke, d Versicherung übernimmt 630 Franke. Do goh i vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Berndeutsch (`be`) | Bei einer Rechnung vo 1'000 Franke und einer Franchise vo 300 Franke: Zuerst zahlet Dir 300 Franke sälber, das isch de no offene Teil vo dr Franchise. Vo dr Rest, also 700 Franke, zahlet Dir zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zahlet Dir 370 Franke, d Versicherung übernimmt 630 Franke. Do gehe ich vo em vereinfachte Grundmodell us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo dr Abrechnung vo Dir. |  |
| Luzernerdeutsch (`lu`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zuerst zahlen Si 300 Franken selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franken, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| St. Gallerdeutsch (`sg`) | Bei einer Rechnung vo 1'000 Franken und einer Franchise vo 300 Franken: Zerscht zahlen Si 300 Franken sälber, das isch dr no offni Teil vo Ihrer Franchise. Vo dr Restsumme, also 700 Franken, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franken. Zäme zahlen Si 370 Franken, d Versicherung übernimmt 630 Franken. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohni Spitalbeitrag und ohni Sonderfälle. Des isch e generelli Information, kei verbindlichi Beurteilung vo Ihrer Abrechnung. |  |
| Bündnerdeutsch (`gr`) | Bei einer Rechnung vo 1'000 Franke und einer Franchise vo 300 Franke: Zerscht zahlen Si 300 Franke selber, das isch dr no offene Teil vo Ihrer Franchise. Vo dr Rest, also 700 Franke, zahlen Si zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zahlen Si 370 Franke, d Versicherung übernimmt 630 Franke. Do gehe ich vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, kei verbindliche Beurteilung vo Ihrer Abrechnung. |  |
| Walliserdeutsch (`vs`) | Bei einer Rechnung vo 1'000 Franke und einer Franchise vo 300 Franke: Zuerst machu ds Ier 300 Franke sälber, das isch dr no offni Teil vo dr Franchise vo Ine. Vo dr Rest, also 700 Franke, zalu Ier zeh Prozent Selbstbehalt, das sind 70 Franke. Zäme zalu Ier 370 Franke, d Versicherung übernimmt 630 Franke. Do goh i vo dr vereinfachte Grundvariante us: D Rechnung isch anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. Des isch e generelli Information, keni verbindliche Beurteilung vo dr Abrechnung vo Ine. |  |

