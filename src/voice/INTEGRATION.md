# Transportvorschlag Stimme ↔ Core ↔ UI

Dieser **neu implementierte lokale Entwicklungsadapter** ist ein Vorschlag
für die spätere Übernahme in `src/api`. Er ersetzt keine bereits vorhandene
Team-API. Die bestehenden Python-Typen in `src/contracts.py` wurden nicht geändert.

## Vorhandene Verträge verwenden

Der Sprachserver verwendet den gemeinsamen Quellenloader `knowledge.lade_quellen` für Deutsch, Französisch und Italienisch. Sobald Andrea `core.answer` bereitstellt, startet die vollständige Integration mit

```sh
python3 src/voice/run.py --core core:answer
```

Mit `--sources modul:funktion` lässt sich der Loader für Integrationstests ersetzen. `--core` ist alternativ zu `--demo`. Die Brücke ruft auf:

```python
answer(text, verlauf, sprache=bevorzugte_sprache, dialekt=gewaehlter_dialekt)
lade_quellen(sprache)
```

`de-CH` wird zu `de`; kein Dialekt wird automatisch erkannt. `dialekt` ist der
pro Frage gewählte Code (`bs zh ag be lu sg gr vs`) oder `None` und geht nur bei
deutscher Antwortsprache an Core, sonst `None`. Liefert Core `text_dialekt`,
schickt die Brücke es zusätzlich als `dialectText`; Verlauf und Sprachausgabe
bleiben Hochdeutsch (`text`). Die erkannte ASR-Sprache und gewählte
Antwortsprache bleiben getrennt. Mit `language=auto` (Standard) folgt die Antwortsprache
der ASR-Erkennung (`de`, `fr`, `it`); andere Werte sind eine ausdrückliche
Sprachpräferenz. Quellen-IDs werden gegen den Loader zu
Titel/URL aufgelöst. Unbekannte IDs erscheinen als Text ohne Link.
Kontakte werden ausschliesslich aus referenzierten Korpusabschnitten mit
`typ=kontakt` angezeigt. Fachliche Regeln, Quellenpflicht, Zahlenprüfung und
Empfehlungsgrenzen bleiben vollständig in Core.

## `GET /voice/health`

Liefert `{"mock":false,"asr":true,"tts":true}`. Die UI fragt das beim Laden ab
und startet direkt im Modus «Lokaler Sprachserver», wenn `mock` `false` ist,
der Server also mit `--core` läuft. Ein Neuladen während der Demo fällt so nicht
auf den UI-Mock zurück. Eine Auswahl von Hand hat Vorrang.

## WebSocket `/voice/ws`

Die UI verbindet ausschliesslich zum eigenen Origin (`ws` lokal, `wss` unter
HTTPS). Die 250-ms-MediaRecorder-Segmente sind **Teile eines Containers** und
dürfen nicht einzeln als selbständige Dateien dekodiert werden. Der vorhandene
Server puffert sie begrenzt im RAM und transkribiert erst nach `audio.end`.
`streaming=false` bedeutet: kein Live-ASR oder Vollduplex. Das Frontend ist
bereits auf `transcript.partial` vorbereitet.

Client → Server, JSON-Steuerereignisse und binäre Audioframes:

```json
{"type":"conversation.start","language":"de"}
{"type":"audio.start","turn":1,"mimeType":"audio/webm;codecs=opus","speak":false,"dialect":"vs"}
```

`dialect` ist optional: fehlt es oder ist es `null`, antwortet Core auf
Hochdeutsch. Sonst muss es ein Code aus zwei Kleinbuchstaben sein, sonst kommt
«Ungültiges Sprachereignis.» und die Aufnahme startet nicht.

`speak` steuert pro Zug, ob der Server die Antwort mit Piper vorliest. Fehlt
das Feld, gilt `false`: Verlangt sind Antworten als Text, Vorlesen ist ein
freiwilliges Stretch Goal (#32). Die UI hat dafür den Schalter «Antwort
vorlesen», standardmässig aus.

Danach mehrere binäre Containersegmente, schliesslich:

```json
{"type":"audio.end","turn":1}
{"type":"assistant.interrupt","turn":2}
```

Getippte Fragen (Texteingabe im Portal) kommen ohne Audio:

```json
{"type":"text.query","turn":3,"text":"Was zahle ich bei dieser Abrechnung selbst?","dialect":"be"}
```

`dialect` gilt hier genauso wie bei `audio.start`; ein ungültiger Wert ergibt
`conversation.error`, und die Frage wird nicht verarbeitet. Ebenso optional wie
bei `audio.start`: `"speak": true` liest die Antwort vor, `"dialectVoice": true`
spricht die geprüfte Dialektfassung mit der Dialektstimme (nur zusammen mit
`speak`).

Der Server überspringt dann die Spracherkennung, sendet `transcript.final` mit
dem Text und antwortet wie nach `audio.end`. Leerer Text oder mehr als 1000
Zeichen ergibt `conversation.error`. Unterstützung meldet er mit
`capabilities.text = true`.

`turn` steigt streng monoton; Unterbrechung invalidiert den vorherigen Turn.
`audio.start` beginnt ebenfalls einen neuen Turn. Doppelte/stale Steuerereignisse
werden ignoriert. Ein Verbindungsende verwirft den Sitzungsverlauf.

Server → Client nutzt für jedes Event diese Hülle:

```json
{"id":1,"turn":0,"event":{"type":"conversation.ready","capabilities":{"mock":true,"asr":true,"tts":true,"streaming":false}}}
```

`id` steigt pro Verbindung; die UI ignoriert Wiederholungen und verspätete Turns.
Anschliessend `transcript.final` (optional künftig `.partial`),
`assistant.status`, `assistant.text`, `assistant.audio`, `turn.complete` oder
`conversation.error` entsprechend `src/web/app/contracts.ts`.

```json
{"id":4,"turn":1,"event":{"type":"assistant.text","text":"Vom Core gelieferte Antwort","behavior":"rueckfrage","sources":[{"label":"Vom Quellenloader gelieferter Titel","url":"https://example.org/quelle"}],"contacts":[]}}
{"id":5,"turn":1,"event":{"type":"assistant.audio","base64":"UklGR...","format":"audio/wav"}}
{"id":6,"turn":1,"event":{"type":"turn.complete"}}
```

War ein Dialekt gewählt und liefert Core eine Fassung, trägt `assistant.text`
zusätzlich `"dialectText":"…","dialect":"vs"`; `text` bleibt Hochdeutsch.

Audio wird im Transport als Base64-WAV übermittelt und im Client in einen Blob
übersetzt. Die UI-Schnittstelle bekommt `Blob | ArrayBuffer`. Dies ist bewusst
ein einfacher erster Transport; für längere Antworten sind binäre Ausgabeframes
oder echte Audiosegmente der nächste Ausbau. Der Player kann mehrere vollständige
Audio-Blobs nacheinander wiedergeben. `assistant.status=speaking` allein startet
keine Sprech-Anzeige: diese folgt tatsächlicher Wiedergabe.

## HTTP `/voice/transcribe`

POST mit der Audiodatei als rohem Body; Antwort ist das bestehende
`Transkript` (`text`, `sprache`). Wird vom Audio-Labor benutzt, ohne Core-Aufruf.
Keine Dateien werden abgelegt. Maximal 15 MB pro Datei; Fehler als
`{"error":"verständlicher Hinweis"}` mit 4xx/503.

## Abbruch, Datenschutz und Grenzen

- Mikrofon wird ausschliesslich nach Nutzeraktion angefragt. Aufnahme endet nach
  60 Sekunden. Serverlimits: 15 MB Audio, 65 Sekunden laufende Aufnahme, acht
  Verbindungen, höchstens zwei noch laufende Modellaufträge. Ein Zug wartet
  insgesamt höchstens 45 Sekunden auf freie Plätze (über Erkennung, Core,
  Quellen und Sprachausgabe zusammen), dann kommt «ausgelastet». Der Server
  pingt alle 20 Sekunden; antwortet der Browser nicht mehr, schliesst er die
  Verbindung. Nach 10 Minuten ohne Nutzerereignis und ohne laufenden Zug
  schliesst der Server die Sitzung mit Code 4000; Pongs zählen dabei nicht.
  Kein stiller Reconnect, kein unerwartetes erneutes Senden einer Aufnahme.
- `conversation.error` trägt `recoverable`. Der Server setzt es bei Fehlern
  eines einzelnen Zugs (z.B. «Keine Sprache erkannt» oder «ausgelastet») auf
  `true`: Verbindung und Verlauf bleiben, die nächste Frage kann direkt folgen.
  Fehlt das Feld, gilt `false` und die UI beendet die Sitzung. Läuft im Client
  die 120-s-Frist ab, unterbricht er den Zug beim Server, bevor er den Fehler
  anzeigt.
- Unterbrechen stoppt lokal sofort und invalidiert die aktuelle Backendantwort.
  Laufende native Modellberechnung kann technisch noch enden; das Ergebnis wird
  nicht mehr gesendet. Modelllocks begrenzen parallele Zugriffe.
- Sitzung ist pro WebSocket isoliert. Maximal 40 Nachrichten im Core-Kontext,
  nur RAM. Keine Datenbank, keine Inhalts- oder HTTP-Zugriffslogs. Keine
  Browserpersistenz. Audio-Object-URLs werden bei Ende/Unterbrechung freigegeben.
- Die Brücke liest selbst keine `.env` und kennt keine LLM-Schlüssel. Erst der
  zuständige serverseitige Core liest seine Konfiguration.
- Die Entwicklungsbrücke bindet an Loopback und prüft Browser-Origin. Für Phönix
  müssen Team-API, HTTPS, Ressourcenlimits und Reverse-Proxy-Konfiguration in der
  endgültigen Laufzeit abgestimmt werden. Browser-Spracherkennung und Browser-
  Cloud-TTS werden nicht verwendet.

## Noch mit dem Team abzustimmen

1. Diesen WS-Vertrag übernehmen oder den UI-Adapter an den finalen `src/api`-
   Transport anpassen; bestehende gemeinsame Verträge bleiben unverändert.
2. Den endgültigen Importpfad für Core bestätigen. Erweiterte
   Kontaktfelder erst nach Abstimmung mit dem Backend verwenden.
3. ASR-/TTS-Modelle vorab auf Phönix bereitstellen. Schweizer Modell in ein
   kompatibles CTranslate2-Format bringen und separat messen.
4. Dialektstimme und italienische/französische Stimmen messen, bevor sie als
   unterstützt gekennzeichnet werden. Automatisches Barge-in erst mit geprüfter
   Echo-Unterdrückung und VAD ergänzen; Sprechknopf bleibt Rückfall.
5. Abhängigkeiten, Lizenzen und Messergebnisse in Sheylas Bericht übernehmen.
