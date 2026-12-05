# Pitch: «One more thing»

Zur Vorbereitung von Pitch und Demo (Sheyla, Andrea). Idee: Die Demo läuft zuerst ganz normal, mit hochdeutscher Stimme und Basler Text auf dem Bildschirm. Am Schluss ein Schalter, und der Bot spricht Baseldeutsch.

## Ablauf auf der Bühne (etwa 40 Sekunden)

1. Normale Demo: Dialekt der Antwort «Baseldeutsch», «Antwort vorlesen» an. Frage 2 sprechen (Franchise 300, Rechnung 1000). Der Bot zeigt die Basler Fassung als Text und liest auf Hochdeutsch vor.
2. Pause. **"One more thing."**
3. Schalter **«Im Dialekt sprechen»** einschalten. Er erscheint erst, wenn «Antwort vorlesen» an und ein Dialekt mit Stimme gewählt ist.
4. Dieselbe Frage nochmals stellen. Die Antwort kommt jetzt **gesprochen auf Baseldeutsch**.

**Speaker (Vorschlag):** "Lea asked in Basel German. Our bot answers in Basel German, and now it also speaks Basel German. The voice runs on this laptop, no cloud service, trained on Swiss research data from ETH Zurich."

## Was dahinter steckt

- Stimme: Piper `de_CH-swissdial_bs-medium` von `d41k4n/piper-swissdial`, trainiert auf SwissDial v1.1 (ETH Zürich, Media Technology Center). Läuft lokal auf der CPU.
- Gesprochen wird die Basler Fassung aus dem Core (`text_dialekt`), also dieselben geprüften Sätze wie auf dem Bildschirm. Beträge rechnet weiterhin der Code.
- Gemessen am 5.12., 03:05, Frage 2 als WebM über den WebSocket: fertige Basler Sprachausgabe nach **9,0 s** (inklusive «Apertus hört mit»).
- Fällt etwas aus (kein Dialekttext, keine Stimme für den Dialekt), spricht die hochdeutsche Stimme. Kein Fehler auf der Bühne.

## Ehrlich im Pitch

- **Lizenz:** Die SwissDial-Stimmen stehen unter CC BY-NC 4.0, also nicht kommerziell. Für den Prototyp in Ordnung, für den Betrieb bei CSS nicht. Weg für CSS: Lizenz bei ETH und Autor anfragen, oder dieselbe Technik mit eigener Sprecherin trainieren (rund eine Stunde Aufnahmen pro Dialekt).
- **Souveränität:** Antwort auf die CSS-Frage nach einer Alternative zu ElevenLabs: lokal, Schweizer Forschungsdaten, kein ausländischer Dienst.
- Nur Basel ist eingeschaltet, weil Andrea Baseldeutsch spricht und Text und Stimme beurteilt hat («klingt echt»). Weitere Stimmen (Bern, Zürich, Aargau) gibt es, sie sind nicht gezeigt.
- Zahlen und Telefonnummern liest die Stimme teils hochdeutsch («tausend», «null acht vier vier»).

## Start für die Demo

```bash
PYTHONPATH=src src/voice/.venv/bin/python -m voice.server --core core:answer \
  --verstehen core.hoeren:verstehen \
  --dialekt-stimme bs=build/piper-swissdial/bs_de_CH-swissdial_bs-medium.onnx \
  --asr-model small --local-only --tts-model src/voice/.models/de_DE-thorsten-medium.onnx \
  --web-dist src/web/dist --port 8765
```

Stimme vorher herunterladen (nicht im Repo, Lizenz NC):

```bash
mkdir -p build/piper-swissdial && cd build/piper-swissdial
for f in de_CH-swissdial_bs-medium.onnx de_CH-swissdial_bs-medium.onnx.json MODEL_CARD; do
  curl -fL -o "bs_$f" "https://huggingface.co/d41k4n/piper-swissdial/resolve/main/de/de_CH/swissdial_bs/medium/$f"; done
```

## Vor der Bühne prüfen

- [ ] Schalter erscheint (Health zeigt `"dialectVoices": ["bs"]` unter `/voice/health`)
- [ ] Lautsprecher laut genug, Basler Stimme einmal im Saal angehört
- [ ] Frage 2 einmal durchgespielt, Gateway schnell genug (sonst gilt Whisper, siehe `docs/deck-update.md`)
