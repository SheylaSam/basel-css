# CSS Voice – Flutter-App

Mobile App (Android/iOS) für den Voicebot **CSS Voice**. Sie spricht über
dieselbe WebSocket-Schnittstelle mit demselben Python-Sprachserver wie die
Webapp (`src/web`), öffnet aber eine **eigene Sitzung** mit eigenem
Gesprächsverlauf (Verlauf nur im Arbeitsspeicher, keine Persistenz, keine
API-Schlüssel im Client, keine direkten externen KI-/Speech-Aufrufe).

Vertrag: `src/web/CONTRACT.md`, `src/voice/INTEGRATION.md`. Die App bildet
`src/web/app/contracts.ts`, `adapters.ts` (WebSocketAdapter) und
`useConversation.ts` in Dart nach; fachliche Regeln bleiben in `src/core`.

## Architektur (`lib/`)

| Bereich | Datei(en) | Zweck |
| --- | --- | --- |
| Produkt-/Sprach-/Verbindungskonfiguration | `config/app_config.dart`, `config/backend_config.dart` | Produktname «CSS Voice» zentral; Sprachen in fixer Reihenfolge (Hochdeutsch, Schweizerdeutsch, Italienisch, Französisch) plus `auto`; Dialekte wie `src/core`; `BACKEND_URL` per `--dart-define`, daraus HTTP-/WS-URLs |
| Modelle | `models/voice_models.dart` | Defensive Dart-Nachbildung der Hülle `{id, turn, event}` und aller Events (`transcript.*`, `assistant.*`, `conversation.error` mit `recoverable`, Quellen, Kontakte, Rechenweg) |
| Transport | `services/voice_socket_service.dart` | Plattformneutraler WebSocket-Service: monoton steigende Turns, doppelte/verspätete Events ignoriert, 12-s-Verbindungs- und 120-s-Turn-Timeout, kein stiller Reconnect |
| Aufnahme | `services/audio_recorder_service.dart` | Mikrofon (AAC im MP4-Container, .m4a, vom Server-PyAV-Decoder lesbar), Pegel, 60-s-Limit, Temp-Datei wird nach dem Senden gelöscht |
| Wiedergabe | `services/audio_player_service.dart` | Base64-WAV des Servers abspielen; Pegel aus den echten PCM-Samples (RMS-Hüllkurve); Temp-Datei wird nach Wiedergabe/Unterbrechung gelöscht |
| Gesprächszustand | `state/conversation_controller.dart` | Phasen idle/connecting/permission/listening/thinking/speaking/interrupted/error; «speaking» erst bei tatsächlicher Wiedergabe; Unterbrechung stoppt sofort und invalidiert den Turn |
| Ansichten/Widgets | `screens/home_screen.dart`, `widgets/cloud_assistant_avatar.dart`, `widgets/voice_cloud.dart`, `widgets/turn_card.dart` | Bühne wie die Webapp (Kopfzeile, weisse Bühnen-Karte mit Serif-Titel, Mikrofonbutton und Einstellungen in der Karte, darunter Verlaufskarte; Seite scrollt mobil wie im Web). Avatar: dasselbe GLB wie die Webapp (`assets/models/CloudAssistant_talking.web.glb`, byte-identische Kopie von `src/web/public/models/`) per `model_viewer_plus` im WKWebView, feste Front-Kamera (fov 34°), Schwebe-/Atembewegung und Display-Mund-Overlay (Cyan, Öffnung = Wiedergabepegel × 1.9); Meshopt-Decoder reist lokal als `assets/js/meshopt_decoder.js` mit (ohne ihn bleibt model-viewer leer). Bei Ladefehler/Test ohne WebView: prozedurale Sprachwolke (`voice_cloud.dart`) als Rückfall. Gesprächsverlauf mit Quellen/Kontakten/Rechenweg, Texteingabe in der Verlaufskarte |

Aufnahme läuft im Sprechknopf-Modus: Der Server puffert die Frames und
transkribiert erst nach `audio.end`. Vorlesen ist wie in der Webapp
standardmässig **aus** («Antwort vorlesen»-Schalter).

## Pakete und Lizenzen

| Paket | Zweck | Lizenz |
| --- | --- | --- |
| `web_socket_channel` | WebSocket-Transport | BSD-3-Clause |
| `record` | Mikrofonaufnahme Android/iOS | MIT |
| `just_audio` | Audiowiedergabe | MIT |
| `path_provider` | Temporäres Verzeichnis | BSD-3-Clause |
| `url_launcher` | Quellen-/Kontaktlinks (https/tel) | BSD-3-Clause |
| `model_viewer_plus` 1.9.3 | 3D-Avatar (GLB per model-viewer im WebView); 1.9.3 = letzte Version für Dart 3.9/Flutter 3.35 | MIT |

## Start

### 1. Gemeinsamer Sprachserver (Webapp + Flutter-App parallel)

Ab Repository-Wurzel. Der Server bedient die Webapp und jede Mobile-App
über je eine eigene WebSocket-Sitzung:

```bash
cp .env.example .env   # einmalig, LLM_API_KEY setzen
python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme
# Webapp danach: http://127.0.0.1:8765
```

Nur für Emulator/Gerät zusätzlich Hosts freigeben (Entwicklungsoption,
Standard bleibt Loopback-only, Browser-Origin-Prüfung unverändert):

```bash
# Android-Emulator (Host bleibt Loopback, 10.0.2.2 wird erlaubt):
python3 src/voice/run.py --core core:answer --allow-host 10.0.2.2

# Physisches Gerät im LAN (LAN-IP des Rechners eintragen):
python3 src/voice/run.py --core core:answer --host 0.0.0.0 --allow-host 192.168.1.20
```

> **Achtung, nur für lokale Tests im eigenen WLAN.** Mit `--host 0.0.0.0` kann jedes
> Gerät, das den Rechner im Netz erreicht, `/voice/ws` nutzen (Aufnahmen schicken,
> Apertus-Aufrufe auslösen). `--allow-host` prüft nur den Host-Header und ist **keine
> Zugriffskontrolle**; der Server loggt beim Start eine Warnung. Nie in öffentlichen
> oder fremden Netzen verwenden. Für die Demo wird diese Option nicht genutzt.

### 2. iOS-Simulator (Hostrechner über Loopback)

```bash
cd src/mobile
flutter run --dart-define=BACKEND_URL=http://127.0.0.1:8765
```

### 3. Android-Emulator (Host über 10.0.2.2)

Server mit `--allow-host 10.0.2.2` starten (siehe oben), dann:

```bash
cd src/mobile
flutter run --dart-define=BACKEND_URL=http://10.0.2.2:8765
```

### 4. Physisches Gerät im lokalen Netzwerk

Server mit `--host 0.0.0.0 --allow-host <LAN-IP>` starten, dann:

```bash
cd src/mobile
flutter run --dart-define=BACKEND_URL=http://<LAN-IP>:8765
```

- Android: Für die LAN-IP zusätzlich einen Eintrag in
  `android/app/src/main/res/xml/network_security_config.xml` ergänzen
  (Klartext ist sonst nur für 127.0.0.1/localhost/10.0.2.2 erlaubt).
- iOS fragt beim ersten Start Mikrofon- und Lokales-Netzwerk-Zugriff an.
- Entfernte Server immer über HTTPS/WSS (`https://…` ergibt automatisch
  `wss://…`), nie über Klartext ausserhalb der Entwicklungsumgebung.
- Diese Entwicklungsoption hat keine Authentifizierung: Server nie direkt
  ins Internet exponieren.

## Prüfung

```bash
cd src/mobile
flutter pub get
dart format lib test
flutter analyze
flutter test
flutter build apk --debug
flutter build ios --simulator --no-codesign
```
