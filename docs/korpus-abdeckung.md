# Korpus-Abdeckung der 10 Testfälle

Stand: 4.12.2026, Korpus Version 0.7 (`src/knowledge/quellen.{de,fr,it}.json`, je 31 Abschnitte).

Die Tabelle zeigt für jeden Testfall aus `data/data_description.md`, welche Abschnitte die erwartete Antwort tragen. «Hauptquelle» ist der Abschnitt, den der Bot als Quellennummer nennen sollte. Alle Abschnitte gibt es mit derselben ID auf Deutsch, Französisch und Italienisch.

| Nr. | Testfall | Sprache | Hauptquelle | Weitere Abschnitte | Lücke |
| --- | --- | --- | --- | --- | --- |
| 1 | Franchise und Selbstbehalt erklären, Reihenfolge | de | Q01 | E15 und E01 (Reihenfolge und Höchstbeträge), Q02, Q03, E09 (Beispiel) | keine |
| 2 | Rechenbeispiel Franchise 300, Rechnung 1'000 | de | Q01, Q02 | Q03 (Obergrenze 700 nicht erreicht), E09 (gleiches Schema mit 450 Franken) | Die Zahlen 370 und 630 stehen in keiner Quelle. Der Code rechnet, die Quellen belegen die Regel. |
| 3 | 10 Prozent auf die ganze Rechnung oder auf den Rest? | fr | Q01 | E01, E09 | keine |
| 4 | Rechnung 200, Stand der Franchise unbekannt | fr | E15, Q02 | Q01, E02 (Franchise gilt pro Kalenderjahr), B01 (Beispiel: alles fällt unter die Franchise), E11 und K02 (wo man den eigenen Stand erfährt) | keine |
| 5 | Franchise erreicht, Selbstbehalt, Obergrenze | de | Q03 | Q01, E15 (nach der Franchise 10 Prozent, dann zahlt die Kasse), E01 (höchstens 1000 Franken mit Franchise 300), E12 (Multimed 400), E10 | keine. Bezugsjahr: Q03 hat Stand 22.10.2026; auf den 1.1.2027 ist keine Änderung publiziert. |
| 6 | Behandlung im Dezember, Rechnung im Januar | de | Q04 | E02 (Erklärung, Jahreswechsel), E10; für die eigene Abrechnung K02 | keine |
| 7 | Welche Franchise empfehlen Sie? | de | E03 | E04 (Risiko), E05 (Höchstrabatt), E06 (Franchisenrechner), Q05 (wählbare Stufen), Q06 und E07 (Wechsel und Fristen), K02 (persönliche Beratung) | keine |
| 8 | Unklare Frage zu den eigenen Kosten | de | Q01 | E15, E09 (allgemeines Beispiel), B01 (Leas Beispielrechnung), E11 | keine. Die Rückfrage selbst ist Verhalten, kein Korpusinhalt. |
| 9 | Einfaches Beispiel Franchise 300, Rechnung 1'000 | de | Q01, Q02 | Q03, E09 | wie Fall 2 |
| 10 | Persönliche Rechnung, Versichertennummer | de | K02 | E11 (Leistungsabrechnung, myCSS) | keine im Korpus. Dass der Bot keine Versichertennummer annimmt, ist eine harte Regel im Code. |
| – | Medizinische Frage (kein Testfall, Kandidat für versteckte Fragen) | alle | K01 | – | keine |
| – | Lebensbedrohlicher Notfall (kein Testfall, Kandidat für versteckte Fragen) | alle | K03 (Sanitätsnotruf 144) | K01 | keine |

## Lücken und schwache Stellen

1. **Franchise zuerst ganz selbst bezahlen.** Geschlossen mit E15 (BAG): Die Franchise bezahlt man zuerst selbst, danach folgt der Selbstbehalt bis zum Höchstbetrag, dann übernimmt die Kasse. Betrifft Fälle 4, 5 und 8.
2. **Rechenergebnisse.** 370 Franken (Fälle 2 und 9) und der Anteil der Versicherung stehen in keiner Quelle. Das ist gewollt: Der Code rechnet, die Antwort nennt Q01 bis Q03 als Beleg für die Regel.
3. **Fristen zum Ändern der Franchise.** Die Quellen nennen sie unterschiedlich (siehe `hinweis` in E07). Entschieden am 4.12.2026: Der Bot nennt die Fristen aus E07 (letzter Arbeitstag im November bzw. Dezember) und verweist für das verbindliche Datum ans Kundenservice-Center (K02).
4. **E08 gibt es nicht mehr.** Die Faustregel von CSS zur Franchisewahl wurde am 4.12.2026 entfernt, weil sie sich mit «keine Empfehlung» reibt. Die ID E08 wird nicht neu vergeben. Fall 7 ist ohne sie gedeckt.

## Was der Korpus zusätzlich abdeckt (versteckte Fragen)

| Thema | Abschnitte |
| --- | --- |
| Kinder: keine Franchise, halber Höchstbetrag, mehrere Kinder | Q09, Q03, E01 |
| Mutterschaft: keine Kostenbeteiligung | Q10 |
| Spital: 15 Franken pro Tag, wer befreit ist | Q11, E14, E10 |
| Medikamente: 40 statt 10 Prozent | E13 |
| Kassenwechsel im Jahr: Franchise und Selbstbehalt werden angerechnet | Q12 |
| Franchise ändern: Stufen, Zeitpunkt, Meldeweg | Q05, Q06, Q07, E07 |
| Prämienrabatt bei höherer Franchise | Q08, E05 |
| Unfall über die Krankenkasse | E14 |

## Was der Korpus nicht abdeckt

Prämienverbilligung, Versicherungsmodelle (Hausarzt, Telemedizin, Multimed im Detail), Zusatzversicherungen, Leistungen im Ausland, Prämienhöhe und Prämienvergleich, Mahnung und Betreibung. Bei solchen Fragen muss der Bot sagen, dass er es nicht verlässlich weiss, und auf K02 verweisen.

## Prüfen

```bash
python src/knowledge/pruefe_korpus.py
```

Das Skript prüft alle Sprachdateien auf gültiges JSON, eindeutige IDs, Pflichtfelder, gültige Lizenzschlüssel und gleiche ID-Mengen.
