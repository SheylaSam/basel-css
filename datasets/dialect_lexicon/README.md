# Dialekt-Lexikon (lokal)

Öffentliche Datenquellen: [Idiotikon API](https://digital.idiotikon.ch/api/docs/) und [SDS API](https://api.sprachatlas.ch/static/api/docs/index.html). Beide API-Spezifikationen deklarieren CC BY-SA 4.0. Attribution und Share-Alike bei Weitergabe abgeleiteter Datensätze beachten. Fine-Tuning-Export ist mangels geklärter Auswirkungen auf Modellgewichte deaktiviert.

```sh
python3 scripts/import_idiotikon.py --max-pages 1
python3 scripts/import_sprachatlas.py --max-maps 5
python3 scripts/build_dialect_lexicon.py
python3 scripts/dialect_retriever.py
python3 scripts/validate_dialect_lexicon.py
```

Für den vollständigen SDS-Rohimport: `python3 scripts/import_sprachatlas.py --full`. Wiederholte Aufrufe verwenden unveränderte Raw-Caches. Idiotikon: `--page-size 1000 --max-pages 163`; die tatsächliche Seitenzahl ergibt sich aus `count`. `next` enthält einen internen Host und wird bewusst nicht verwendet. Die API-Dokumentationen nennen keine Rate-Limit-Zahl; der Importer wartet mindestens 150 ms zwischen neuen Requests und wiederholt 429/5xx mit Backoff.

SDS-`symbol.label` bezeichnet Kartenlegenden, teils Lautmerkmale statt alltagstauglicher Wörter. Alle Einträge bleiben `historical_unverified`; `human_verified` und `modern_usage_verified` sind false. Idiotikon-Lemmata haben in der API keine verlässliche Ortszuordnung und werden nicht in regionale JSONL-Dateien umgedeutet. Fehlende Felder bleiben null. Die statische, lokale FTS5-Suche ist ein Recherchewerkzeug, kein Freigabesignal für direkte Dialektgenerierung. Keine Kundendaten in die APIs senden.

`DialectRetriever.search(text, region, top_k)` und `prompt_context(results)` liefern Quellen und Warnstatus. Bei fehlenden Treffern auf Hochdeutsch zurückfallen oder Dialektwahl anbieten. Fachliche Versicherungsregeln, Beträge und Fakten bleiben in Core und dürfen durch Dialektformulierung nicht verändert werden. Eine automatische Integration in `src/core` ist wegen dessen Team-Zuständigkeit und der ungeprüften historischen Formen bewusst nicht aktiviert.
