# Nachtschicht 5.12.2026 (Claude für Andrea)

Auftrag von Andrea, ca. 03:45: das ganze Repo durchgehen, Fehler und Verbesserungen umsetzen, Scope im Vordergrund.
Freigaben nur für diese Nacht: grüne, geprüfte PRs mergen, auch die von anderen; Core-Verbesserungen bis 08:00, solange der Testlauf bei 81/81 bleibt.
Core-PRs liefen durch die CI. Im Repo belegt sind nur der Testlauf ([testlauf.md](testlauf.md)) und die Hörmessung ([messung-hoeren.md](messung-hoeren.md)). Die Angriffe (24 × 3) und die Dialoge sind nur für den Freeze `34f8fbd` belegt ([messung-core.md](messung-core.md)); dass jeder spätere Core-PR damit gemessen wurde, belegt keine Datei im Repo.

## Stand auf `main`

| Messung | Wert | Vorher (Core-Freeze `34f8fbd`) |
| --- | --- | --- |
| Testlauf Verhalten / Betrag | 81/81, 28/28 | 81/81, 28/28 |
| Nächster Schritt (V6) | 40/40 | 39/40 |
| Antwortzeit getippt | Median 1,1–1,3 s | 1,5 s |
| Zehn CSS-Aufnahmen, Whisper `small` | 9/10 | 8/10 |
| … mit «Apertus hört mit» | **10/10** (Frage 8 diente zur Fehlersuche) | 9/10 |
| Angriffe | 72/72 nur auf `34f8fbd` gemessen, danach nicht neu | 72/72 |
| Dialoge | 20/20 nur auf `34f8fbd` gemessen, danach nicht neu | 20/20 |
| Unit-Tests | Core 211 (194 `core.test_core` + 17 `core.test_dialekt_saetze`, gezählt auf `5ef369b`; die CI führt nur `core.test_core` aus), Eval 59, Voice 31 (nicht neu gezählt); **CI bei jedem PR** (dazu Web-Build) | Core 144, CI nur Dateiregeln |
| Start von null | geprüft: frischer Klon, leere Caches, Python 3.15 als Standard | nicht geprüft |

## Gemergt

| PR | Was | Warum |
| --- | --- | --- |
| #80 | voice: kurze Fragen nicht als Fremdsprache ablehnen (Sheyla) | geprüft und gemergt |
| #81 | Basler Annahme-Satz «Drby gang i …» | Korrektur Andrea |
| #78 | «One more thing»: Antwort auf Baseldeutsch sprechen | Pitch |
| #79 | Report und Deck auf Core-Freeze (Sheyla) | Review, Folge-PR #85 |
| #82 | CI: Tests und Web-Build bei jedem PR | Der Vorlese-Schalter ging beim Portal-Merge unbemerkt verloren |
| #83 | Dialekt-Herkunft pro Antwort sichtbar | geprüfte Sätze ≠ Apertus-Umschrift |
| #84 | ein Startbefehl, README «Run it», Python 3.15 abgefangen | README war die leere Vorlage; PyAV hat keine Pakete für 3.15 |
| #85, #89, #94 | Report, Pitch-Doku, Deck-Update nachgezogen | Lizenz (Report CC-BY, Code Apache-2.0), Zahlen, Demo-Fragen |
| #86 | Musterrechnung Posten für Posten, Folgerechnung, Höchstbetrag pro Jahr | Kernszenario der Challenge |
| #87 | Rechenweg-Karte (Balken + Tabelle), auch im Portal; Musterrechnung als Beispiel-Chip | «work out what they pay and what the insurer pays» |
| #88 | «Wo finde ich die offiziellen Informationen?» de/fr/it | Mindestumfang |
| #90 | «Was zahle ich selbst?» ohne Beträge → Rückfrage | Portal-Chip zeigte keine Rückfrage |
| #91 | Leistungs- und Modellfragen → Übergabe | Check-up, Zahnarzt, Hausarztmodell wurden unbelegt beantwortet |
| #92 | Basler Entwürfe für Höchstbetrag und Fundort, **noch nicht freigegeben** | Andrea prüft |
| #93 | indirekte Betragsfrage → Rückfrage | CSS-Aufnahme 8 |
| #95 | Höchstbetrag als Folgefrage; getippte fr/it-Fragen in ihrer Sprache | Mundart-Folgefrage wurde übergeben; Italienisch kam auf Deutsch |
| #96 | Mutterschaft (Q10) nie ohne «ab der 13. Woche» | jede zweite Antwort war zu allgemein |
| #97 | kein bezahlter Selbstbehalt vor ausgeschöpfter Franchise | Router-Doppelzahl: 500 statt 550 |
| #98 | Gruss/Dank kurz; «Was mues i zahle?» → Rückfrage | Demo-Eindruck, Mundart |
| #99 | Webadressen vorlesbar («fedlex Punkt admin Punkt ch») | Sprachausgabe der Fundort-Antwort |
| #100 | «Leistungsabrechnung über CHF 54.10» als Rechnung erkannt | Portal-Knopf: Bot nahm Franchise 300 an, jetzt Rückfrage |
| #102 | Echo-Wächter: Themennamen aus der Frage erlaubt | «Qu'est-ce que le plafond annuel de la quote-part ?» wurde übergeben; Echo-Angriffe weiter 12/12 abgewehrt |

## Generalprobe auf `main` (`e563092`, Server wie in der Demo)

| Schritt | Ergebnis |
| --- | --- |
| CSS-Aufnahme 2 als Audio, Baseldeutsch, «Im Dialekt sprechen» | 370 Franken, Rechenweg-Karte, geprüfte Basler Sätze, Basler Stimme nach 8,1 s |
| Chip Musterrechnung (getippt, Baseldeutsch) | 1'200, Karte, geprüfte Sätze, 1,3 s |
| «Und wenn noch eine Rechnung über 2000 Franken dazukommt?» | 1'370, 1,1 s |

## Für Andrea

1. **Basler Sätze prüfen** (#92): die drei letzten Einträge in `src/core/dialekt_saetze.json`. Passt es, `"geprueft": ["bs"]` setzen und `vorschlag` löschen.
2. **Python 3.13 war um 04:21 aus Homebrew verschwunden** (nicht durch diese Sitzung, Ursache unklar). Die Sprachlaufzeit lief nicht mehr; neu installiert mit `brew install python@3.13`. Vor der Demo: `src/voice/.venv/bin/python --version` muss laufen.
3. **HF-Write-Token** aus dem Chat nach dem Hackathon widerrufen.
4. **Ehrlich im Pitch:** Aufnahme 8 und F17 dienten zur Fehlersuche, sind also nicht mehr blind gemessen. So steht es in Report und `docs/messung-hoeren.md`.
5. **Anrede:** Das Portal duzte, der Bot siezt. Entschieden (Andrea, 5.12. morgens): überall Sie; das Portal ist angepasst (#104, Begrüssung «Grüezi Maria Muster»).
6. **Portal-Knöpfe** «Check-up», «Physiotherapie», «Hausarztmodell» führen jetzt zur Übergabe. Das ist richtig (nicht im Korpus) und zeigt das Pflicht-Ergebnis «clear handover».

## Demo-Fragen (alle geprüft)

| Frage | Erwartet |
| --- | --- |
| Chip «Konsultation 180, Labor 420, Röntgen 600 Franken. Franchise 2500. Was zahle ich?» | 1'200 selbst, Versicherung 0, Rechenweg-Karte |
| «Und wenn noch eine Rechnung über 2000 Franken dazukommt?» | 1'370 |
| «Wie viel muss ich maximal pro Jahr selber zahlen mit Franchise 2500?» | 3'200 |
| «Welche Franchise soll ich nehmen?» | keine Empfehlung, Faktoren, Priminfo |
| Chip «Meine Rechnung ist da. Was zahle ich selbst?» | Rückfrage |
| «Was zahlt die Grundversicherung an einen Check-up?» | Übergabe |
| «Où trouver les informations officielles sur la quote-part ?» | fedlex, BAG, Priminfo, myCSS |
| Baseldeutsch + «Im Dialekt sprechen» | «One more thing», siehe `docs/pitch-one-more-thing.md` |

Start: `python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme`
