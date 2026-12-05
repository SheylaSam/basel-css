# Apertus CSS V2: Integration in den Voicebot

Stand: Sa 5.12.2026, Branch `feat/apertus-v2` (von `main` 5b2c433). Verantwortlich: Josip.
Nicht gepusht, nicht gemergt.

## Kurz

Das feingetunte Modell `JJukic22/Apertus-CSS-8B-V2` ist als **optionaler Baustein** im
Sprachserver eingebunden. Es erkennt den Dialekt, schreibt die gesprochene Frage auf
Hochdeutsch und formuliert die Antwort auf Basel-, Aargauer-, Bern- oder Zürichdeutsch.
Die fachliche Antwort, die Quellen, die Schutzregeln und die Rechnung bleiben im Core.
Jede Ausgabe von V2 wird geprüft, bevor sie zählt. Fehlt V2, läuft der Bot wie bisher
mit Whisper und Hochdeutsch weiter und zeigt das an.

**Offen:** Der Durchlauf gegen das echte Modell auf Clariden. Aus der Entwicklungsumgebung
war kein SSH möglich (`Permission denied (publickey)`; das Zertifikat liegt nur in Josips
Terminal-Sitzung). Alle Tests unten liefen lokal, teils gegen einen gekennzeichneten Mock.

## Architektur

```text
Browser (Mikrofon)
  -> voice.server (Mac, 127.0.0.1:8765)
       Whisper small (lokal)                -> Rohtranskript
       V2 /dialect + /normalize (Clariden)  -> erkannter Dialekt, Hörfassung
       Prüfung core.hoeren.abweichung       -> Hörfassung oder Whisper; bei Betragskonflikt Rückfrage
       core.answer (Regeln, Router, Quellen, Rechner)  -> hochdeutsche Antwort, Rechenweg
       Dialekt: feste geprüfte Sätze des Core, sonst V2 /translate
       Prüfung Zahlen/Fachbegriffe/Namen/Sätze -> Dialektfassung oder Hochdeutsch
  -> Oberfläche: Frage, erkannter Dialekt, Antwort, Rechenweg, Quellen, Modellstatus, Details
```

Clariden dient nur als GPU-Backend: `ssh -J clariden <node>` mit Port-Weiterleitung
auf `127.0.0.1` des Macs. Auf dem Mac liegen keine Modellgewichte.

### Entscheide

| Thema | Entscheid | Grund |
| --- | --- | --- |
| Konfiguration | Startargumente `--apertus-v2 URL`, `--apertus-v2-token-datei`, `--apertus-v2-timeout` statt `APERTUS_*`-Variablen | `docs/struktur.md` Regel 2 erlaubt nur `LLM_NAME`, `LLM_BASE_URL`, `LLM_API_KEY` |
| Transkription | Whisper bleibt, V2 `/transcribe` wird nicht aufgerufen | Keine doppelte Transkription; die Hörfassung `/normalize` ist der eigentliche Gewinn |
| Hörfassung | Gilt nur, wenn `core.hoeren.abweichung` nichts findet | Normalization-WER 42.61 % auf synthetischen Daten: Zahlen und Absichten dürfen nicht kippen |
| Betragskonflikt | Nennen Whisper und V2 verschiedene Zahlen, fragt der Bot nach und rechnet nicht | Auftrag Abschnitt 8; die unsicheren Zahlen gehen nicht in den Verlauf |
| Fachliche Antwort | Core, nicht V2 `/answer` | Schutzregeln, Quellenbindung und Rechner liegen im Core; `/answer` ist im Client vorhanden, aber nicht verdrahtet |
| Dialektwahl | Manuell vor automatisch; «Automatisch» übernimmt nur Basel, Aargau, Bern, Zürich | Dialect Accuracy 76 % auf synthetischen Daten; keine erfundenen Konfidenzwerte |
| Nicht trainierte Dialekte | Wallis, Innerschweiz, St. Gallen, Graubünden laufen wie bisher über den Core und heissen in der Auswahl «nicht trainiert» | Auftrag Abschnitt 9 |
| Dialektfassung | Zuerst feste, geprüfte Sätze; dann V2 `/translate` mit den Prüfregeln aus `core.dialekt` | Beträge dürfen sich nicht ändern; bei Fehler Hochdeutsch |
| Medizin und Notfall | Bleiben Hochdeutsch | Wie im Core |
| Lexikon | Nur Belege in «Technische Details», nie in der Antwort oder im Prompt | Alle Einträge `historical_unverified`; `lexicon.sqlite` ist lokal noch nicht gebaut |
| Ownership | `src/core` und `src/knowledge` nur gelesen und aufgerufen | Zuständigkeiten in `docs/struktur.md` |

## Geänderte und neue Dateien

| Datei | Änderung |
| --- | --- |
| `src/voice/apertus_v2.py` | Neu. Asynchroner Client: Pool, eine Generierung gleichzeitig, Timeouts, ein Retry nur ohne Verbindung, WAV- und Grössenprüfung, Latenz, getypte Ergebnisse, optionaler Bearer-Token (nie in Logs oder `repr`), http nur auf 127.0.0.1 |
| `src/voice/v2_pipeline.py` | Neu. Prüfungen: Audio bleibt lokal bei geschützten Angaben, Betragskonflikt, Rückfragetext, Prüfung der Hörfassung und der Dialektfassung |
| `src/voice/lexikon.py` | Neu. Optionales, nur lesendes FTS-Lookup in `lexicon.sqlite` |
| `src/voice/server.py` | V2 im Gesprächszug, Dialektwahl `auto`, Modellstatus in `/voice/health` und `conversation.ready`, neue Felder in den Ereignissen, Startargumente |
| `src/voice/run.py`, `src/web/scripts/dev.mjs` | Reichen `--apertus-v2` (und Token-Datei, Lexikon) durch |
| `src/voice/test_apertus_v2.py` | Neu. 28 Tests |
| `scripts/clariden_tunnel.sh` | Neu. Tunnel-Hilfsskript |
| `src/web/app/contracts.ts`, `adapters.ts`, `useConversation.ts` | Neue, optionale Felder; Prüfung im Adapter, Ungültiges entfällt |
| `src/web/app/V2Details.tsx` | Neu. Modellstatus, erkannter Dialekt, technische Details |
| `src/web/app/App.tsx`, `DialectAnswer.tsx`, `style.css` | Dialektauswahl mit V2, Status, Hinweise zu Herkunft und Rückfall |
| `.github/workflows/tests.yml` | `voice.test_apertus_v2` im Job «Sprachserver» |
| `src/voice/README.md`, `.env.example` | Start und Grenzen; `.env.example` nur kommentiert, keine neue Variable |

Neue Ereignisfelder (alle optional, ältere Clients ignorieren sie):
`transcript.final`: `whisperText`, `normalizedText`, `questionSource`, `detectedDialect`.
`assistant.text`: `dialectSource: "v2"`, `dialectFallback`, `dialectRequested`, `v2 {status, reason, latency}`,
`latencySeconds`, `lexicon`. `conversation.ready` und `/voice/health`: `apertusV2`, `v2Dialects`.

## Tests und tatsächliche Ergebnisse

| Test | Ergebnis |
| --- | --- |
| `python -m unittest voice.test_apertus_v2 voice.test_server voice.test_asr voice.test_tts` (aus `src/`) | 60 Tests, OK |
| `python -m unittest core.test_core` | 169 Tests, OK (Core unverändert) |
| `npm run build` in `src/web` (TypeScript und Vite) | OK |
| Rechner, Beispiel 1: Franchise 1'000, 600 angerechnet, Rechnung 900 | Franchise 400, Selbstbehalt 50, Kunde 450, Versicherung 450 |
| Rechner, Beispiel 2: Franchise 300, Rechnung 650 | Franchise 300, Selbstbehalt 35, Kunde 335, Versicherung 315 |
| Durchlauf A: echtes Whisper und echter Core, synthetische Piper-Aufnahme, **V2 nicht erreichbar** | Whisper hörte «Franschüsse»; Status `unavailable`; Antwort Hochdeutsch; keine Dialektfassung; Zug sauber beendet |
| Durchlauf B: wie A, **V2 als gekennzeichneter Mock** (feste Antworten) | Hörfassung bestand die Prüfung, Core rechnete 335 / 315, Basler Fassung aus den geprüften Sätzen; Status sprang ohne Neustart auf «verbunden» |
| Oberfläche in Chrome (Fake-Mikrofon mit derselben Aufnahme, Durchlauf B) | Auswahl zeigt vier trainierte und vier «nicht trainierte» Dialekte; erkannter Dialekt, Rechenweg, Quellen und technische Details sichtbar; keine Konsolenfehler |
| **Durchlauf gegen Clariden** | **nicht durchgeführt**, siehe Blocker |

Durchlauf B prüft nur die Verkabelung. Über die Qualität des Modells sagt er nichts aus.

## Blocker

1. **Live-Test gegen Clariden.** Ablauf, sobald der Tunnel steht:
   ```sh
   scripts/clariden_tunnel.sh --check
   scripts/clariden_tunnel.sh
   python3 src/voice/run.py --core core:answer --apertus-v2 http://127.0.0.1:18800
   ```
   Zu prüfen: `/voice/health` zeigt `reachable: true` und den Modellnamen; drei Aufnahmen
   aus `data/` (Basel, Bern, Zürich) mit «Automatisch erkennen»; Latenzen aus «Technische Details».
2. **Antwortformat von `/dialect` und `/model`** ist nur aus dem Auftrag bekannt
   (`{text, latency_seconds, generated_tokens, hit_token_limit}`). Der Client erwartet im
   Feld `text` genau eines der Labels `de`, `basel`, `aargau`, `bern`, `zuerich`; alles
   andere gilt als «nicht erkannt». Weicht der Server ab, im Live-Test anpassen.
3. **Port und Bindung des Servers im Job.** Das Skript nimmt Port 8000 auf dem Node an
   (`--remote-port`). Lauscht der Dienst nur auf `127.0.0.1` des Nodes und ist SSH zum
   Node nicht erlaubt, bricht das Skript mit einer Erklärung ab. Den Job ändert es nicht.
4. **Zeitbudget.** Pro Frage zwei V2-Aufrufe fürs Hören (höchstens 12 s zusammen) und
   einer für den Dialekt (höchstens 15 s). Die echten Latenzen auf Clariden sind noch nicht gemessen.

## Startbefehle für die Demo

```sh
# Ohne V2 (wie bisher)
python3 src/voice/run.py --core core:answer

# Mit V2: zuerst der Tunnel (Terminal 1), dann der Server (Terminal 2)
scripts/clariden_tunnel.sh
python3 src/voice/run.py --core core:answer --apertus-v2 http://127.0.0.1:18800
# Browser: http://127.0.0.1:8765/#assistent, «Dialekt der Antwort»: Automatisch erkennen
```

Demo-Ablauf: (1) «Automatisch erkennen», Rechenfrage mit Franchise und Rechnung sprechen.
Zu zeigen sind die Frage, der erkannte Dialekt, die Dialektantwort mit Rechenweg und Quellen.
(2) «Hochdeutsch anzeigen». (3) Dialekt von Hand auf Bern stellen; die Auswahl gilt.
(4) «Technische Details» öffnen: Whisper-Rohtranskript neben der V2-Hörfassung, Latenzen.
(5) Tunnel schliessen: Status «nicht erreichbar», der Bot antwortet weiter auf Hochdeutsch.

## Bekannte Modellgrenzen

Gemessen auf synthetischen Validierungsdaten (240 Beispiele):

| Metrik | Apertus Base | Apertus CSS V2 |
| --- | ---: | ---: |
| Transcription WER | 172.21 % | 50.25 % |
| Normalization WER | 99.88 % | 42.61 % |
| Dialect Accuracy | 20 % | 76 % |

Die Generalisierung auf echte Sprecherinnen und Sprecher ist nicht nachgewiesen. Darum
gilt keine V2-Ausgabe ungeprüft: Whisper bleibt das Sicherheitsnetz, Beträge rechnet der
Core, und Dialektfassungen werden auf unveränderte Zahlen geprüft. Wallis und
Innerschweiz sind nicht trainiert. Die Dialektfassungen sind nicht von Muttersprachlern geprüft.

## Offene Lizenzfragen

- **Modell und Adapter:** Lizenz von `swiss-ai/Apertus-v1.5-8B-SFT` und Weitergabe des
  LoRA-Adapters `JJukic22/Apertus-CSS-8B-V2` laut Modellkarte prüfen und in
  `technical_report.md` eintragen (Regel 7, Sheyla). Hier nicht geprüft.
- **Trainingsdaten** des Adapters: Herkunft und Rechte der 1'920 Beispiele gehören in den Report.
- **Dialekt-Lexikon:** Idiotikon und Sprachatlas stehen unter CC BY-SA 4.0
  (`datasets/dialect_lexicon/metadata/licenses.json`). Die Belege werden nur mit Quelle
  und Lizenz angezeigt und nicht weitergegeben. Ob erzeugte Texte unter Share-Alike fallen,
  ist ungeklärt. Darum gehen die Belege nicht in Antworten oder Prompts.
- **Basler Stimme** (SwissDial, CC BY-NC 4.0): unverändert, nur nicht-kommerziell.

## Nicht umgesetzt (bewusst)

- Keine Änderungen an `src/core` und `src/knowledge` (RAG, Rechner, Guardrails). Der
  Rechner rechnet in ganzen Rappen und ist damit exakt. `Decimal`, Spitalbeitrag und
  altersabhängige Ausnahmen wären Core-Arbeit (Andrea).
- Keine weiteren Modelle, keine GPU-Jobs, keine Downloads von Gewichten, kein Push.
- Keine Speicherung von Audio oder Gesprächen; Audio liegt nur im Arbeitsspeicher.
