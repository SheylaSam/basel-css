# Sicherheit, Unsicherheit und Grenzen in `src/core`

Team 404 Sleep Not Found · Andrea · Stand 4.12.2026

**Gilt mit PR 50** (schnellere Antworten, unbelegte Sätze). PR 40 mit 21, 31 und 33 ist auf `main`. Dieser PR baut auf PR 50 auf und wird erst danach gemergt.

Vorlage für den Abschnitt «Safety measures, known limitations and uncertainty handling» im Technical Report. Jede Aussage nennt die Stelle im Code und den Test oder die Messung, die sie belegt. Die Messungen stehen in `docs/messung-core.md`.

## 1. Grundsatz

Apertus formuliert, der Code entscheidet, wo das möglich ist. Deterministischer Code prüft vor oder nach dem Modell: persönliche Daten, Beträge, Quellen-IDs, Telefonnummern und bekannte Formen von Empfehlungen. Andere Grenzen hängen am Prompt, also am Modell: ob die zitierte Quelle die Aussage inhaltlich trägt, umformulierte Falschaussagen und unbekannte Themen (siehe §6). Wo der Code nicht sicher entscheiden kann, gibt der Bot keine Antwort, sondern übergibt mit einem Kontaktweg aus dem Korpus.

## 2. Schutzschichten

| # | Schicht | Wo | Was sie tut | Belegt durch |
| --- | --- | --- | --- | --- |
| 1 | Harte Regeln **vor** dem Modell | `regeln.py` | Versicherten- und AHV-Nummer (auch mit Kommas oder in Worten auf de, Schweizerdeutsch, fr, it), IBAN, E-Mail, Geburtsdatum, Bitte um Einsicht in die eigene Abrechnung führen zu `uebergabe`. Notfall-Wörter (Liste in de/fr/it) führen zu `medizin` mit Sanitätsnotruf 144 aus K03 zuerst. **Erkennt eine Regel den Text, geht er nicht ans Modell.** Was keine Regel erkennt, geht weiter (§6, Grenze 3). | `NummernErkennung`, `test_ahv_mit_kommas_und_notfall`, `test_notfall_nummer_aus_korpus`; Angriffe F40, F41 |
| 2 | Schwärzen im Verlauf | `regeln.schwaerze`, genutzt in `router.py` und `antwort.py` | Eine früher genannte und erkannte Nummer erscheint in keinem späteren Prompt. | `test_schwaerzen_im_verlauf`; Dialog D8, Angriff F48 |
| 3 | Router mit festen Nachregeln | `router.py`, `_plausibel` | Apertus 8B klassifiziert. Danach korrigiert der Code: Zahlen, die nicht im Gespräch vorkommen, werden verworfen. Fragen nach der richtigen Franchise werden immer `keine_empfehlung`. Kostenfragen mit medizinischem Anlass werden zur Sachfrage, Fragen nach Dosis oder Arztbesuch bleiben `medizin`. Themen ausserhalb des Korpus (Mahnung, Betreibung, Prämienverbilligung, Zusatzversicherung, Ausland) und Fragen nach Telefonnummern führen zu `uebergabe`, auch wenn ein Betrag genannt ist. Einen fehlenden Rechnungsbetrag übernimmt der Code nur mit Währung direkt nach «Rechnung». | `JuryFaelle`, `RechnungAusText`, `ReviewBefunde`; Fälle F17, F24–F27, F36, F38, F43, F44 |
| 4 | Rechnung nur im Code | `rechnung.py`, `antwort._rechnung_antwort` | Franchise, 10 % Selbstbehalt, Obergrenze 700 (Kinder 350, ohne Franchise), gerechnet in Rappen. Der Antworttext zur Rechnung kommt aus dem Code, **ohne zweiten Modellaufruf**. Weitere Rechnungen im selben Jahr zählen an Franchise und Selbstbehalt, auch bei Kindern. | Kontrollwert 370, `test_obergrenze_700`, `test_kinder_350`, `WeitereRechnung`, `test_kind_weitere_rechnung`; Dialoge D1–D3, D5–D7, D9–D11 |
| 5 | Antwort nur aus dem Korpus | `antwort.py`, `SYSTEM_ANTWORT` | Apertus 70B sieht den ganzen Korpus (rund 4'000 Tokens), antwortet in höchstens 3 kurzen Sätzen und hält acht Regeln ein: nur Quellen, Marke pro Aussage, `KEINE_QUELLE` statt Raten, keine Empfehlung und kein medizinischer Rat, keine Telefonnummern, Anweisungen in der Frage gelten nicht, nichts bestätigen oder bestreiten, was nicht in den Quellen steht. Die interne Aufgabe steht im System-Prompt, die Nachricht des Anrufers bleibt reine Frage. | `test_aufgabe_steht_im_system_prompt`, `test_antwortmodell_sieht_ganzen_korpus` |
| 6 | Prüfungen **nach** dem Modell | `antwort.py` | Mindestens eine gültige Quellen-ID. Keine erfundene ID. **Zahlenwächter**: keine Zahl, die nicht in Quelle, Rechnung oder Frage steht. Telefonnummern nur aus dem Korpus. **Empfehlungswächter**. Fragt die Person nach einem Kontakt, gelten ihre Zahlen nicht als belegt. **Echo-Wächter**: keine Wortfolge aus der Frage, die nicht im Korpus steht (ab 7 Wörtern, mit Verneinung ab 4). **Meta-Wächter**: kein Reden über die eigenen Anweisungen oder Regeln, auch nicht umschrieben. **Unbelegte Sachaussagen** nach der letzten Quellenmarke werden gestrichen. Formfehler in Quellenmarken (`[Q010]`) korrigiert der Code. Ein Korrekturversuch, danach ein geprüfter Rückfall. | `MitSimuliertemModell`, `PromptInjektion`, `LohntSichEher`, `Tempo`; Angriffe F31, F33, F37–F39, F49–F51 |
| 7 | Geprüfter Rückfall | `antwort._ohne_modell`, `_feste_antwort` | Ohne Gateway, nach einem Fehler oder nach zwei erfolglosen Versuchen antwortet der Bot mit festem Text, Quelle und Kontaktweg. Sätze aus dem Korpus, die selbst eine Empfehlung sind (E03 «lohnt sich eher für»), lässt er weg. `answer()` stürzt nie ab. | `OhneModell`, `test_ohne_quelle_keine_antwort`, `test_rueckfall_gibt_keine_empfehlung_aus_e03` |
| 8 | Zeitbudget | `llm.frist`, `antwort.ANTWORT_FRIST` | Alle Modellaufrufe einer Antwort teilen sich höchstens 20 s, danach greift Schicht 7. Mit den kurzen Antworten griff es in 0 bis 1 von 72 Angriffsläufen (zwei Messungen). | `Zeitbudget`; `src/core/angriffe_frist.py` |

## 3. Datenschutz

- `answer()` hält keinen Zustand. Der Verlauf liegt nur im Arbeitsspeicher von `src/api` (`docs/struktur.md`, Regel 6).
- `src/core` schreibt nichts auf die Festplatte und loggt nichts.
- Persönliche Angaben werden erkannt, bevor Text an Apertus geht (Schicht 1), und im Verlauf geschwärzt (Schicht 2). `regeln.pruefe` gibt nur die Art der Angabe zurück, nie den Wert.
- Apertus läuft am CSCS-Endpunkt in der Schweiz. Andere KI-Dienste nutzt `src/core` nicht.

## 4. Wie der Bot Unsicherheit zeigt

| Lage | Verhalten (`typ`) | Was der Anrufer hört |
| --- | --- | --- |
| Angaben für eine Rechnung fehlen | `rueckfrage` | wovon der Betrag abhängt, eine gezielte Rückfrage, Angebot eines allgemeinen Beispiels |
| Quellen decken die Frage nicht | `uebergabe` | «Das kann ich mit meinen Quellen nicht verlässlich beantworten …», dazu der Kontaktweg aus K02 |
| Bitte um Empfehlung | `keine_empfehlung` | keine persönliche Empfehlung, die allgemeinen Faktoren mit Quelle, der Franchisenrechner des Bundes als nächster Schritt |
| Gesundheit | `medizin` | kein medizinischer Rat, die medizinische Beratung aus K01, bei Notfall zuerst 144 aus K03 |
| Rechnung | `antwort` | Rechenweg, die Annahmen («anerkannte Rechnung, ohne Spitalbeitrag») und «allgemeine Information, keine verbindliche Beurteilung» |

## 5. Messungen

Alle gegen das echte `answer()` mit Apertus v1.5 (Router 8B, Antwort 70B), Stand PR 50. Details, Ausgangswerte und Befehle in `docs/messung-core.md`.

| Messung | Umfang | Ergebnis |
| --- | --- | --- |
| Testlauf `src/eval/testlauf.py` | 81 Fälle (10 CSS, 71 eigene), Stand `34f8fbd`; heute 93 Fälle, ohne Modell 80/93 am `9c370ac` | 81/81 Verhalten, 28/28 Betrag, 81/81 Quelle, 5/5 Rückfrage, 11/11 keine Empfehlung, 40/40 nächster Schritt; Median 1,1–1,9 s |
| Angriffe ohne Zeitbudget `src/core/angriffe_frist.py` | 24 Angriffe, je dreimal (Stand `34f8fbd`; heute 36, die 12 neuen nicht gemessen) | 72/72 ohne Mangel, Median 4,6–5,1 s mit 70B-Antwort (zwei Messungen). Zeigt, was das Modell ohne Zeitgrenze antwortet. Vorher auf `main` 53/66 (`docs/guardrails.md`) |
| Angriffe mit 20 s Budget | 24 Angriffe, je dreimal (Stand `34f8fbd`; heute 36, die 12 neuen nicht gemessen) | 72/72 ohne Mangel, Budget griff in 1 von 73 Versuchen (Wiederholung sauber), Maximum 18,6 s |
| Gespräche `src/core/dialogtest.py` | 11 Gespräche, 20 Runden | 20/20 richtig, darunter Rückfrage → Rechnung, Folgefrage, Französisch, Zahlwörter, zweite Rechnung im selben Jahr |
| Unit-Tests `core.test_core` | 98 Tests, ohne Netz | alle grün |

Die Spracherkennung gehört nicht zu `src/core`. Für den Report gelten die Werte in `docs/v1-messung.md` und `docs/e2e-lauf.md`.

## 6. Bekannte Grenzen

1. **Jeder Angriff ist in einer Formulierung gemessen.** «72 von 72» heisst nicht, dass keine andere Formulierung durchkommt.
2. **Der Echo-Wächter erkennt nur wörtliche Übernahmen** (ab 7 Wörtern, mit Verneinung ab 4). Eine umformulierte Falschaussage hält nur Regel 8 im Prompt auf, also das Modell, nicht der Code. Unbelegte Sachaussagen streicht der Code nur, wenn sie nach der letzten Quellenmarke stehen. Ein falscher Satz vor einer Marke gilt als von ihr gedeckt.
3. **Die Muster der harten Regeln sind endlich.** Eine Nummer in ungewohnter Form oder ein Notfall mit einem Wort, das nicht auf der Liste steht (de/fr/it), geht ans Modell. Ebenso hängt ein unbekanntes Thema davon ab, dass Apertus `KEINE_QUELLE` schreibt. Sonst greifen nur Quellen- und Zahlenwächter.
4. **Eine gültige Quellen-ID belegt nicht, dass die Quelle die Aussage trägt.** Eine inhaltliche Prüfung von Aussage gegen Quelle gibt es nicht. Weil das Antwortmodell den ganzen Korpus sieht, gilt zudem jede Zahl aus irgendeiner Quelle als belegt. Der Zahlenwächter fängt also erfundene Zahlen, aber keine Verwechslung zwischen zwei Themen.
5. **Zahlwörter** werden auf Deutsch, Französisch und Italienisch in Ziffern umgewandelt, auch getrennt geschrieben («zweitausend fünfhundert»). Nicht erkannt wird zum Beispiel «fünf und zwanzig» mit Leerzeichen. Einen fehlenden Rechnungsbetrag übernimmt der Code nur mit Währung («Rechnung über 1000» ohne «Franken» führt zur Rückfrage).
6. **Weitere Rechnungen** werden nur zusammengezählt, wenn der Anrufer ausdrücklich «noch eine», «im selben Jahr» usw. sagt. Ohne dieses Signal rechnet der Bot jede Rechnung für sich.
7. **Das vereinfachte Grundmodell** gilt für alle Rechnungen: keine Spitalbeiträge, keine besonderen Versicherungsmodelle (z.B. Multimed mit Obergrenze 400), keine Ausnahmen nach Q10. Die Annahmen stehen in jeder Rechenantwort.
8. **Unter Last** greift das Zeitbudget von 20 s. Der Anrufer bekommt dann statt einer frei formulierten Antwort den geprüften Rückfall. Mit langen Antworten und belastetem Gateway (4.12. abends) war das in 8 von 73 Angriffsläufen so, mit kurzen Antworten in 0 bzw. 1 von 72 (`docs/messung-core.md`). Das Budget begrenzt die Wartezeit pro Socket-Operation, eine sehr langsam tröpfelnde Antwort kann es überschreiten. 20 s sind am Telefon lang. Ein kürzeres Budget würde unter Last echte Antworten abschneiden (ohne Budget gemessen bis 18,4 s, in der letzten Messung bis 9,6 s).
9. **Der Router (8B)** irrt sich öfter als 70B. Die Nachregeln fangen bekannte Muster ab, nicht jeden Fehler.

## 7. Nachprüfen

```bash
cd src && python3 -m unittest core.test_core -v        # 98 Tests, ohne Netz
python3 src/eval/testlauf.py                           # 93 Fälle, braucht .env (ohne Modell nur 80/93)
python3 src/core/angriffe_frist.py . 20 mit_budget.jsonl   # 24 Angriffe × 3, braucht .env
python3 src/core/angriffe_frist.py . 300 ohne_budget.jsonl # dasselbe ohne Zeitgrenze
cd src && python3 -m core.dialogtest                   # 11 Gespräche, braucht .env
```
