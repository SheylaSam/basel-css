# src/core

Harte Regeln, Router, Rechenfunktion, Quellenprüfung und die Anbindung an Apertus (`answer`).

Verantwortlich: Andrea. Regeln und Schnittstellen: [docs/struktur.md](../../docs/struktur.md).

## Ablauf von `answer(text, verlauf, sprache=None, dialekt=None)`

1. **Harte Regeln** (`regeln.py`): Versicherten-/AHV-Nummer, IBAN, E-Mail, Geburtsdatum, Bitte um Einsicht in die eigene Abrechnung → `uebergabe`. Notfall-Wörter → `medizin`, zuerst der Sanitätsnotruf aus `K03`, danach die medizinische Beratung. Der Text geht in diesen Fällen nicht ans Modell.
2. **Router** (`router.py`): ein Apertus-Aufruf mit JSON-Ausgabe → Verhaltensweise, Absicht, Sprache, genannte Zahlen. Zahlen, die im Gespräch nicht vorkommen, werden verworfen. Ohne Gateway: Stichwort-Regeln.
3. **Rechnung** (`rechnung.py`): Franchise, 10 % Selbstbehalt, Obergrenze 700 (Kinder 350). Rechnet in Rappen. Kontrollwert: Franchise 300, Rechnung 1'000 → CHF 370.
4. **Apertus formuliert** mit allen Quellenabschnitten, nummeriert. Jede Aussage trägt eine Marke wie `[E01]`.
5. **Prüfungen**: mindestens eine gültige Quellen-ID; **Zahlenwächter** (keine Zahl, die nicht in Quelle, Rechnung oder Frage steht); berechnete Beträge müssen exakt drin sein. Ein Korrekturversuch, danach Rückfall: Rechenweg aus dem Code oder `uebergabe` mit Kontaktweg.
6. **Dialekt** (optional, nur Deutsch): Zuerst schaut `dialekt_saetze.py` in `dialekt_saetze.json` nach. Stehen alle Sätze der Antwort dort und sind sie für den Dialekt geprüft (`geprueft`), kommt die Fassung ohne Modellaufruf von dort, mit den Beträgen aus der Antwort. Das betrifft die Rechenantworten. Geprüft am 5.12.2026: Basel von Andrea, Zürich von Sheyla. Bern steht in der Datei, ist aber nicht freigegeben, bis Josip es gegengelesen hat (`docs/stand.md`). Sonst übernimmt `dialekt.py`: Apertus schreibt um, mit wenigen typischen Formen pro Dialekt (`MERKMALE`, nicht von Muttersprachlern, zu prüfen). Der Prompt gibt sie nur als Schreibhilfe für Wörter vor, die im Text schon stehen; neu einfügen darf das Modell sie nicht. Der Code prüft, dass alle Zahlen, die Fachbegriffe (Franchise, Selbstbehalt, Prämie, Grundversicherung, Kundenservice) und die Quellenmarken erhalten sind und die Länge zwischen dem 0,5- und 1,8-Fachen liegt. Zusätzlich müssen die Namen aus `EIGENNAMEN` (Stellen, Dienste, Produkte und Erlasse aus dem Korpus, z.B. Priminfo, CSS, KVG), die im Ausgangstext stehen, gleich oft vorkommen und die Zahl der Sätze gleich sein. Schlägt eine Prüfung fehl, bleibt Hochdeutsch. Nicht geprüft wird weiterhin: Ein Name, den die Fassung neu dazuschreibt, fällt nicht auf. Ein Satz, der durch einen anderen ersetzt ist, fällt bei gleicher Satzzahl nicht auf; den Sinn prüft der Code nicht. Auch die feste Übergabe-Antwort der harten Regeln bekommt eine Dialektfassung; dabei geht nur der feste Antworttext ans Modell, nie der Text des Kunden. Die Notfall-Antwort bleibt ohne Modellaufruf auf Hochdeutsch.

Kontakttexte und Telefonnummern kommen aus dem Korpus (`K..`-Abschnitte), nie aus dem Code. Bis `src/knowledge/quellen.de.json` existiert, gilt `platzhalter_quellen.de.json`.

## Ausprobieren

```bash
cp .env.example .env            # LLM_NAME, LLM_BASE_URL, LLM_API_KEY eintragen
cd src
python -m core --testfaelle     # die 10 bekannten Fälle
python -m core                  # Gespräch im Terminal
python -m unittest core.test_core -v
```

Nur Standardbibliothek, keine Installation nötig.
