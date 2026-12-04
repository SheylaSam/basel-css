/**
 * Prüft eine GLB auf den CSS-Bot-Vertrag. Zwei gültige Varianten:
 *  - Display-Mund (aktuell): keine Morph Targets, der Mund wird im Frontend
 *    als Pixel gezeichnet (app/displayMouth.ts)
 *  - Morph-Mund (älter): mouthOpen + mouthClose (mesh.extras.targetNames)
 * Aufruf: node scripts/verify-model.mjs [pfad-zur-glb]
 * Exit 1 bei Verletzung, damit optimize:model fehlschlägt.
 */
import { readFile } from "node:fs/promises";

const path = process.argv[2] ?? "public/models/CloudAssistant_talking.web.glb";
const buffer = await readFile(path);

if (buffer.toString("ascii", 0, 4) !== "glTF") {
  console.error(`✗ ${path}: keine GLB-Datei (Magic fehlt).`);
  process.exit(1);
}
const jsonLength = buffer.readUInt32LE(12);
const json = JSON.parse(buffer.toString("utf8", 20, 20 + jsonLength));

const targetNames = (json.meshes ?? []).flatMap(
  (mesh) => mesh.extras?.targetNames ?? [],
);
const animations = (json.animations ?? []).map((a) => a.name ?? "");

const meshCount = (json.meshes ?? []).length;
if (meshCount === 0) {
  console.error(`✗ ${path}: kein Mesh gefunden.`);
  process.exit(1);
}
const hasMorphMouth =
  targetNames.includes("mouthOpen") && targetNames.includes("mouthClose");
const mb = (buffer.length / 1e6).toFixed(1);
if (hasMorphMouth) {
  console.log(
    `✓ ${path}: Morph-Mund (mouthOpen/mouthClose)${animations.includes("Talk") ? " + Talk" : ""} (${mb} MB).`,
  );
} else if (targetNames.length === 0) {
  // CSS-Bot (schwebender Kopf): Mund wird im Frontend als Display-Pixel gezeichnet
  // (app/displayMouth.ts). Keine Morph Targets = keine Geometrie-Verformung, gewollt.
  console.log(`✓ ${path}: Display-Mund-Modell ohne Morph Targets (${mb} MB).`);
} else {
  console.error(
    `✗ ${path}: unvollständige Morph Targets (${targetNames.join(", ")}). Erwartet mouthOpen+mouthClose oder keine.`,
  );
  process.exit(1);
}
