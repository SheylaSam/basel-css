# CSS-Bot-Modell (CloudAssistant_talking)

Hier liegt das optimierte 3D-Modell des CSS-Bots, das das Frontend lädt.

## Erwarteter Vertrag (aktuell: Display-Mund)

- Schwebender CSS-Bot-Kopf, 1 Mesh, **keine Morph Targets, keine Animationen**:
  Das Gesicht ist ein Display, die Geometrie verformt sich nie.
- Der gemalte Mund ist aus der Basisfarb-Textur entfernt. Das Frontend zeichnet
  den Mund als Pixel auf das Display (`app/displayMouth.ts`: 2D-Canvas →
  Shader-Projektion auf Modell-XY, Mundfläche x −0.26…0.26, y −0.45…−0.24).
  Ruhe = Lächeln wie im Konzeptbild, beim Sprechen öffnet er sich mit dem Pegel.
- Augen und Brauen sind statisch in der Textur.
- Weisse Schale matt (Roughness ≥ 0.55) gegen glänzende Stirn.
- Front Richtung +Z, ca. 1.9 × 1.45 × 1.36 Einheiten, zentriert um den Ursprung.
- Ältere Modelle mit `mouthOpen`/`mouthClose` funktionieren weiterhin (Morph-Weg).

Erstellt in Blender 5.2 mit `scripts/blender/css_bot_display_mouth.py`
(Meshy-GLB → Texturen ohne Mund + matte MR-Textur → Decimate 0.4 → Export).
Bearbeitete Texturen und Meshy-Original liegen in `models-source/`.
Vorschaubild: `public/images/css-bot.webp`.

## Ablage + Optimierung

Die Rohdatei (ca. 24 MB, in `src/web/models-source/`, nicht committen) ist zu gross fürs Web. Ablauf:

```bash
# 1. Rohdatei ausserhalb von public/ ablegen (wird sonst mit ausgeliefert):
#    models-source/CloudAssistant_talking.glb   (liegt bereits dort)

# 2. Optimieren (meshopt + WebP,
#    --simplify false ist Pflicht):
npm run optimize:model

# 3. Ergebnis wird vom Frontend geladen:
#    public/models/CloudAssistant_talking.web.glb
```

`optimize:model` ruft `@gltf-transform/cli optimize` mit
`--compress meshopt --texture-compress webp --texture-size 2048 --simplify false`
und prüft danach mit `scripts/verify-model.mjs`, dass die Datei gültig ist
(Display-Mund ohne Morph Targets oder Morph-Mund).
Schlägt die Prüfung fehl, bricht das Skript ab – die Datei dann nicht ausliefern.
Aktueller Stand: Blender-Export 21.4 MB → optimiert ca. 4.2 MB.

## Neu erzeugen mit Blender

`scripts/blender/css_bot_display_mouth.py` in Blender ausführen (importiert
das Meshy-Quellmodell, entfernt den gemalten Mund aus der Textur, matte
Schale, Decimate 0.4, Export nach `models-source/` – keine Shape Keys,
keine Clips). Danach `npm run optimize:model` + Build, siehe oben.
Das alte Rig-Skript `css_bot_face_rig.py` (Morph-Variante) bleibt nur als
Referenz für Altmodelle.

Solange keine GLB vorhanden ist, zeigt die Komponente `CloudAssistantAvatar`
einen prozeduralen Platzhalter mit gleicher Mundsteuerung (kein 404-Crash).

Hinweis Git: Grosse GLB-Dateien ggf. via Git LFS verwalten oder nur die
optimierte `.web.glb` einchecken.
