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

**Live getestet** gegen den Inferenzserver auf Clariden (Job 4112762, Node nid007097, Tunnel
auf 127.0.0.1:8000), mit den zehn Testaufnahmen aus `data/` und zwei synthetischen Aufnahmen.

**Ergebnis in einem Satz:** Die Dialektfassung von V2 funktioniert und bleibt bei den Beträgen
korrekt. Hören und Dialekterkennung von V2 helfen auf echten Aufnahmen nicht und sind durch die
Prüfungen nur unschädlich gemacht.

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
| Hörfassung | Gilt nur, wenn `core.hoeren.abweichung` nichts findet **und** die Wortfolge zu mindestens 80 % gleich bleibt, kein Fachbegriff (Franchise, Selbstbehalt, Rechnung, Prämie) verschwindet und kein neuer heikler Begriff (Unfall, Notfall, Spital …) auftaucht | Live-Test: Ohne die Zusatzprüfung kamen erfundene Fassungen durch («Lehrlingszeugnis», «Franschüsse» → «Versicherung», «unfallrechtliche Franchise») |
| Betragskonflikt | Nur wenn die V2-Fassung sonst fast wortgleich ist und nur ein Betrag abweicht, fragt der Bot nach und rechnet nicht; sonst gilt Whisper | Auftrag Abschnitt 8. Live-Test 09: V2 erfand «100 Franken», Whisper hatte 1000/300 richtig; eine Rückfrage wäre unnötig gewesen |
| Hören abschaltbar | `--apertus-v2-ohne-hoeren`: V2 nur für die Dialektfassung | Spart 1.5–4.5 s pro Frage, solange das Hören auf echten Aufnahmen nichts bringt |
| Zahlwörter | «zehn», «zeh», «zäh» gelten beim Zahlenvergleich als 10 (und wenige weitere Zahlwörter) | Live-Test: V2 schreibt «zehn Prozent» als «10 Prozänt» oder «zeh Prozänt»; jede andere Zahl fällt weiter durch |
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
| `src/voice/test_apertus_v2.py` | Neu. 31 Tests, einige mit Fällen aus dem Live-Test |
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

### Automatisch

| Test | Ergebnis |
| --- | --- |
| `python -m unittest voice.test_apertus_v2 voice.test_server voice.test_asr voice.test_tts` (aus `src/`) | 63 Tests, OK |
| `python -m unittest core.test_core` | 169 Tests, OK (Core unverändert) |
| `npm run build` in `src/web` (TypeScript und Vite) | OK |
| Rechner, Beispiel 1: Franchise 1'000, 600 angerechnet, Rechnung 900 | Franchise 400, Selbstbehalt 50, Kunde 450, Versicherung 450 |
| Rechner, Beispiel 2: Franchise 300, Rechnung 650 | Franchise 300, Selbstbehalt 35, Kunde 335, Versicherung 315 |

`MockV2` in den Tests ist ein gekennzeichneter lokaler Testserver und prüft nur die Verkabelung.

### Live gegen Clariden (5.12.2026, 11:40–12:15)

Server: `/health` → `ready`, CUDA; `/model` → `JJukic22/Apertus-CSS-8B-V2`, Basis
`swiss-ai/Apertus-v1.5-8B-SFT`, Labels `de, basel, aargau, bern, zuerich`. Ganzer Gesprächszug
über den Sprachserver: echtes Whisper `small`, echter Core mit 70B-Gateway, V2 über den Tunnel.

| Aufnahme | Dialektwahl | Erkannt von V2 | Frage an den Core | Ergebnis |
| --- | --- | --- | --- | --- |
| synthetisch, Rechnung (Piper) | Bern | `de` | Whisper (V2 machte aus «Franschüsse» «Versicherung») | 335 / 315 korrekt, Berner Fassung von V2, Beträge geprüft |
| synthetisch, Franchise (Piper) | Zürich | `de` | V2 (gleich wie Whisper) | Zürcher Fassung von V2 |
| 01 Basel | auto | `de` | Whisper (V2 erfand Inhalt) | Hochdeutsch, korrekte Erklärung |
| 02 Basel | auto | `de` | Whisper (V2 verlor «1000») | Rückfrage des Core (Franchise fehlt) |
| 03, 04 Französisch | auto | – | Whisper (V2 nur Deutsch) | Französisch |
| 05 Bern | Bern | `de` | Whisper (V2: «unfallrechtliche Franchise») | Berner Fassung von V2 |
| 06 Bern | auto | nicht erkannt (Text statt Label) | Whisper (V2 erfand «2000») | Hochdeutsch |
| 07 Wallis | auto | nicht erkannt | Whisper (V2 blieb im Dialekt) | keine Empfehlung (Schutzregel) |
| 08 Wallis | auto | `de` | Whisper (Fachbegriff fehlte) | Rückfrage des Core |
| 09 Innerschweiz | Aargau | `de` | Whisper (V2 erfand «100», «Zahnarzt») | 370 / 630 korrekt, Aargauer Fassung von V2 |
| 10 Innerschweiz | auto | – | Whisper; Audio blieb lokal (Versichertennummer, «nachschauen») | Übergabe |

Zusammengefasst:

- **Dialekterkennung:** 0 von 4 Basler und Berner Aufnahmen richtig (dreimal `de`, einmal
  kein Label). Eine Innerschweizer Aufnahme kam im ersten Lauf als `basel` zurück. «Automatisch»
  fällt deshalb fast immer auf Hochdeutsch zurück. Das ist sicher, zeigt aber keinen Dialekt.
- **Hörfassung:** auf 8 echten deutschsprachigen Aufnahmen nie übernommen; die Prüfungen haben
  jede erfundene oder verfälschte Fassung abgefangen. Eine gute Korrektur («Franschüsse» →
  «Franchise» mit Zusatzsatz) fiel wegen der 80-%-Regel ebenfalls weg. Das ist der Preis der Strenge.
- **Dialektfassung:** Bern, Zürich, Aargau kamen mit unveränderten Beträgen. Zwei Fassungen fielen
  zuerst weg, weil V2 «zehn» als «10» oder «zeh» schreibt; das ist behoben. Die Fassungen klingen
  allgemein schweizerdeutsch und unterscheiden sich zwischen Bern und Aargau wenig.
- **Latenz (V2-Anteil):** Dialekt 0.15–0.8 s, Hörfassung 0.6–4.2 s, Dialektfassung 2.8–6.8 s.
  Der erste Aufruf nach dem Start brauchte 10 s. Gesamtzeit pro Frage 9–31 s, davon der grösste
  Teil Core und 70B-Gateway (Core allein gemessen: 6.5 s). In einer Phase stiegen die Zeiten
  auf über 40 s und V2 lief ins Zeitlimit. Danach war V2 wieder bei 0.9 s pro Übersetzung;
  wahrscheinlich hat in dieser Zeit noch jemand anderes die eine GPU genutzt (seriell).
- **Ausfall:** Mit geschlossenem Port antwortete der Bot auf Hochdeutsch, Status «nicht erreichbar».
- **Oberfläche** in Chrome gegen das echte Modell: Status «verbunden», Dialektauswahl mit
  Kennzeichnung, Hinweis bei verworfener Fassung, technische Details mit Latenzen, keine Konsolenfehler.

## Offene Punkte

1. **Dialekterkennung und Hörfassung** bringen auf echten Aufnahmen keinen Nutzen (siehe oben).
   Für die Demo empfohlen: Dialekt von Hand wählen und `--apertus-v2-ohne-hoeren` setzen.
   «Automatisch erkennen» zeigt sonst fast immer «Hochdeutsch».
2. **Latenz:** Mit Dialektfassung 16–31 s pro Frage im Live-Test. Der Sprachserver lässt pro
   Zug höchstens 45 s Wartezeit zu; teilen sich mehrere Personen die GPU, wird es knapp.
3. **Port:** Das Tunnel-Skript nimmt lokal 18800 (bei Josip ist 18000 von Docker belegt). Der
   Live-Test lief über einen von Hand geöffneten Tunnel auf 8000; beides funktioniert, wenn
   `--apertus-v2` denselben Port nennt.

## Startbefehle für die Demo

```sh
# Ohne V2 (wie bisher)
python3 src/voice/run.py --core core:answer

# Mit V2: zuerst der Tunnel (Terminal 1), dann der Server (Terminal 2)
scripts/clariden_tunnel.sh
python3 src/voice/run.py --core core:answer --apertus-v2 http://127.0.0.1:18800 --apertus-v2-ohne-hoeren
# Browser: http://127.0.0.1:8765/#assistent, «Dialekt der Antwort»: z.B. Berndeutsch
```

Demo-Ablauf: (1) Berndeutsch wählen, Rechenfrage mit Franchise und Rechnung sprechen.
Zu zeigen sind die Frage, die Berner Antwort mit Rechenweg und Quellen und der Hinweis
«Beträge automatisch geprüft». (2) «Hochdeutsch anzeigen». (3) «Technische Details» öffnen:
Latenz der Dialektfassung. (4) Tunnel schliessen: Status «nicht erreichbar», der Bot antwortet
weiter auf Hochdeutsch. Ohne `--apertus-v2-ohne-hoeren` zeigen die Details zusätzlich die
V2-Hörfassung neben Whisper und warum Whisper gilt. Das eignet sich gut, um die Prüfungen zu zeigen.

## Bekannte Modellgrenzen

Gemessen auf synthetischen Validierungsdaten (240 Beispiele):

| Metrik | Apertus Base | Apertus CSS V2 |
| --- | ---: | ---: |
| Transcription WER | 172.21 % | 50.25 % |
| Normalization WER | 99.88 % | 42.61 % |
| Dialect Accuracy | 20 % | 76 % |

Die Generalisierung auf echte Sprecherinnen und Sprecher ist nicht nachgewiesen; der Live-Test
oben spricht dagegen (Erkennung 0 von 4, Hörfassung nie übernommen). Darum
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
