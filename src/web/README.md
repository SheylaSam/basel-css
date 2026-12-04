# Stimme & Oberfläche

Verantwortlich: Josip. React + TypeScript + Vite, ohne Komponentenbibliothek oder
Cloud-Sprachdienste. [Verbindliche Struktur](../../docs/struktur.md).

## Lokal starten

Ab Repository-Wurzel, Node.js >= 22.12 und Python >= 3.11:

```sh
# Ein Befehl: installiert bei Bedarf Pakete, baut das Frontend, lädt offene
# Sprachmodelle und startet die lokale Sprache mit technischer Demo-Antwort.
python3 src/voice/run.py
```

Danach `http://127.0.0.1:8765` öffnen und im Modusfeld **Lokaler Sprachserver**
wählen. Der erste Start lädt Whisper `small` (ca. 460 MB) und Piper Thorsten.
Mikrofon erlauben, Frage sprechen, **Aufnahme senden** klicken. Die Erkennung
ist echt; die Antwort bleibt eine ausdrücklich gekennzeichnete technische Demo,
solange Core und Wissen nicht verbunden sind.

Nur die Oberfläche, ohne Python-Abhängigkeiten oder Modelldownloads:

```sh
python3 src/voice/run.py --ui-only
# http://127.0.0.1:5180
```

Für die Entwicklung startet ein Befehl Sprachserver und Oberfläche zusammen:

```sh
npm run dev            # im Repo-Root oder in src/web
# http://127.0.0.1:5180  ·  Ctrl+C beendet beides
```

- Mit `src/core` antwortet der echte Core (`core:answer`, liest `.env`), sonst
  eine Demo. `VOICE_MODE=demo npm run dev` erzwingt die Demo.
- Läuft auf Port 8765 schon ein Sprachserver, wird er mitbenutzt. Für neuen
  Servercode ihn vorher beenden.
- Fehlt die Python-Umgebung, richtet `run.py --setup-only` sie einmalig ein.
- `ASR_MODEL=medium` wählt ein anderes Whisper-Modell, `VOICE_PORT` einen
  anderen Port.
- Nur die Oberfläche ohne Sprachserver: `npm run dev:web`.

Vite leitet `/voice` einschliesslich WebSocket an den Sprachserver weiter.
`npm --prefix src/web run build` prüft TypeScript und erzeugt `src/web/dist`.
Der Python-Startbefehl liefert den fertigen Build selbst aus.

## Bedienung und Grenzen

- **Sprechknopf-Modus:** Ein Klick startet, der nächste sendet. Audio wird in
  250-ms-Segmenten übertragen; Whisper transkribiert nach dem Senden. Kein
  automatisches Vollduplex oder Live-Transkript mit dem vorhandenen Adapter.
- Beim Antworten oder Verarbeiten stoppt **Unterbrechen & sprechen** die
  Wiedergabe sofort und beginnt eine neue Aufnahme. **Antwort stoppen** beendet
  nur die Antwort. `Alt+M` bedient den Sprechknopf, `Escape` beendet die Sitzung.
- Der Pegel reagiert auf das tatsächliche Mikrofon. Stille wird nach acht
  Sekunden angezeigt; nach 60 Sekunden wird automatisch gesendet.
- Mikrofonablehnung, fehlendes/entferntes Gerät, Offlinezustand, Serverabbruch,
  Überlastung und blockiertes Autoplay haben eigene Hinweise. Nach Autoplay-
  Ablehnung kann Audio bewusst mit einem Button gestartet werden.
- **UI-Mock** nimmt wirklich auf, verwirft die Bytes nach dem Zählen und spielt
  eine vorbereitete lokale Piper-Aufnahme ab. Er erkennt keine Sprache und
  beantwortet keine Versicherungsfragen. Der Modus ist dauerhaft sichtbar.
- Hochdeutsch ist die erste Sprachversion. Schweizerdeutsch ist ungeprüft;
  Antworten bleiben Hochdeutsch. Italienisch/Französisch sind im Vertrag
  vorbereitet, ohne bereits passende Antwortstimmen zu behaupten.
- Quellen, Rückfragen, Verhalten und Kontaktwege kommen ausschliesslich aus
  dem Backend. Fehlende Quellen werden als fehlend angezeigt. Links werden
  auf `http`, `https` und `tel` beschränkt. Es gibt keine erfundenen Nummern.

## Adapter und Integration

`app/contracts.ts` ist ein **additiver Transportvorschlag**; `src/contracts.py`
bleibt unverändert und verbindlich. `app/adapters.ts` trennt `MockAdapter` und
`WebSocketAdapter` von Aufnahme (`audio.ts`), Sitzungssteuerung
(`useConversation.ts`) und Darstellung (`App.tsx`). Backendseitig können später
echte partielle Transkripte und Audiosegmente dieselben Events verwenden.

Details, Nachrichtenformat, Core-Anbindung und offene Punkte stehen in
[src/voice/INTEGRATION.md](../voice/INTEGRATION.md). Die Routen sind hier neu
implementierte lokale Entwicklungsrouten, keine behaupteten bestehenden APIs.

## Audio-Labor und Datenschutz

Im Audio-Labor bis zu zehn der vorhandenen Dateien aus `data/` auswählen.
Der lokale ASR-Adapter verarbeitet sie nacheinander. Ergebnisse werden angezeigt
und nur auf ausdrücklichen Klick als JSON exportiert. Bestehende TXT-/Audio-
Dateien werden nicht überschrieben. Ein CLI-Batchlauf steht im
[Voice-README](../voice/README.md).

Gesprächsaudio und Verlauf bleiben im Arbeitsspeicher, maximal 20 Gesprächszüge
im UI; keine Cookies, LocalStorage, IndexedDB, Datenbank oder Inhaltslogs.
**Verlauf löschen**, Neuladen oder Schliessen entfernt die UI-Daten; Beenden
schliesst Mikrofon, Audio-URLs und Serversitzung. Für bereits gestartete lokale
Modellberechnungen wird ein verspätetes Resultat verworfen. Der Browser erhält
keine API-Schlüssel, lädt keine Repository-`.env` und spricht nur mit dem eigenen
Backend. Die öffentliche WAV-Datei enthält ausschliesslich den festen Demotext.

## Neue Abhängigkeiten für Sheylas Report

| Paket | Rolle | Lizenz |
| --- | --- | --- |
| React, React DOM | Oberfläche | MIT |
| Vite | lokaler Server und Build | MIT |
| TypeScript | statische Prüfung | Apache-2.0 |
| `@types/react`, `@types/react-dom`, `@types/node` | Entwicklungstypen | MIT |

Exakte Versionen und transitive Pakete: `package-lock.json`. Sprachbibliotheken
und Modelle: [Voice-README](../voice/README.md). `technical_report.md` wird gemäss
Aufgabenteilung von Sheyla aktualisiert; hier wurde er nicht geändert.
