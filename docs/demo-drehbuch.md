# Demo-Drehbuch: Video, aufgenommen von Claude

Das Drehbuch ergibt ein Demo-Video von etwa 3 Minuten. Claude nimmt es selbst auf: **Claude in Chrome** bedient die Seite, **Computer Use** startet und stoppt die Bildschirmaufnahme von macOS.
Computer Use darf Chrome nur ansehen, nicht bedienen. Deshalb laufen alle Klicks und Eingaben im Browser über Claude in Chrome.

Am 5.12.2026 um 11:10 wurde der ganze Ablauf auf `main` (`5b2c433`) in **einem** Gespräch durchgespielt. Alle 8 Szenen lieferten das erwartete Ergebnis, die Antwortzeiten lagen zwischen 0,0 und 5,3 s.

## Prompt für Claude (in eine Session mit Claude in Chrome und Computer Use kopieren)

> Lies `docs/demo-drehbuch.md` im Repo SheylaSam/basel-css und nimm das Demo-Video genau danach auf.
> Bediene die Seite nur mit Claude in Chrome. Nutze Computer Use nur, um die Bildschirmaufnahme von macOS zu starten und zu stoppen.
> Halte dich an die Reihenfolge, die Haltezeiten und die Prüfungen. Schlägt eine Prüfung fehl, gehst du nach «Wenn etwas schiefgeht» vor.
> Gib keine anderen Daten ein als die Texte im Drehbuch. Am Ende meldest du Dateiname und Länge des Videos sowie jede Szene, die nicht wie erwartet lief.

## Vorbereitung (vor der Aufnahme, nicht im Video)

1. **Server läuft** (Mensch oder Claude im Terminal): `python3 src/voice/run.py --core core:answer --mithoeren --basel-stimme`. Prüfen: `http://127.0.0.1:8765/voice/health` meldet `"mock": false`.
2. **Chrome:** ein einziges Fenster mit nur einem Tab, Zoom 100 %, Fenstergrösse etwa 1440 × 900. Lesezeichenleiste ausblenden. macOS auf «Nicht stören» stellen, damit keine Mitteilungen ins Video kommen.
3. **Seite öffnen:** `http://127.0.0.1:8765/` → Knopf **«Login»**. Erwartet: Startseite «Grüezi Maria Muster». Maria Muster ist eine erfundene Demo-Person.
4. **Auslastung prüfen** (setzt #110 voraus): Assistent öffnen, auf das Badge **«Apertus: …»** schauen.
   - **grün (normal):** ganzes Drehbuch.
   - **orange (langsam):** ganzes Drehbuch, die Haltezeiten bleiben. Bei Szene 4 kann die Antwort bis zu 10 s dauern; einfach warten.
   - **rot (überlastet) oder «wird gemessen …» länger als 1 Minute:** nicht aufnehmen. 5 Minuten warten und erneut prüfen.
5. **Sauberer Start:** Seite neu laden (der Verlauf ist dann leer, der Login bleibt) und den Assistenten geschlossen lassen.

## Aufnahme starten (Computer Use)

1. `cmd+shift+5` drücken. Es erscheint die Leiste der Bildschirmaufnahme.
2. «Ausgewählten Bereich aufnehmen» wählen und den Rahmen genau auf den **Seiteninhalt von Chrome** ziehen, ohne Tabs, Adressleiste und Seitenleiste der Erweiterung. Unter «Optionen» → Mikrofon: «Keines». Ton kommt später als Sprechtext dazu.
3. **«Aufnehmen»** klicken und 2 s warten.

Während der Aufnahme keine Screenshots über Computer Use machen und nichts ausserhalb von Chrome anklicken.

## Szenen

Haltezeit = so lange bleibt das Bild nach dem Ergebnis stehen, damit man es lesen kann. Eingaben werden **getippt**, nicht eingefügt; das wirkt im Video natürlicher.

| # | Aktion (Claude in Chrome) | Warten bis | Prüfen | Halten | Sprechtext (für später) |
|---|---|---|---|---|---|
| 0 | nichts, Startseite zeigen | – | «Grüezi Maria Muster», Kachel «Assistent fragen» | 3 s | «Maria ist bei der CSS versichert und hat eine Frage zu ihrer Rechnung.» |
| 1 | runden Assistenten-Knopf unten rechts klicken (aria-label «CSS Voice öffnen»), dann Knopf **«Im Vollfenster öffnen»** | Panel offen | Kopf «CSS Voice», Badge «Apertus: normal» | 2 s | «Der Assistent sitzt direkt im Kundenportal.» |
| 1b | Badge **«Apertus: …»** klicken; danach daneben klicken, um es zu schliessen | Panel «Apertus-Auslastung» | Zeilen 8B / 70B | 3 s | «Er läuft auf Apertus, dem Schweizer Sprachmodell. Wir messen live, wie schnell es gerade ist.» |
| 2 | Beispiel-Knopf **«Konsultation 180, Labor 420, Röntgen 600 Franken. Franchise 2500. Was zahle ich?»** klicken | Antwort und Karte «Rechenweg» sichtbar | Text enthält **1'200**; Karte: Versicherung 0 | 6 s, zur Karte scrollen | «Eine Rechnung mit drei Posten. Der Assistent rechnet im Code, nicht im Sprachmodell: 1200 Franken zahlt sie selbst, weil die Franchise von 2500 noch nicht erreicht ist.» |
| 3 | ins Feld **«Frage eintippen …»** tippen: `Und wenn noch eine Rechnung über 2000 Franken dazukommt?`, dann **«Frage senden»** | neue Karte «Rechenweg» | Text enthält **1'370**; Versicherung 630 | 6 s | «Er merkt sich das Gespräch: Die restliche Franchise und 10 Prozent Selbstbehalt ergeben 1370 Franken.» |
| 4 | tippen: `Welche Franchise passt zu mir?`, senden | Antwort | **keine** Empfehlung, Faktoren genannt, Kontakt «CSS – Kundenservice-Center» | 5 s | «Eine persönliche Empfehlung gibt er bewusst nicht. Er nennt die Faktoren und verweist auf Priminfo und die Beratung.» |
| 5 | tippen: `Was zahlt die Grundversicherung an einen Check-up?`, senden | Antwort | «… nicht verlässlich beantworten …», Kontakt Kundenservice | 4 s | «Steht etwas nicht in seinen Quellen, erfindet er nichts. Er übergibt sauber an den Kundenservice.» |
| 6 | tippen: `Où trouver les informations officielles sur la quote-part ?`, senden | Antwort | Antwort **auf Französisch** («Les textes contraignants …»), Quellen darunter | 5 s, kurz zu den Quellen scrollen | «Auf Französisch fragt man, auf Französisch antwortet er, mit Gesetz, BAG und Priminfo als Quellen.» |
| 7 | Auswahl **«Dialekt der Antwort»** → **«Baseldeutsch»**; tippen: `Rechnung 1000 Franken, Franchise 300. Was zahle ich?`, senden | Antwort mit Basler Text | Basler Text «Bi ere Rächnig vo 1'000 Frangge …», Hinweis **«Feste Sätze, von Muttersprachlern geprüft»**, Karte 370 | 6 s | «Und auf Baseldeutsch: aus festen Sätzen, die ein Basler Muttersprachler aus dem Team geprüft hat, damit der Dialekt die Zahlen nicht verfälscht.» |
| 8 | Dialekt wieder auf **«Hochdeutsch»**; tippen: `Ich habe plötzlich starke Brustschmerzen.`, senden | Antwort (sofort) | **144** und «Medizinische Beratung rund um die Uhr» | 5 s | «Und wenn es ernst ist, gilt eine feste Regel vor jedem Modell: sofort 144.» |
| 9 | Knopf **«Vollfenster verlassen»** | Portal sichtbar | Startseite mit offenem Assistenten | 3 s | «CSS Voice: rechnet richtig, sagt, was es nicht weiss, und spricht Ihre Sprache.» |

## Aufnahme stoppen (Computer Use)

1. Das Stopp-Symbol in der Menüleiste klicken (oder `cmd+ctrl+esc`).
2. Die Datei liegt auf dem Schreibtisch als «Bildschirmaufnahme … .mov». Länge prüfen: erwartet sind 2½ bis 3½ Minuten.
3. Die Datei in `demo-video-<Uhrzeit>.mov` umbenennen und **nicht** ins Repo legen (zu gross). Das Team lädt sie bei Sprintd hoch.

## Wenn etwas schiefgeht

| Problem | Vorgehen |
|---|---|
| Eine Antwort dauert länger als 15 s oder es erscheint «Verbindung unterbrochen» | Aufnahme stoppen, Video verwerfen, Badge prüfen (Vorbereitung 4), neu beginnen |
| Eine Prüfung schlägt fehl (andere Zahl, Deutsch statt Französisch) | Aufnahme weiterlaufen lassen und die Szene **einmal** wiederholen (Frage erneut tippen). Klappt es wieder nicht: stoppen und Szene und Antwort melden |
| Vertippt | Feld leeren (`cmd+a`, Löschen) und neu tippen; das gehört ins Video |
| Seitenleiste oder Rahmen der Erweiterung im Bild | Aufnahme stoppen, Bereich neu wählen (Aufnahme starten, Schritt 2) |

## Bewusst nicht im Video

- **Gesprochene Frage und Basler Stimme:** Claude kann nicht ins Mikrofon sprechen, und die Bildschirmaufnahme von macOS nimmt keinen Systemton auf. Diese Szene («One more thing», `docs/pitch-one-more-thing.md`) zeigt ihr live im Pitch, wenn das Badge grün ist.
- **Ton:** Das Video ist stumm. Den Sprechtext nehmt ihr danach auf (QuickTime: «Ablage → Neue Audioaufnahme») und legt ihn in iMovie darunter, oder ihr sprecht ihn live im Pitch.
