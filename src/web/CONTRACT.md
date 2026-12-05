# Plattformneutraler Voice-Vertrag — Web & Flutter

Dieser Vertrag beschreibt die Gesprächsdaten so, dass die React-Webapp
(`src/web`) und eine spätere Flutter-Mobile-App **dieselbe Backend-Logik**
nutzen, ohne Gesprächslogik zu duplizieren. Verbindlich für die Fachlogik
bleibt [`src/contracts.py`](../contracts.py) (`antwort | rueckfrage |
keine_empfehlung | uebergabe | medizin`); dieses Dokument ist der additive
Transportvorschlag der Voice-Schicht (siehe auch
[`src/voice/INTEGRATION.md`](../voice/INTEGRATION.md)). Es werden **keine
bestehenden Endpunkte behauptet**: Der WebSocket-Transport unten ist der
lokale Entwicklungsadapter in `src/voice`; die endgültige Team-API in
`src/api` kann ihn übernehmen oder der Client-Adapter wird angepasst.

Keine API-Schlüssel oder Secrets gehören in irgendeinen Client (Browser
oder Flutter). Clients sprechen ausschliesslich mit dem eigenen Backend.

## 1. Zustände (identisch in Web und Flutter)

| Zustand | Bedeutung | UI |
| --- | --- | --- |
| `idle` (Bereit) | kein aktives Gespräch | CSS-Bot ruhig, Mund = Lächeln |
| `connecting` | Verbindung wird aufgebaut | Hinweis |
| `permission` | Mikrofonfreigabe läuft | Hinweis |
| `listening` (Ich höre zu) | Aufnahme aktiv, Pegel live | Bot folgt Mikrofonpegel |
| `thinking` (Ich denke nach) | Backend verarbeitet | Bot fokussiert |
| `speaking` (Ich spreche) | Audioausgabe läuft tatsächlich | Display-Mund folgt Wiedergabepegel |
| `interrupted` | Antwort wurde unterbrochen | ruhiger Übergang |
| `error` | Fehler, Gespräch pausiert | Fehlertext, Neustart möglich |

`speaking` darf erst mit tatsächlicher Wiedergabe beginnen, nie allein durch
ein serverseitiges `assistant.status`-Event.

## 2. Sprachen

Zentrale, geordnete Liste in `app/contracts.ts` (`languages`); Flutter bildet
sie als Konstante in Dart nach. Reihenfolge ist verbindlich:

| Code | Anzeige | Hinweis |
| --- | --- | --- |
| `de` | Hochdeutsch | erste vollständige Version |
| `de-CH` | Schweizerdeutsch | wird **nicht** automatisch erkannt; ohne Wahl Antwort auf Hochdeutsch. Über «Dialekt der Antwort» wählbar: Dialektfassung von Apertus umgeschrieben, nicht von Muttersprachlern geprüft |
| `it` | Italiano | vorbereitet |
| `fr` | Français | vorbereitet |

Zusätzlich gibt es den Erkennungsmodus `auto`: Die Antwortsprache folgt nur
einer vom Backend gemeldeten Sprache (`transcript.*.language` mit `de|fr|it`
aus `src/contracts.py`). Kein Client darf behaupten, Schweizerdeutsch werde
automatisch erkannt, solange das Backend das nicht liefert. Ausgewählte und
erkannte Sprache werden in der UI sichtbar getrennt gezeigt.

## 3. Events (JSON, plattformneutral)

Jedes Server-Event läuft in der Hülle `{ "id": <steigend>, "turn": <Turn>,
"event": { … } }`. Clients ignorieren doppelte `id`s und Events veralteter
Turns. Client-Steuerereignisse sind JSON, Audioframes binär (Web:
MediaRecorder-Containerteile à 250 ms; Flutter: äquivalente Containerteile
des Plattform-Rekorders — nie einzeln dekodieren).

Client → Server:

```json
{"type":"conversation.start","language":"de"}
{"type":"audio.start","turn":1,"mimeType":"audio/webm;codecs=opus"}
{"type":"audio.end","turn":1}
{"type":"assistant.interrupt","turn":2}
{"type":"text.query","turn":3,"text":"Was ist der Unterschied zwischen Franchise und Selbstbehalt?"}
```

`audio.start` nimmt optional `"speak":true` (Antwort vorlesen) und, zusammen mit
`dialect`, `"dialectVoice":true`: Dann spricht eine lokale Dialektstimme die
Dialektfassung, sofern der Server für diesen Dialekt eine hat
(`capabilities.dialectVoices`, z.B. `["bs"]`). Sonst liest die hochdeutsche Stimme.

`text.query` ist die getippte Frage (max. 1000 Zeichen): eigener Turn, keine
Spracherkennung, sonst gleicher Ablauf wie nach `audio.end`. Nur senden, wenn
`conversation.ready` `capabilities.text = true` meldet; ältere Server kennen
das Ereignis nicht.

`audio.start` und `text.query` nehmen optional `"dialect":"vs"` (zwei
Kleinbuchstaben: `bs`, `zh`, `ag`, `be`, `lu`, `sg`, `gr`, `vs`). Fehlt das
Feld oder ist es `null`, kommt nur Hochdeutsch. Mit Dialekt trägt
`assistant.text` zusätzlich `"dialectText":"…","dialect":"vs"`, sofern eine
Dialektfassung entstanden ist, dazu `"dialectSource":"reviewed"` (feste, von
Muttersprachlern geprüfte Sätze) oder `"apertus"` (von Apertus umgeschrieben);
`text` bleibt Hochdeutsch, die Sprachausgabe auch, ausser mit `dialectVoice`. Der Dialekt ist gewählt, nie erkannt.

Rechenantworten tragen in `assistant.text` zusätzlich `calculation` (CHF):
`bill`, `deductible`, `deductibleBefore`, `fromDeductible`, `coPay`, `youPay`,
`insurerPays`, `deductibleLeft`, `coPayLeft`, `coPayCap` (700, Kinder 350),
`capReached`. Die Oberfläche zeigt daraus die Karte «Rechenweg». Gerechnet hat
der Code in `core/rechnung.py`, nicht das Modell.

Server → Client (`event.type`):

```json
{"type":"conversation.ready","capabilities":{"mock":false,"asr":true,"tts":true,"streaming":false}}
{"type":"transcript.partial","text":"…","language":"de"}
{"type":"transcript.final","text":"…","language":"de"}
{"type":"assistant.status","status":"thinking"}
{"type":"assistant.text","text":"…","behavior":"antwort","sources":[{"label":"…","url":"https://…"}],"contacts":[{"label":"…","url":"https://…","detail":"…"}]}
{"type":"assistant.audio","base64":"UklGR…","format":"audio/wav"}
{"type":"assistant.interrupted"}
{"type":"turn.complete"}
{"type":"conversation.error","message":"…"}
```

Regeln: `behavior` ist eines der fünf Werte aus `src/contracts.py`.
`sources`/`contacts` kommen nur vom Backend; fehlende Quellen werden als
fehlend angezeigt, nie erfunden. Links nur `http:`, `https:`, `tel:`.
`assistant.audio` ist im WebSocket Base64; die UI-Schicht erhält `Blob |
ArrayBuffer`. Unterbrechen invalidiert den laufenden Turn serverseitig.

TypeScript-Referenz: `app/contracts.ts` (`VoiceEvent`, `VoiceAdapter`).
Die Web-spezifischen Teile (Mikrofon, WebAudio, MediaRecorder) liegen nur in
`app/audio.ts` und `app/adapters.ts`; `app/useConversation.ts` ist reine
Sitzungslogik über dem `VoiceAdapter`-Vertrag.

## 4. Dart-Nachbildung (Skizze)

```dart
enum VoicePhase { idle, connecting, permission, listening, thinking, speaking, interrupted, error }

class Source { final String label; final String? url; const Source(this.label, this.url); }
class Contact { final String label; final String? url; final String? detail; const Contact(this.label, this.url, this.detail); }

sealed class VoiceEvent {}
class ConversationReady extends VoiceEvent { final Map<String, bool> capabilities; ConversationReady(this.capabilities); }
class Transcript extends VoiceEvent { final String text; final String? language; final bool isFinal; Transcript(this.text, this.language, this.isFinal); }
class AssistantText extends VoiceEvent { final String text; final String? behavior; final List<Source> sources; final List<Contact> contacts; AssistantText(this.text, this.behavior, this.sources, this.contacts); }
class AssistantAudio extends VoiceEvent { final List<int> bytes; final String format; AssistantAudio(this.bytes, this.format); }
class TurnComplete extends VoiceEvent {}
class ConversationError extends VoiceEvent { final String message; ConversationError(this.message); }

abstract class VoiceAdapter {
  Future<void> startConversation(String language);
  void startListening(String mimeType);
  Future<void> sendAudioChunk(List<int> chunk);
  void stopListening();
  void interruptAssistant();
  void closeConversation();
  Stream<VoiceEvent> get events;
}
```

Flutter implementiert Aufnahme/Wiedergabe mit Plattformmitteln
(z. B. `record`, `just_audio`), spricht aber denselben WebSocket-Vertrag
und dieselbe Zustandsmaschine. Der CSS-Bot ist dort eine eigene
Darstellung über denselben Zuständen und Pegelwerten (`0.0–1.0`):
Der Mund ist ein Display-Element (Pixel, keine Geometrie-Verformung;
im Web `app/displayMouth.ts`, keine Morph Targets), inkl. statischer
Darstellung bei reduzierter Bewegung.

## 5. Entwicklungs-Mock

`MockAdapter` (Web) nimmt echt auf, verwirft die Bytes nach dem Zählen,
erkennt keine Sprache und spielt eine vorbereitete lokale Demo-Audiodatei
ab. Er ist in der UI dauerhaft als «UI-Mock» gekennzeichnet. Flutter kann
denselben Mock serverseitig über `capabilities.mock = true` erhalten.

## Apertus-Auslastung (`GET /voice/apertus`)

Nur mit `--core`. Antwort: `{"available": true, "fenster_s": 300, "stufe": "normal|langsam|überlastet|unbekannt", "modelle": {"8B"|"70B"|"hört mit": {"anfragen", "fehler", "median_s", "tokens_pro_s", "stufe", "letzte": [{"alter_s", "s", "ok"}]}}}`.
Gemessen werden die echten Anfragen von `core.llm.chat`: Modell, Dauer, Tokens und Ergebnis, ohne Inhalte. Fehlen frische Werte (älter als 60 s), schickt der Server höchstens eine kleine Messanfrage pro Modell und Minute, und zwar nur bei `GET /voice/apertus?probe=1` und nie, solange ein Gespräch verarbeitet wird. Der Client sendet `?probe=1` nur, solange das Panel offen ist und `document.visibilityState === 'visible'`; sonst liest er nur. Die Schlüssel `8B`, `70B` und `hört mit` sind fest (`hört mit` = Audio-Mithören, zählt nicht für die Gesamtstufe); Messanfragen sind mit `art=probe` markiert und erscheinen in `letzte` wie echte. Eine Stufe «überlastet» durch Fehler gibt es erst ab 3 Anfragen im Fenster. Ohne Core: `{"available": false}`; die Oberfläche blendet die Anzeige dann aus.
