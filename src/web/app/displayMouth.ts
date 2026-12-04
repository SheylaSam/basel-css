import * as THREE from "three";

/**
 * Display-Mund des CSS-Bots – reine Pixel-Animation, keine Geometrie.
 *
 * Der gemalte Mund ist aus der Basisfarb-Textur entfernt (Blender-Skript
 * `scripts/blender/css_bot_display_mouth.py`). Stattdessen zeichnet ein
 * 2D-Canvas den Mund, und ein Shader-Patch projiziert dieses Canvas planar
 * (Modell-XY, Blick von +Z) auf das Display. Die Vertices bleiben unberührt.
 *
 * Alle Koordinaten sind Modellkoordinaten des GLB (Y oben, +Z vorne).
 */

/** Fläche des Display-Munds (x0, y0, x1, y1), auf die das Canvas projiziert wird. */
export const MOUTH_RECT = { x0: -0.26, y0: -0.45, x1: 0.26, y1: -0.24 } as const;
/** Fläche, in der Reste der alten Textur zur Display-Farbe abgedunkelt werden. */
export const ERASE_RECT = { x0: -0.205, y0: -0.395, x1: 0.2, y1: -0.245 } as const;
/**
 * Bounding Box des Modells in Original-Koordinaten (Blender-Export).
 * Wird gebraucht, weil Kompression (meshopt/Quantisierung) die Vertex-Daten
 * umskalieren kann: Der Shader rechnet über die Geometrie-Box zurück.
 */
const MODEL_BOX = {
  min: [-0.95188, -0.72714, -0.67932],
  max: [0.95128, 0.72688, 0.67811],
} as const;
/** Nur Flächen vor dieser Tiefe gehören zum Display (Hinterkopf bleibt unberührt). */
const FRONT_Z = { from: 0.3, to: 0.4 } as const;

const SCREEN_COLOR = "#0a0b0b";
const MOUTH_COLOR = "#55f6fe";
const CANVAS_W = 512;
const CANVAS_H = 208;
/** Eigenleuchten des Munds, damit er wie die gemalten Augen wirkt. */
const MOUTH_GLOW = 0.55;

function toPx(x: number, y: number): [number, number] {
  return [
    ((x - MOUTH_RECT.x0) / (MOUTH_RECT.x1 - MOUTH_RECT.x0)) * CANVAS_W,
    ((MOUTH_RECT.y1 - y) / (MOUTH_RECT.y1 - MOUTH_RECT.y0)) * CANVAS_H,
  ];
}

/**
 * Zeichnet den Mund für eine Öffnung 0..1.
 * 0 = Ruhe-Lächeln wie im Originalbild, 1 = weit offen.
 */
export function drawMouth(ctx: CanvasRenderingContext2D, openness: number) {
  const o = Math.min(1, Math.max(0, openness));
  const hw = 0.156 * (1 - 0.08 * o);
  const cx = -0.002;
  const yc = -0.272 + 0.006 * o;
  const upperControl = -0.372 + 0.08 * o;
  const lowerControl = -0.462 - 0.08 * o;

  const [lx, ly] = toPx(cx - hw, yc);
  const [rx, ry] = toPx(cx + hw, yc);
  const [ux, uy] = toPx(cx, upperControl);
  const [bx, by] = toPx(cx, lowerControl);

  ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(lx, ly);
  ctx.quadraticCurveTo(ux, uy, rx, ry);
  ctx.quadraticCurveTo(bx, by, lx, ly);
  ctx.closePath();
  ctx.fillStyle = MOUTH_COLOR;
  ctx.strokeStyle = MOUTH_COLOR;
  ctx.lineWidth = 6;
  ctx.lineJoin = "round";
  ctx.shadowColor = "rgba(85, 246, 254, 0.85)";
  ctx.shadowBlur = 18;
  ctx.fill();
  ctx.stroke();
  ctx.restore();
}

export type DisplayMouth = {
  /** Neue Öffnung setzen; zeichnet nur neu, wenn sich der Wert merklich ändert. */
  setOpenness: (openness: number) => void;
  dispose: () => void;
};

/**
 * Hängt den Display-Mund an alle Mesh-Materialien der Szene.
 * Gibt null zurück, wenn kein Standard-Material gefunden wird.
 */
export function attachDisplayMouth(scene: THREE.Object3D): DisplayMouth | null {
  if (typeof document === "undefined") return null;
  const canvas = document.createElement("canvas");
  canvas.width = CANVAS_W;
  canvas.height = CANVAS_H;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.minFilter = THREE.LinearFilter;
  texture.generateMipmaps = false;

  const materials = new Set<THREE.MeshStandardMaterial>();
  const geomBox = new THREE.Box3();
  scene.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
    if (mesh.geometry.boundingBox) geomBox.union(mesh.geometry.boundingBox);
    const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const material of list) {
      if ((material as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
        materials.add(material as THREE.MeshStandardMaterial);
      }
    }
  });
  if (materials.size === 0) {
    texture.dispose();
    return null;
  }

  const uniforms = {
    uMouthMap: { value: texture },
    uMouthRect: {
      value: new THREE.Vector4(MOUTH_RECT.x0, MOUTH_RECT.y0, MOUTH_RECT.x1, MOUTH_RECT.y1),
    },
    uEraseRect: {
      value: new THREE.Vector4(ERASE_RECT.x0, ERASE_RECT.y0, ERASE_RECT.x1, ERASE_RECT.y1),
    },
    uFrontZ: { value: new THREE.Vector2(FRONT_Z.from, FRONT_Z.to) },
    uGeomMin: { value: geomBox.min.clone() },
    uGeomMax: { value: geomBox.max.clone() },
    uModelMin: { value: new THREE.Vector3(...MODEL_BOX.min) },
    uModelMax: { value: new THREE.Vector3(...MODEL_BOX.max) },
    uScreenColor: { value: new THREE.Color(SCREEN_COLOR) },
    uMouthGlow: { value: MOUTH_GLOW },
  };

  for (const material of materials) {
    material.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, uniforms);
      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          "#include <common>\nuniform vec3 uGeomMin;\nuniform vec3 uGeomMax;\nuniform vec3 uModelMin;\nuniform vec3 uModelMax;\nvarying vec3 vMouthObjPos;",
        )
        .replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\nvMouthObjPos = mix(uModelMin, uModelMax, (position - uGeomMin) / max(uGeomMax - uGeomMin, vec3(1e-6)));",
        );
      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
uniform sampler2D uMouthMap;
uniform vec4 uMouthRect;
uniform vec4 uEraseRect;
uniform vec2 uFrontZ;
uniform vec3 uScreenColor;
uniform float uMouthGlow;
varying vec3 vMouthObjPos;
float mouthBox(vec2 p, vec4 r, float f) {
  return smoothstep(r.x - f, r.x, p.x) * (1.0 - smoothstep(r.z, r.z + f, p.x))
       * smoothstep(r.y - f, r.y, p.y) * (1.0 - smoothstep(r.w, r.w + f, p.y));
}`,
        )
        .replace(
          "#include <map_fragment>",
          `#include <map_fragment>
float mouthFront = smoothstep(uFrontZ.x, uFrontZ.y, vMouthObjPos.z);
vec2 mouthP = vMouthObjPos.xy;
diffuseColor.rgb = mix(diffuseColor.rgb, uScreenColor, mouthFront * mouthBox(mouthP, uEraseRect, 0.015));
vec2 mouthUv = (mouthP - uMouthRect.xy) / (uMouthRect.zw - uMouthRect.xy);
vec4 mouthTexel = vec4(0.0);
if (mouthFront > 0.0 && mouthUv.x >= 0.0 && mouthUv.x <= 1.0 && mouthUv.y >= 0.0 && mouthUv.y <= 1.0) {
  mouthTexel = texture2D(uMouthMap, mouthUv);
}
float mouthAlpha = mouthTexel.a * mouthFront;
diffuseColor.rgb = mix(diffuseColor.rgb, mouthTexel.rgb, mouthAlpha);`,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
totalEmissiveRadiance += mouthTexel.rgb * mouthAlpha * uMouthGlow;`,
        );
    };
    material.customProgramCacheKey = () => "css-bot-display-mouth";
    material.needsUpdate = true;
  }

  let last = -1;
  const setOpenness = (openness: number) => {
    const o = Math.min(1, Math.max(0, openness));
    if (last >= 0 && Math.abs(o - last) < 0.01) return;
    last = o;
    drawMouth(ctx, o);
    texture.needsUpdate = true;
  };
  setOpenness(0);

  return {
    setOpenness,
    dispose: () => {
      texture.dispose();
      for (const material of materials) {
        material.onBeforeCompile = () => {};
        material.needsUpdate = true;
      }
    },
  };
}
