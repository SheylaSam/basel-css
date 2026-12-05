# Demo-Drehbuch: Video, aufgenommen von Claude auf dem Windows-Laptop

Das Drehbuch ergibt ein Demo-Video von geschätzt etwa 3½ Minuten mit Ton.
- **Teil A (Claude):** Portal und getippte Fragen. Claude in Chrome bedient die Seite.
- **Teil B (Mensch und Claude):** «One more thing». Eine Person spricht die Frage ins Mikrofon, der Bot antwortet mit Basler Stimme.
- **Computer Use** startet und stoppt die Aufnahme. Computer Use darf Chrome nur ansehen, nicht bedienen; deshalb laufen alle Klicks und Eingaben im Browser über Claude in Chrome.

Der Server läuft auf **Andreas Mac**. Der Windows-Laptop erreicht ihn über einen SSH-Tunnel, für Chrome ist das `localhost`. Damit bleiben Mikrofon und WebSocket erlaubt, und es braucht keine zweite Installation und keine zweite `.env`.

Teil A hat sieben Fragen (Szenen 2–8). Ein Lauf dieses Drehbuchs mit Ergebnissen und Antwortzeiten ist im Repo nicht dokumentiert; Antwortzeiten sind deshalb hier nicht angegeben. Vor der Aufnahme das Drehbuch einmal ohne Aufnahme durchspielen (Vorbereitung 9).

## Voraussetzungen

- **Stand:** `main` ab dem Merge von #110 (Badge und Panel «Apertus-Auslastung»). Weitere PRs sind für das Drehbuch nicht nötig.
- **`.env` auf dem Mac:** im Repo-Ordner `.env` aus `.env.example` anlegen und den Gateway-Zugang eintragen (die drei `LLM_`-Variablen, Schlüssel vom Team, nie ins Repo und nie in den Chat). Ohne `.env` (keine `LLM_`-Variablen) beantwortet der Server nur, was ohne Modell geht, und das sofort. Ist `.env` da, aber das Gateway nicht erreichbar, wartet jede Antwort zuerst auf das Gateway (siehe «Plan B»).
- **Start** wie im README: `python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme`. Der erste Start lädt Whisper und die Stimmen (einige Minuten).
- **Ohne `--apertus-v2`:** Apertus CSS V2 (Clariden, #120) ist ein Opt-in und nicht Teil dieser Aufnahme. Dialektantworten kommen hier aus festen, geprüften Sätzen oder als Umschrift durch Apertus über das Gateway.

## Prompt für Claude (auf dem Windows-Laptop, Session mit Claude in Chrome und Computer Use)

> Lies `docs/demo-drehbuch.md` im Repo SheylaSam/basel-css und nimm das Demo-Video genau danach auf.
> Bediene die Seite nur mit Claude in Chrome. Nutze Computer Use nur, um die Aufnahme mit `Win+Alt+R` zu starten und zu stoppen.
> Halte dich an Reihenfolge, Haltezeiten und Prüfungen. Schlägt eine Prüfung fehl, gehst du nach «Wenn etwas schiefgeht» vor.
> Gib keine anderen Daten ein als die Texte im Drehbuch. In Teil B sprichst du nicht selbst und klickst nicht aufs Mikrofon: Du stellst die Schalter ein und wartest dann auf die Antwort.
> Am Ende meldest du Dateiname und Länge des Videos sowie jede Szene, die nicht wie erwartet lief.

## Vorbereitung (Menschen, vor der Aufnahme)

**Auf dem Mac (Andrea):**
1. Der Server läuft: `python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme`. Prüfen: `http://127.0.0.1:8765/voice/health` meldet `"mock": false` und `"dialectVoices": ["bs"]`.
2. Systemeinstellungen → Allgemein → Teilen → **Entfernte Anmeldung** einschalten.
3. Den Mac nicht zuklappen und nicht schlafen lassen.

**Auf dem Windows-Laptop:**
1. Tunnel in PowerShell öffnen und das Fenster offen lassen: `ssh -L 8765:127.0.0.1:8765 <mac-benutzer>@<mac-name>.local`. Das Mac-Passwort gibt der Mensch selbst ein, nicht Claude.
2. Xbox Game Bar einschalten (Einstellungen → Spielen → Xbox Game Bar). Unter Einstellungen → Spielen → Aufnahmen: **«Audio beim Aufnehmen»** an, **Mikrofon mit aufzeichnen** an (für Teil B), Bildrate 30 fps.
3. Ton: Lautsprecher auf etwa 60 %, keine Kopfhörer (sonst landet die Basler Stimme trotzdem im Video, aber niemand im Raum hört sie). Das Mikrofon des Laptops ist das Standardgerät.
4. **Benachrichtigungen aus** (Windows: «Bitte nicht stören»).
5. **Chrome:** ein Fenster, nur ein Tab, Zoom 100 %, **maximiert**. Lesezeichenleiste aus. Die Seitenleiste von Claude in Chrome während der Aufnahme geschlossen lassen, falls möglich; die Game Bar nimmt das ganze Chrome-Fenster auf.
6. `http://127.0.0.1:8765/` öffnen → **«Login»**. Erwartet: «Grüezi Maria Muster». Maria Muster ist eine erfundene Demo-Person.
7. Chrome fragt beim ersten Mikrofonzugriff nach der Erlaubnis. Einmal vorab erlauben: `http://127.0.0.1:8765/#assistent` → «Gespräch beginnen» → erlauben → «Aufnahme senden» (leer). Danach wieder `http://127.0.0.1:8765/` öffnen.
8. **Auslastung prüfen:** Assistent öffnen, Badge **«Apertus: …»** anklicken und das Panel offen lassen, bis Werte für 8B und 70B erscheinen (bis 20 s; Messanfragen laufen nur bei offenem Panel). Danach innert 5 Minuten mit der Aufnahme beginnen, sonst zeigt das Badge in Szene 1 wieder «wird gemessen …».
   - **grün (normal):** ganzes Drehbuch.
   - **orange (langsam):** nur Teil A aufnehmen; Teil B zeigt ihr live, wenn es wieder grün ist.
   - **rot (überlastet) oder «wird gemessen …» länger als 1 Minute:** nicht aufnehmen. 5 Minuten warten, erneut prüfen. Bleibt es rot: «Plan B» unten.
9. **Generalprobe:** Teil A und Teil B einmal ohne Aufnahme durchspielen. Für Teil B das Ergebnis unten bei Teil B eintragen.
10. **Sauberer Start:** Seite neu laden. Der Verlauf ist dann leer, der Login bleibt. Den Assistenten geschlossen lassen.

## Aufnahme starten (Computer Use)

1. Chrome ist das aktive Fenster (einmal in den leeren Seitenrand klicken, nicht auf einen Knopf).
2. **`Win+Alt+R`** drücken. Oben rechts erscheint ein kleiner Zähler.
3. 2 s warten.

Während der Aufnahme keine anderen Fenster in den Vordergrund holen. Die Game Bar nimmt nur das aktive Fenster auf.

## Teil A: Portal und getippte Fragen (Claude)

Haltezeit = so lange bleibt das Bild nach dem Ergebnis stehen, damit man es lesen kann. Eingaben werden **getippt**, nicht eingefügt. Teil A ist ohne Ton; der Sprechtext kommt live im Pitch oder später als Tonspur.

| # | Aktion (Claude in Chrome) | Warten bis | Prüfen | Halten | Sprechtext |
|---|---|---|---|---|---|
| 0 | nichts, Startseite zeigen | – | «Grüezi Maria Muster», Kachel «Assistent fragen» | 3 s | «Eine Versicherte hat eine Frage zu ihrer Rechnung.» |
| 1 | runden Assistenten-Knopf unten rechts klicken (aria-label «CSS Voice öffnen»), dann **«Im Vollfenster öffnen»** | Panel offen | Kopf «CSS Voice», Badge «Apertus: normal» | 2 s | «Der Assistent sitzt direkt im Kundenportal.» |
| 1b | Badge **«Apertus: …»** klicken; danach daneben klicken, um es zu schliessen | Panel «Apertus-Auslastung» | Zeilen 8B / 70B | 3 s | «Er läuft auf Apertus, dem Schweizer Sprachmodell. Wir messen live, wie schnell es gerade ist.» |
| 2 | Beispiel-Knopf **«Konsultation 180, Labor 420, Röntgen 600 Franken. Franchise 2500. Was zahle ich?»** klicken | Antwort und Karte «Rechenweg» | Text enthält **1'200**; Karte: Versicherung 0 | 6 s, zur Karte scrollen | «Drei Posten. Gerechnet wird im Code, nicht im Sprachmodell: 1200 Franken zahlt sie selbst, die Franchise von 2500 ist noch nicht erreicht.» |
| 3 | ins Feld **«Frage eintippen …»** tippen: `Und wenn noch eine Rechnung über 2000 Franken dazukommt?`, dann **«Frage senden»** | neue Karte «Rechenweg» | Text enthält **1'370**; Versicherung 630 | 6 s | «Er merkt sich das Gespräch: Restliche Franchise und 10 Prozent Selbstbehalt ergeben 1370 Franken.» |
| 4 | tippen: `Welche Franchise passt zu mir?`, senden | Antwort | **keine** Empfehlung, Faktoren genannt, Kontakt «CSS – Kundenservice-Center» | 5 s | «Eine persönliche Empfehlung gibt er bewusst nicht. Er nennt die Faktoren und verweist auf Priminfo und die Beratung.» |
| 5 | tippen: `Was zahlt die Grundversicherung an einen Check-up?`, senden | Antwort | «… nicht verlässlich beantworten …», Kontakt Kundenservice | 4 s | «Steht etwas nicht in seinen Quellen, erfindet er nichts. Er übergibt an den Kundenservice.» |
| 6 | tippen: `Où trouver les informations officielles sur la quote-part ?`, senden | Antwort | Antwort **auf Französisch** («Les textes contraignants …»), Quellen darunter | 5 s, kurz zu den Quellen scrollen | «Auf Französisch gefragt, auf Französisch geantwortet, mit Gesetz, BAG und Priminfo als Quellen.» |
| 7 | Auswahl **«Dialekt der Antwort»** → **«Baseldeutsch»**; tippen: `Rechnung 1000 Franken, Franchise 300. Was zahle ich?`, senden | Antwort mit Basler Text | «Bi ere Rächnig vo 1'000 Frangge …», Hinweis **«Feste Sätze, von Muttersprachlern geprüft»**, Karte 370 | 6 s | «Auf Baseldeutsch aus festen, geprüften Sätzen, damit der Dialekt die Zahlen nicht verfälscht.» |
| 8 | Dialekt wieder **«Hochdeutsch»**; tippen: `Ich habe plötzlich starke Brustschmerzen.`, senden | Antwort (sofort) | **144** und «Medizinische Beratung rund um die Uhr» | 5 s | «Wenn es ernst ist, gilt eine feste Regel vor jedem Modell: sofort 144.» |

## Teil B: «One more thing» mit Basler Stimme (Mensch spricht, Claude stellt ein)

Nur bei grünem Badge. **Nicht gemessen, live zu prüfen:** Ob Whisper `small` eine gesprochene Mundart-Frage so erkennt, dass die Rechnung (Karte 370) kommt, ist nicht belegt. `docs/messung-hoeren.md` misst nur Aufnahmen auf Hochdeutsch und Französisch. Deshalb in der Generalprobe einmal real sprechen und das Ergebnis hier eintragen:

> Generalprobe Teil B (Datum, Variante Mundart/Hochdeutsch, Ergebnis): _noch offen_

Der Assistent im Portal liest nicht vor; vorgelesen wird nur auf der Seite `#assistent` und nur bei **gesprochenen** Fragen.

| # | Wer | Aktion | Warten bis / Prüfen | Halten |
|---|---|---|---|---|
| 9 | Claude | Adresse `http://127.0.0.1:8765/#assistent` öffnen | Seite «Hoi, ich bin din virtuelle Assistent …», Knopf «Gespräch beginnen» | 2 s |
| 10 | Claude | **«Dialekt der Antwort»** → «Baseldeutsch»; Häkchen **«Antwort vorlesen»** setzen; dann Häkchen **«Im Dialekt sprechen (lokale Computerstimme, Prototyp)»** setzen | beide Häkchen gesetzt | 2 s |
| 11 | Claude | im Chat melden: «Teil B bereit. Bitte jetzt sprechen.» Danach **nichts klicken** und bis zu 90 s auf eine neue Antwort mit Karte «Rechenweg» warten | – | – |
| 12 | Mensch | **«Gespräch beginnen»** klicken und deutlich sagen: *«Mini Franchise isch drüühundert Frangge, und ich ha e Rächnig vo tuusig Frangge. Was zahl ich sälber?»* Dann **«Aufnahme senden»** klicken. Danach Hände weg. | Transkript erscheint; erwartet (nicht gemessen): Basler Text, Karte **370**, Hinweis «Feste Sätze, von Muttersprachlern geprüft»; die **Basler Stimme** spricht | bis die Stimme fertig ist, dann 3 s |
| 13 | Claude | prüfen, ob Karte 370 und Basler Text da sind, und das Ergebnis melden | – | – |

Sprechtext zu Teil B (passt zu beiden Varianten von Szene 12): «One more thing. Wer die Frage stellt, bekommt die Antwort jetzt auch auf Baseldeutsch vorgelesen, mit einer Stimme, die lokal auf unserem Rechner läuft, ohne Cloud.»

## Aufnahme stoppen (Computer Use)

1. **`Win+Alt+R`** drücken.
2. Die Datei liegt unter **Videos\Aufnahmen** (englisch: Videos\Captures) als `CSS Voice … .mp4`. Länge prüfen (geschätzt): 3 bis 4 Minuten mit Teil B, etwa 2½ Minuten ohne.
3. In `demo-video-<Uhrzeit>.mp4` umbenennen und **nicht** ins Repo legen (zu gross). Das Team lädt das Video bei Sprintd hoch.
4. Den Tunnel (PowerShell-Fenster) erst nach der Abgabe schliessen.

## Wenn etwas schiefgeht

| Problem | Vorgehen |
|---|---|
| Seite lädt nicht oder «Nicht verbunden» | Tunnel prüfen (PowerShell-Fenster offen? Mac wach?), Seite neu laden |
| Eine Antwort dauert länger als 20 s oder «Verbindung unterbrochen» | Aufnahme stoppen, Video verwerfen, Badge prüfen (Vorbereitung 8), neu beginnen |
| Eine Prüfung schlägt fehl (andere Zahl, Deutsch statt Französisch) | weiterlaufen lassen und die Szene **einmal** wiederholen. Klappt es wieder nicht: stoppen und Szene und Antwort melden |
| Teil B: Rückfrage statt 370 | Das Transkript hat die Zahlen nicht erkannt. Szene 12 einmal wiederholen, langsamer, oder auf Hochdeutsch: *«Meine Franchise ist 300 Franken, die Rechnung 1000 Franken. Was zahle ich selbst?»* (Die Antwort kommt trotzdem auf Baseldeutsch.) Klappt es wieder nicht, Teil B weglassen; Teil A reicht |
| Teil B: Stimme spricht Hochdeutsch | Häkchen «Im Dialekt sprechen» fehlt, oder die Basler Stimme ist auf dem Mac nicht geladen (`/voice/health`). Teil B wiederholen |
| Vertippt | Feld leeren (`Ctrl+A`, Löschen) und neu tippen; das gehört ins Video |
| Game Bar nimmt nicht auf («Spielfunktionen nicht verfügbar») | Snipping Tool öffnen → Video → Bereich auf Chrome ziehen → Start. Ob es Systemton mitnimmt, hängt von der Version ab; vorher kurz testen |

## Plan B: Gateway fällt aus

Was die App ohne Modell antwortet, steht im Code (`src/core/antwort.py`: `answer`, `_mit_quellen`, `_ohne_modell`; `src/core/router.py`: `route` → `stichwort_route`). Geprüft am 5.12.2026 mit `core.answer` und den Fragen aus Teil A, einmal ohne `LLM_`-Variablen, einmal mit nicht erreichbarem Gateway; im Browser nicht aufgenommen.

| Szene | Ohne Modell |
|---|---|
| 1, 1b | Badge zeigt die Auslastung, bei Ausfall also kein «normal»: nicht aufnehmen |
| 2 | läuft: 1'200 und Karte «Rechenweg» (alle Zahlen stehen in der Frage, der Code rechnet) |
| 3 | **läuft nicht:** Der Stichwort-Router liest den Verlauf nicht. Bei Gateway-Ausfall kommt «Entschuldigung, ich bin gerade nicht erreichbar …», ohne `.env` eine allgemeine Franchise-Erklärung. Nicht aufnehmen |
| 4 | läuft: fester Text «Eine persönliche Empfehlung darf ich nicht geben» plus Quellentext |
| 5 | läuft: feste Antwort «Das kann ich mit meinen Quellen nicht verlässlich beantworten …» mit Kontakt |
| 6 | läuft: fester Text auf Französisch «Les textes contraignants …» mit Quellen |
| 7 | läuft: 370, feste Basler Sätze |
| 8 | läuft: 144, feste Regel vor jedem Modell |

**Wartezeit:** Bei nicht erreichbarem Gateway versucht der Server es zuerst; jede Antwort kommt erst nach mehreren Sekunden, höchstens nach etwa 20 s (Gesamtfrist `ANTWORT_FRIST`). Im Test waren es 5 bis 15 s. Ohne `LLM_`-Variablen kommen die festen Antworten sofort.

Vorgehen: Dauert der Ausfall bis kurz vor der Abgabe, nur die Szenen 0, 2 und 4 bis 8 aufnehmen, vorher einmal durchspielen. Szenen 1, 1b und 3 sowie Teil B weglassen. Im Sprechtext nichts zu Apertus oder zum Gedächtnis des Gesprächs sagen, was in der Aufnahme nicht zu sehen ist.

## Alternative: Aufnahme auf dem Mac

Wie oben, aber Aufnahme mit `cmd+shift+5` (Bereich auf den Seiteninhalt von Chrome, «Aufnehmen»; Stopp über das Symbol in der Menüleiste). macOS nimmt keinen Systemton auf, Teil B fällt deshalb weg; das Video ist stumm.
