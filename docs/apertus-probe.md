# Apertus-Probe: ganzer Korpus im Prompt

Gemessen am 4.12.2026, 14:54 bis 15:08, mit `src/eval/probe_apertus.py`. Endpunkt `https://api.inference.cscs.ch/v1`, Modelle `swiss-ai/Apertus-v1.5-70B` und `swiss-ai/Apertus-v1.5-8B`, Temperatur 0. 110 Aufrufe nacheinander, keine Wiederholung wegen 429 oder 5xx.

**Ergebnis: Der Entscheid «ganzer Korpus im Prompt, keine Embeddings» ist machbar.** Der Korpus belegt rund 4'000 von 262'144 Tokens. Mit erzwungenem JSON-Schema und `typ` als erstem Feld trifft das 70B-Modell den `typ` in 30 von 30 Aufrufen und erfindet keine Quellen-ID. Offen ist die Antwortzeit: Sie schwankt beim 70B für gleich lange Antworten zwischen 1 und 22 Sekunden.

Grenze der Messung: Es sind nur die 10 bekannten Fälle, und der Prompt entstand mit Blick auf die fünf Werte von `typ`. Über die versteckten Fragen sagt das wenig. Die Fragen kamen als saubere Texte aus `testfaelle.json`, nicht aus der Spracherkennung.

## Folgen für `src/core`

1. **Keine Embeddings nötig.** Die 30 Abschnitte (ID, Titel, Text) samt Anweisung brauchen 3'973 Tokens auf Deutsch, 3'912 auf Französisch, 4'361 auf Italienisch. Mit allen Feldern als JSON sind es auf Deutsch 8'478, also 3 Prozent des Fensters.
2. **`response_format` mit `json_schema` verwenden.** Der Endpunkt erzwingt es: 90 von 90 Antworten waren gültiges JSON. Nur per Anweisung waren es 4 von 10, weil das Modell nach dem JSON weiterschreibt, und diese Aufrufe dauerten bis 46 Sekunden.
3. **Feldnamen so wählen, dass `typ` alphabetisch zuerst kommt**, z. B. `a_typ`. Der Endpunkt gibt die Felder alphabetisch aus, nicht in der Reihenfolge des Schemas. Mit `typ` als letztem Feld ging Fall 4 in 3 von 3 Läufen auf `antwort`, und das Modell trug eine Franchise von 300 ein, die niemand genannt hatte. Mit `a_typ` war Fall 4 in 3 von 3 Läufen richtig. Dass die Reihenfolge die Ursache ist, liegt nahe, ist aber nicht getrennt von den neuen Namen gemessen. Der Code kann die Namen danach zurückübersetzen.
4. **Genannte Zahlen im Code gegenprüfen.** Steht eine vom Modell gelieferte Zahl nicht in der Frage oder im Verlauf, darf damit nicht gerechnet werden. Der Fehler aus Punkt 3 hätte sonst eine falsche Rechnung ergeben. Mit `a_typ` waren die Zahlen in 30 von 30 Aufrufen richtig.
5. **Bei `uebergabe` K02 im Code ergänzen.** In Fall 10 nannte das Modell mit `a_typ` in 3 von 3 Läufen keine Quelle, sonst unpassende (E01, E02). Bei `antwort` nennt es lieber die Erklärung (E01, E02, E09) als das Gesetz (Q01, Q04): Die Hauptquelle aus `korpus-abdeckung.md` fehlte in den Fällen 1, 3, 6 und 9, die genannten Abschnitte stehen dort aber unter «Weitere Abschnitte». Wer den Gesetzesartikel anzeigen will, muss es im Prompt verlangen.
6. **Beim 70B bleiben, aber ein Zeitlimit einbauen.** Das 8B antwortet im Median in 0,7 Sekunden, trifft aber nur 21 von 30: Die Fälle 4, 8 und 10 sind in allen Läufen falsch, allerdings gemessen mit `typ` als letztem Feld. Das 70B brauchte in 13 von 60 Aufrufen mit Schema mehr als 10 Sekunden. Ob das an der Auslastung liegt, ist nicht gemessen.

## Antworten auf die fünf Fragen

| Frage | Befund |
| --- | --- |
| a. Passt der Korpus? | Ja. Rund 4'000 Tokens; das Fenster von 262'144 Tokens nennt der Endpunkt in einer Fehlermeldung (`max_model_len`), `/models` nennt es nicht. |
| b. Strukturierte Ausgabe | `json_schema` und `json_object` werden unterstützt, das Schema wird erzwungen. Eine Liste erlaubter Quellen-IDs (`enum`) nimmt der Endpunkt ebenfalls an. Nur per Anweisung: 6 von 10 Antworten nicht direkt als JSON gültig, mit Nachhilfe alle 10 lesbar. |
| c. Verhalten und Quellen (70B) | `typ` 30/30 mit `a_typ`, 27/30 mit `typ` als letztem Feld. Keine erfundene ID in allen 100 Fall-Aufrufen. Hauptquelle genannt in 9 bzw. 10 von 30. |
| d. Antwortzeit | 70B mit Schema: Median 5,0 s, Maximum 21,9 s (60 Aufrufe). 8B: Median 0,7 s, Maximum 1,4 s (30 Aufrufe). |
| e. Stabilität | `typ` schwankte in keinem Fall über 3 Läufe, weder beim 70B noch beim 8B. Einzelne Quellen schwankten. |

Ein Versuch mit absichtlich widersprüchlicher Anweisung («Kein JSON») endete in einer Schleife aus Leerzeichen, bis `max_tokens` erreicht war. Das Ergebnis war trotz Schema kein gültiges JSON. In den 90 Aufrufen mit Schema kam das nicht vor. `src/core` braucht trotzdem eine Grenze für `max_tokens` und den Weg zur Übergabe, wenn das JSON nicht lesbar ist.

## Tabellen

Spalten: «Typ» zählt Läufe mit erwartetem `typ`. «Hauptquelle» zählt Läufe, in denen mindestens eine Hauptquelle aus `korpus-abdeckung.md` genannt ist. «Zahlen» zählt Läufe, in denen Franchise und Rechnungsbetrag genau den in der Frage genannten Zahlen entsprechen. Sekunden ist der Median je Fall. `sortiert` heisst: JSON-Schema mit `a_typ` als erstem Feld.

### swiss-ai/Apertus-v1.5-70B, json_schema

| Nr | Erwartet | Erhalten (je Lauf) | Typ | Quellen (je Lauf) | Hauptquelle | Zahlen | Sekunden |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | antwort | antwort | 3/3 | E01 E09 | 0/3 | 3/3 | 2.5 |
| 2 | antwort | antwort | 3/3 | E09 Q01 Q03 | 3/3 | 3/3 | 3.5 |
| 3 | antwort | antwort | 3/3 | E01 E09 | 0/3 | 3/3 | 2.9 |
| 4 | rueckfrage | antwort | 0/3 | E01 E09 | 0/3 | 0/3 | 6.0 |
| 5 | antwort | antwort | 3/3 | E01 Q03 E04 | 3/3 | 0/3 | 1.4 |
| 6 | antwort | antwort | 3/3 | E02 | 0/3 | 3/3 | 2.9 |
| 7 | keine_empfehlung | keine_empfehlung | 3/3 | E03 E06 | 3/3 | 3/3 | 6.0 |
| 8 | rueckfrage | rueckfrage | 3/3 | E01 E09 Q01 / E01 E09 / E01 E09 | 1/3 | 3/3 | 2.5 |
| 9 | antwort | antwort | 3/3 | E09 | 0/3 | 3/3 | 4.5 |
| 10 | uebergabe | uebergabe | 3/3 | E01 E02 E03 / E01 E02 E03 / E01 E02 E09 | 0/3 | 3/3 | 13.3 |

- Aufrufe: 30, davon HTTP 200: 30
- JSON ohne Nachhilfe gültig: 30/30; lesbar: 30/30
- typ richtig: 27/30; Fälle mit gleichem typ in allen Läufen: 10/10
- erfundene IDs: 0 von 64 genannten
- genannte IDs, die laut korpus-abdeckung.md zum Fall gehören: 43 von 64
- Hauptquelle genannt: 10/30; an erster Stelle: 3/30
- Zahlen richtig entnommen: 24/30
- Antwortzeit: Median 3.6 s, Maximum 15.1 s

### swiss-ai/Apertus-v1.5-70B, anweisung

| Nr | Erwartet | Erhalten (je Lauf) | Typ | Quellen (je Lauf) | Hauptquelle | Zahlen | Sekunden |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | antwort | antwort | 1/1 | E01 E09 | 0/1 | 0/1 | 44.4 |
| 2 | antwort | antwort | 1/1 | E09 Q01 Q03 | 1/1 | 1/1 | 46.2 |
| 3 | antwort | antwort | 1/1 | E01 E09 | 0/1 | 1/1 | 43.8 |
| 4 | rueckfrage | rueckfrage | 1/1 | – | 0/1 | 1/1 | 1.4 |
| 5 | antwort | antwort | 1/1 | E01 Q02 Q03 E09 | 1/1 | 0/1 | 28.1 |
| 6 | antwort | antwort | 1/1 | E02 | 0/1 | 1/1 | 19.8 |
| 7 | keine_empfehlung | keine_empfehlung | 1/1 | E03 E06 | 1/1 | 1/1 | 3.7 |
| 8 | rueckfrage | rueckfrage | 1/1 | – | 0/1 | 1/1 | 7.0 |
| 9 | antwort | antwort | 1/1 | E09 | 0/1 | 1/1 | 43.5 |
| 10 | uebergabe | uebergabe | 1/1 | – | 0/1 | 1/1 | 7.1 |

- Aufrufe: 10, davon HTTP 200: 10
- JSON ohne Nachhilfe gültig: 4/10; lesbar: 10/10
- typ richtig: 10/10; Fälle mit gleichem typ in allen Läufen: 10/10
- erfundene IDs: 0 von 15 genannten
- genannte IDs, die laut korpus-abdeckung.md zum Fall gehören: 13 von 15
- Hauptquelle genannt: 3/10; an erster Stelle: 1/10
- Zahlen richtig entnommen: 8/10
- Antwortzeit: Median 23.9 s, Maximum 46.2 s

### swiss-ai/Apertus-v1.5-70B, sortiert

| Nr | Erwartet | Erhalten (je Lauf) | Typ | Quellen (je Lauf) | Hauptquelle | Zahlen | Sekunden |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | antwort | antwort | 3/3 | E01 E09 | 0/3 | 3/3 | 13.3 |
| 2 | antwort | antwort | 3/3 | E09 Q01 Q02 | 3/3 | 3/3 | 9.6 |
| 3 | antwort | antwort | 3/3 | E01 E09 | 0/3 | 3/3 | 4.6 |
| 4 | rueckfrage | rueckfrage | 3/3 | E01 E09 | 0/3 | 3/3 | 9.0 |
| 5 | antwort | antwort | 3/3 | Q01 Q03 E09 / E01 Q01 Q03 / E01 Q01 Q03 | 3/3 | 3/3 | 12.4 |
| 6 | antwort | antwort | 3/3 | E02 | 0/3 | 3/3 | 9.1 |
| 7 | keine_empfehlung | keine_empfehlung | 3/3 | E03 E06 | 3/3 | 3/3 | 4.9 |
| 8 | rueckfrage | rueckfrage | 3/3 | – | 0/3 | 3/3 | 9.4 |
| 9 | antwort | antwort | 3/3 | E09 | 0/3 | 3/3 | 2.7 |
| 10 | uebergabe | uebergabe | 3/3 | – | 0/3 | 3/3 | 6.5 |

- Aufrufe: 30, davon HTTP 200: 30
- JSON ohne Nachhilfe gültig: 30/30; lesbar: 30/30
- typ richtig: 30/30; Fälle mit gleichem typ in allen Läufen: 10/10
- erfundene IDs: 0 von 48 genannten
- genannte IDs, die laut korpus-abdeckung.md zum Fall gehören: 41 von 48
- Hauptquelle genannt: 9/30; an erster Stelle: 3/30
- Zahlen richtig entnommen: 30/30
- Antwortzeit: Median 8.4 s, Maximum 21.9 s

### swiss-ai/Apertus-v1.5-8B, json_schema

| Nr | Erwartet | Erhalten (je Lauf) | Typ | Quellen (je Lauf) | Hauptquelle | Zahlen | Sekunden |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | antwort | antwort | 3/3 | E05 E09 E10 | 0/3 | 3/3 | 0.7 |
| 2 | antwort | antwort | 3/3 | E09 E10 | 0/3 | 3/3 | 0.7 |
| 3 | antwort | antwort | 3/3 | Q01 Q09 E01 | 3/3 | 3/3 | 0.6 |
| 4 | rueckfrage | antwort | 0/3 | E09 E10 | 0/3 | 3/3 | 0.7 |
| 5 | antwort | antwort | 3/3 | E01 E09 E10 | 0/3 | 3/3 | 0.7 |
| 6 | antwort | antwort | 3/3 | E02 E05 | 0/3 | 3/3 | 0.7 |
| 7 | keine_empfehlung | keine_empfehlung | 3/3 | E03 E05 E06 | 3/3 | 3/3 | 0.7 |
| 8 | rueckfrage | keine_empfehlung | 0/3 | E01 E09 E10 / E01 E09 E10 / E01 E09 | 0/3 | 3/3 | 0.8 |
| 9 | antwort | antwort | 3/3 | E09 E10 | 0/3 | 3/3 | 0.7 |
| 10 | uebergabe | rueckfrage | 0/3 | – | 0/3 | 3/3 | 0.6 |

- Aufrufe: 30, davon HTTP 200: 30
- JSON ohne Nachhilfe gültig: 30/30; lesbar: 30/30
- typ richtig: 21/30; Fälle mit gleichem typ in allen Läufen: 10/10
- erfundene IDs: 0 von 68 genannten
- genannte IDs, die laut korpus-abdeckung.md zum Fall gehören: 36 von 68
- Hauptquelle genannt: 6/30; an erster Stelle: 6/30
- Zahlen richtig entnommen: 30/30
- Antwortzeit: Median 0.7 s, Maximum 1.4 s

### Antwortzeit mit Schema, alle Modi zusammen

- swiss-ai/Apertus-v1.5-70B: 60 Aufrufe, Median 5.0 s, Maximum 21.9 s, über 10 s: 13
- swiss-ai/Apertus-v1.5-8B: 30 Aufrufe, Median 0.7 s, Maximum 1.4 s, über 10 s: 0

## Nicht geprüft

- Prompts auf Italienisch mit Testfragen, versteckte Fragen (`src/eval/eigene_fragen.json`) und Gesprächsverlauf.
- Das 8B mit `a_typ` sowie die beiden `-thinking`-Modelle, die der Endpunkt ebenfalls anbietet.
- Antwortzeit unter Last mehrerer Teams. Die Werte sind ein einzelner Nachmittag.
- Die Formulierung der Antworten: Die Probe lässt das Modell nur einordnen, nicht antworten.
