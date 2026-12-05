# Implementierungsbericht: Dialekt-Lexikon

Stand: 5. Dezember 2026. Branch `feat/dialect-lexicon`.

## Implementierung und Quellen

Die Skripte `import_idiotikon.py`, `import_sprachatlas.py`, `build_dialect_lexicon.py`, `validate_dialect_lexicon.py`, `dialect_retriever.py` und `dialect_common.py` liegen unter `scripts/`. OpenAPI-Dateien liegen unter `metadata/api_specifications/`. Raw-JSON, regionale JSONL und `lexicon.sqlite` liegen lokal unter `datasets/dialect_lexicon/` und sind wegen ihrer Grösse gitignoriert. Checksummen und Dateilisten stehen in den beiden Import-Metadaten.

- [Idiotikon-Dokumentation](https://digital.idiotikon.ch/api/docs/) / [OpenAPI](https://digital.idiotikon.ch/static/api/openapi.yaml): `GET /api/lemmata?query=&limit=&offset=`, `GET /api/lemmata/{id}`, `GET /api/lemmata/{id}/meanings`, `GET /api/meanings/{id}`; ältere Listen-Endpunkte sind deprecated. Die Liste meldete `count=162031`; `next` enthielt eine interne Hostadresse. Pagination erfolgt daher über `offset`. Keine API-Authentifizierung und kein numerisches Rate-Limit dokumentiert. Reale Lemma-Antwort: `lemmaID`, `lemmaText`, `lemmaSimple`, `vol`, `col`, `url`; Bedeutungen: `semID`, `semDescription`.
- [SDS-Dokumentation](https://api.sprachatlas.ch/static/api/docs/index.html) / [OpenAPI](https://api.sprachatlas.ch/static/api/docs/openapi.yaml): `GET /public-api/maps`, `/maps/{id}`, `/maps/{id}/symbols`, `/maps/{id}/matches`, `/places`, `/idlinks/{lem_id}`. Für die genutzten Listen sind keine Pagination-Parameter angegeben; reale Antworten sind Arrays. Die Spezifikation erlaubt anonymen Zugriff (`{}` in Security-Alternativen); die Probeaufrufe funktionierten ohne Login. Kein numerisches Rate-Limit dokumentiert. Antworten enthalten Karten-IDs, Symbol-Labels, SDS-Ortscodes, Kantone und Koordinaten.

Beide OpenAPI-Dokumente deklarieren [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Download, lokale Speicherung und kommerzielle Weiterverwendung sind bei Attribution und Share-Alike grundsätzlich möglich. Ob daraus trainierte Modellgewichte abgeleitet und unter welchen Bedingungen verteilt werden dürfen, ist hier nicht geklärt; SFT-Export und Fine-Tuning sind deaktiviert. SDS-Attribution: Sprachatlas der deutschen Schweiz, digitalisiert vom Schweizerischen Idiotikon. Idiotikon-Attribution: Schweizerisches Idiotikon, Band/Spalte, soweit vorhanden.

## Import und Validierung

- Idiotikon: 162031 von 162031 Lemmata auf 163 Seiten. Bedeutungen wurden nur für das Beispiel „Rechnung“ (Lemma 175393) probeweise abgerufen; kein vollständiger Bedeutungsimport. Die Lemmata enthalten keine belastbare Ortszuordnung und wurden deshalb nicht in regionale Dateien eingeordnet.
- SDS: 1400 von 1400 Karten; 2802 Raw-Dateien einschliesslich Kartenliste und Ortsliste. 596616 geografisch verknüpfte Kartenbeobachtungen. Regionale Zahlen: aargau 92794, basel 39540, bern 180223, innerschweiz 129278, wallis 55007, zuerich 99774. Historische SDS-Kantonscodes `BA`, `WS`, `UW` bleiben in den Einträgen erhalten und werden Basel, Wallis, Innerschweiz zugeordnet.
- Duplizierte IDs: 0; fehlendes `lemma_de`: 596616; fehlende Koordinaten: 0. Die Kartenlegenden können Lautmerkmale, Sammelkategorien oder historische Formen statt verwendbarer Wörter sein. Deshalb sind alle `human_verified=false`, `modern_usage_verified=false`, `validation_status=historical_unverified`; fehlende Angaben bleiben `null`.

## Offline-Beispiele

`DialectRetriever.search("Rechnung", "basel", 1)` liefert `Zi(i)t-ig, Rächn-ig` aus Arboldswil, [SDS-Karte 3893](https://sprachatlas.ch/p/karten/3893). `search("Kind", "wallis", 1)` liefert einen historischen Legendentext für Staldenried, [SDS-Karte 3277](https://sprachatlas.ch/p/karten/3277). Diese Treffer sind Recherchebelege, keine freigegebenen Kundentexte. `prompt_context(results)` stellt Quelle, Ort und Warnstatus bereit und verbietet fachliche Änderungen. Bei fehlender oder ungeprüfter regionaler Abdeckung bleibt die hochdeutsche Antwort bzw. eine manuelle Dialektwahl erforderlich.

## Integration und Grenzen

Aufruf: `sys.path.insert(0, "scripts"); from dialect_retriever import DialectRetriever; retriever = DialectRetriever(); results = retriever.search(antwort_text, region="wallis"); context = retriever.prompt_context(results)`. Dieser Kontext darf erst nach einer fachlich korrekten Antwort genutzt werden. Zahlen, Beträge, Quellen und Datenschutzprüfung müssen danach unabhängig validiert werden. `src/core` wurde wegen Team-Zuständigkeit und der fehlenden modernen Sprachvalidierung nicht geändert; es gibt keine automatische Aktivierung im Voicebot.

SDS `symbol.label` ist nicht automatisch eine Dialektübersetzung. Idiotikon hat ohne zusätzliche Provenienz keine regionale Granularität. Fine-Tuning-Export, automatische SFT-Dialoge und neue Trainingsläufe wurden nicht erstellt. Der Clariden-Zugriff `ssh clariden` scheiterte an `Permission denied (publickey)`; Job 4112191 wurde nicht berührt. Nach autorisiertem Zugriff: `ssh clariden`, dann `cd "$SCRATCH/css-apertus" && git fetch origin feat/dialect-lexicon && git switch feat/dialect-lexicon`; anschließend die Importbefehle aus `README.md` dort ausführen. Kein GPU-Job nötig.

Tests: neue Skripttests 2/2; bestehende Projekttests mit `src/voice/.venv/bin/python`: 217/217. Der System-Python-Lauf scheiterte an fehlendem `aiohttp`, nicht an den neuen Skripten. Offen: menschliche und heutige regionale Validierung, Prüfung der SFT-Rechte und abgestimmte Integration in `src/core`.
