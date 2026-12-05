# Mundart-Prüfung: Aargau (ag) und Bern (be)

Entwürfe für die festen Sätze in `src/core/dialekt_saetze.json`. Abgeleitet aus dem Datensatz `Don69andrea/css-dialekt-trainingsdaten` (Varianten aargau, bern). **Nichts davon ist freigegeben.** Ein Dialekt wird erst verwendet, wenn sein Kürzel unter `"geprueft"` steht.

**So prüfen (etwa 10 Minuten pro Dialekt):**
1. Hören: `afplay build/probe/ag_ALLE.wav` bzw. `be_ALLE.wav` (alle Sätze mit Beispielzahlen, SwissDial-Stimme). Einzelne Sätze: `build/probe/ag_04_franchise.wav` usw.
2. Pro Zeile ankreuzen: **echt**, **falsch** oder eine **Änderung** eintragen.
3. Passt alles: In der Datei bei jedem Satz das Kürzel in `"geprueft"` ergänzen (z. B. `["bs", "zh", "ag"]`) und den Hinweis zum Dialekt aus `vorschlag` entfernen. Bei Änderungen den Satz direkt anpassen.
4. Damit die Stimme den Dialekt **spricht**, muss er zusätzlich im Sprach-Gate freigegeben werden (#116). Das ist eine eigene Änderung.

Die Hörproben liegen nur lokal in `build/probe/` (nicht im Repo; Stimmen CC BY-NC 4.0, nur nicht-kommerziell).

## Aargau (ag)

Prüfer/in: ______________________  Datum/Zeit: __________

| # | Hochdeutsch | Entwurf | echt | falsch | Änderung |
|---|---|---|---|---|---|
| 1 `start` | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: | Bi ere Rächnig vo 1'000 Franke und ere Franchise vo 300 Franke: | ☐ | ☐ | |
| 2 `start_bereits` | Bei einer Rechnung von 1'000 Franken, einer Franchise von 300 Franken, von der schon 200 Franken angerechnet sind: | Bi ere Rächnig vo 1'000 Franke und ere Franchise vo 300 Franke, wo scho 200 Franke devo aagrächnet sind: | ☐ | ☐ | |
| 3 `start_kind` | Bei einer Rechnung von 1'000 Franken für ein Kind, ohne Franchise: | Bi ere Rächnig vo 1'000 Franke für es Chind, ohni Franchise: | ☐ | ☐ | |
| 4 `franchise` | Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. | Zersch zahled Si 300 Franke sälber, das isch de Rescht vo Ihrere Franchise. | ☐ | ☐ | |
| 5 `franchise_ausgeschoepft` | Ihre Franchise ist schon ausgeschöpft, dafür fällt nichts mehr an. | Ihri Franchise isch scho usgschöpft, defür chunnt nüt meh dezue. | ☐ | ☐ | |
| 6 `selbstbehalt` | Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. | Vom Rescht, also 700 Franke, zahled Si 10 Prozänt Selbstbehalt, das sind 70 Franke. | ☐ | ☐ | |
| 7 `selbstbehalt_ganze_rechnung` | Von der Rechnung, 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. | Vo de Rächnig, 700 Franke, zahled Si 10 Prozänt Selbstbehalt, das sind 70 Franke. | ☐ | ☐ | |
| 8 `obergrenze` | Vom Rest, 700 Franken, wären es zehn Prozent, aber der Selbstbehalt ist auf 700 Franken pro Jahr begrenzt. Sie zahlen deshalb noch 70 Franken. | Vom Rescht, 700 Franke, wäred s 10 Prozänt, aber de Selbstbehalt isch uf 700 Franke pro Johr begränzt. Si zahled drum no 70 Franke. | ☐ | ☐ | |
| 9 `obergrenze_ganze_rechnung` | Von der Rechnung, 700 Franken, wären es zehn Prozent, aber der Selbstbehalt ist auf 700 Franken pro Jahr begrenzt. Sie zahlen deshalb noch 70 Franken. | Vo de Rächnig, 700 Franke, wäred s 10 Prozänt, aber de Selbstbehalt isch uf 700 Franke pro Johr begränzt. Si zahled drum no 70 Franke. | ☐ | ☐ | |
| 10 `kein_selbstbehalt` | Die ganze Rechnung fällt unter die Franchise, ein Selbstbehalt kommt noch nicht dazu. | Di ganz Rächnig fallt under d Franchise, en Selbstbehalt chunnt no ned dezue. | ☐ | ☐ | |
| 11 `total` | Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. | Zäme zahled Si 370 Franke, d Versicherig übernimmt 630 Franke. | ☐ | ☐ | |
| 12 `annahme` | Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. | Debi gang ich vom vereifachte Grundmodell us: D Rächnig isch anerchännt, ohni Spitalbitrag und ohni Sonderfäll. | ☐ | ☐ | |
| 13 `kein_rat` | Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Das isch e allgemeini Information, kei verbindlichi Beurteilig vo Ihrere Abrächnig. | ☐ | ☐ | |
| 14 `jahresmax` | Mit einer Franchise von 300 Franken zahlen Sie in einem Kalenderjahr höchstens 1'000 Franken selbst: zuerst die Franchise von 300 Franken, danach 10 Prozent Selbstbehalt, aber höchstens 70 Franken. | Mit ere Franchise vo 300 Franke zahled Si i eim Kaländerjohr höchschtens 1'000 Franke sälber: zersch d Franchise vo 300 Franke, dernoh 10 Prozänt Selbstbehalt, aber höchschtens 70 Franke. | ☐ | ☐ | |
| 15 `jahresmax_rest` | Darüber übernimmt die Versicherung die Kosten. Die Prämien sind darin nicht enthalten. | Was drüber isch, übernimmt d Versicherig. D Prämie sind do ned drin. | ☐ | ☐ | |
| 16 `fundort` | Verbindlich sind das Krankenversicherungsgesetz, Artikel 64, und die Verordnung über die Krankenversicherung, Artikel 103, beide auf fedlex.admin.ch. Verständlich erklärt das Bundesamt für Gesundheit Franchise und Selbstbehalt auf bag.admin.ch, Franchisen vergleichen können Sie auf priminfo.admin.ch. Ihre eigenen Beträge zeigt die Leistungsabrechnung, bei der CSS auch in myCSS. Die Links stehen unten bei den Quellen. | Verbindlich sind s Chrankeversicherigsgsetz, Artikel 64, und d Verordnig über d Chrankeversicherig, Artikel 103, beidi uf fedlex.admin.ch. Verständlich erklärt s Bundesamt für Gsundheit d Franchise und de Selbstbehalt uf bag.admin.ch, Franchise vergliiche chönd Si uf priminfo.admin.ch. Ihri eigete Beträg zeigt d Leischtigsabrächnig, bi de CSS au im myCSS. D Links stönd unde bi de Quelle. | ☐ | ☐ | |

**Unsichere Formen (bitte bewusst entscheiden):**
- `franchise`: ag: «de Rescht vo Ihrere Franchise» frei nach Datensatz («di restliche … vo Ihrere Franchise»); wörtlich wäre «de no offni Teil».
- `annahme`: ag: «anerchännt» oder «anerkannt»? «Debi» oder «Dodebii»?
- `jahresmax_rest`: ag: «Was drüber isch» oder «Was drüber usgoht»?
- `fundort`: ag/be: Behördennamen (Chrankeversicherigsgsetz, Bundesamt für Gsundheit) mundartlich oder hochdeutsch lassen? be: «stöh unger» oder «sy unger»?

## Bern (be)

Prüfer/in: ______________________  Datum/Zeit: __________

| # | Hochdeutsch | Entwurf | echt | falsch | Änderung |
|---|---|---|---|---|---|
| 1 `start` | Bei einer Rechnung von 1'000 Franken und einer Franchise von 300 Franken: | Bi nere Rächnig vo 1'000 Franke u nere Franchise vo 300 Franke: *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 2 `start_bereits` | Bei einer Rechnung von 1'000 Franken, einer Franchise von 300 Franken, von der schon 200 Franken angerechnet sind: | Bi nere Rächnig vo 1'000 Franke u nere Franchise vo 300 Franke, wo dervo scho 200 Franke aagrächnet sy: *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 3 `start_kind` | Bei einer Rechnung von 1'000 Franken für ein Kind, ohne Franchise: | Bi nere Rächnig vo 1'000 Franke für nes Ching, ohni Franchise: *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 4 `franchise` | Zuerst zahlen Sie 300 Franken selbst, das ist der noch offene Teil Ihrer Franchise. | Zersch zahlet Dir 300 Franke säuber, das isch dr Räschte vo Öiere Franchise. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 5 `franchise_ausgeschoepft` | Ihre Franchise ist schon ausgeschöpft, dafür fällt nichts mehr an. | Öii Franchise isch scho ufbruucht, da chunnt nüt meh derzue. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 6 `selbstbehalt` | Vom Rest, also 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. | Vom Räschte, auso 700 Franke, zahlet Dir 10 Prozänt Selbstbehalt, das sy 70 Franke. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 7 `selbstbehalt_ganze_rechnung` | Von der Rechnung, 700 Franken, zahlen Sie zehn Prozent Selbstbehalt, das sind 70 Franken. | Vo dr Rächnig, 700 Franke, zahlet Dir 10 Prozänt Selbstbehalt, das sy 70 Franke. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 8 `obergrenze` | Vom Rest, 700 Franken, wären es zehn Prozent, aber der Selbstbehalt ist auf 700 Franken pro Jahr begrenzt. Sie zahlen deshalb noch 70 Franken. | Vom Räschte, 700 Franke, wäre's 10 Prozänt, aber meh aus 700 Franke Selbstbehalt im Jahr müesst Dir nid zahle. Drum zahlet Dir nume no 70 Franke. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 9 `obergrenze_ganze_rechnung` | Von der Rechnung, 700 Franken, wären es zehn Prozent, aber der Selbstbehalt ist auf 700 Franken pro Jahr begrenzt. Sie zahlen deshalb noch 70 Franken. | Vo dr Rächnig, 700 Franke, wäre's 10 Prozänt, aber meh aus 700 Franke Selbstbehalt im Jahr müesst Dir nid zahle. Drum zahlet Dir nume no 70 Franke. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 10 `kein_selbstbehalt` | Die ganze Rechnung fällt unter die Franchise, ein Selbstbehalt kommt noch nicht dazu. | Di ganzi Rächnig fallt unger d Franchise, Selbstbehalt chunnt no kene derzue. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 11 `total` | Zusammen zahlen Sie 370 Franken, die Versicherung übernimmt 630 Franken. | Aues zäme zahlet Dir 370 Franke, d Versicherig übernimmt 630 Franke. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 12 `annahme` | Dabei gehe ich vom vereinfachten Grundmodell aus: Die Rechnung ist anerkannt, ohne Spitalbeitrag und ohne Sonderfälle. | Derby gahn i vom vereifachte Grundmodäu us: D Rächnig isch anerchennt, ohni Spitaubytrag u ohni Sonderfäu. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 13 `kein_rat` | Dies ist eine allgemeine Information, keine verbindliche Beurteilung Ihrer Abrechnung. | Das isch en augemeini Information, ke verbindlechi Beurteilig vo Öiere Abrächnig. *(Entwurf von Sheyla/Claude, 5.12. 00:28)* | ☐ | ☐ | |
| 14 `jahresmax` | Mit einer Franchise von 300 Franken zahlen Sie in einem Kalenderjahr höchstens 1'000 Franken selbst: zuerst die Franchise von 300 Franken, danach 10 Prozent Selbstbehalt, aber höchstens 70 Franken. | Mit nere Franchise vo 300 Franke zahlet Dir imne Kaländerjahr höchstens 1'000 Franke säuber: zersch d Franchise vo 300 Franke, drnache 10 Prozänt Selbstbehalt, aber höchstens 70 Franke. | ☐ | ☐ | |
| 15 `jahresmax_rest` | Darüber übernimmt die Versicherung die Kosten. Die Prämien sind darin nicht enthalten. | Was drüber geit, übernimmt d Versicherig. D Prämie sy da nid drin. | ☐ | ☐ | |
| 16 `fundort` | Verbindlich sind das Krankenversicherungsgesetz, Artikel 64, und die Verordnung über die Krankenversicherung, Artikel 103, beide auf fedlex.admin.ch. Verständlich erklärt das Bundesamt für Gesundheit Franchise und Selbstbehalt auf bag.admin.ch, Franchisen vergleichen können Sie auf priminfo.admin.ch. Ihre eigenen Beträge zeigt die Leistungsabrechnung, bei der CSS auch in myCSS. Die Links stehen unten bei den Quellen. | Verbindlech sy ds Chrankeversicherigsgsetz, Artikel 64, u d Verordnig über d Chrankeversicherig, Artikel 103, beidi uf fedlex.admin.ch. Verständlech erklärt ds Bundesamt für Gsundheit d Franchise u dr Selbstbehalt uf bag.admin.ch, Franchise vergliche chöit Dir uf priminfo.admin.ch. Öii eigete Beträg zeigt d Leischtigsabrechnig, bi dr CSS o im myCSS. D Links stöh unger bi de Quelle. | ☐ | ☐ | |

**Unsichere Formen (bitte bewusst entscheiden):**
- `jahresmax`: be: «imne Kaländerjahr» oder «i eim Kaländerjahr»?
- `fundort`: ag/be: Behördennamen (Chrankeversicherigsgsetz, Bundesamt für Gsundheit) mundartlich oder hochdeutsch lassen? be: «stöh unger» oder «sy unger»?

## Was nicht geprüft werden konnte

- **Klang und Aussprache:** Claude hört die Dateien nicht. Erzeugt wurden sie (ag: 16, be: 16, alle mit plausibler Länge), beurteilt hat sie niemand.
- **Wortwahl:** Formen stammen aus dem Datensatz (selbst ungeprüft für Aargau und Bern) und sind nicht mit Idiotikon oder Sprachatlas abgeglichen.
- **Bern:** 13 der 16 Sätze sind ältere Entwürfe; neu sind nur `jahresmax`, `jahresmax_rest` und `fundort`. Bern nutzt die Berner Höflichkeitsform (Dir/Öich), keine Du-Form.
- Die Stimme liest Zahlen teils hochdeutsch (« tausend »).
