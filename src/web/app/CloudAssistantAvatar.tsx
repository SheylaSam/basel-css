import {
  Component,
  Suspense,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useAnimations, useGLTF } from "@react-three/drei";
import { MeshoptDecoder } from "meshoptimizer";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { attachDisplayMouth, type DisplayMouth } from "./displayMouth";

/**
 * 3D-Avatar «CSS-Bot» mit sprechendem Mund.
 *
 * Aktuelles Modell (schwebender Kopf): KEINE Morph Targets. Der Mund ist ein
 * Display-Element, das `displayMouth.ts` als Pixel auf den Bildschirm zeichnet
 * (Shader-Projektion, keine Geometrie-Verformung). Die Abschnitte unten zu
 * Morph Targets gelten nur für ältere Modelle mit mouthOpen/mouthClose.
 *
 * Modellvertrag (siehe public/models/README.md):
 *  - 1 Mesh «CloudAssistant», KEINE Morph Targets, keine Animationen,
 *    Front Richtung +Z, zentriert. Das Gesicht verformt sich nie.
 *  - Display-Mund (`displayMouth.ts`/`useDisplayMouth`): Mund als Pixel,
 *    Ruhe = Lächeln, Öffnung folgt dem Audio-Pegel (sonst Hüllkurve).
 *  - Augen/Brauen statisch in der Textur, keine Blinzel-Animation.
 *  - Der Morph-Abschnitt unten (useMouthControl) ist nur Rückfall für
 *    alte Modelle mit mouthOpen/mouthClose (+ Clip «Talk»).
 *
 * Mundsteuerung aktuell: Display-Pixel (siehe oben). Nur für Altmodelle
 * mit Morph Targets schreibt `useMouthControl` auf die Gewichte:
 *  a) Audio-Lip-Sync (Priorität): RMS/`level` pro Frame, geglättet
 *     (Attack ~40 ms, Release ~120 ms), Indizes aus `morphTargetDictionary`.
 *  b) Sonst Clip «Talk» loopen, bei `speaking=false` fadeOut + Reset auf 0.
 * Beide Wege schreiben nie gleichzeitig; beim Display-Modell ist der
 * Morph-Weg inaktiv (`rig === null`).
 *
 * Fehlt die GLB-Datei noch, rendert ein prozeduraler Platzhalter mit
 * gleicher Mundlogik – die Komponente crasht nie wegen 404.
 */

export type CloudAssistantAvatarProps = {
  /** Spricht der Assistent gerade? Steuert Mund + Talk-Fallback. */
  speaking: boolean;
  /**
   * Bereits gemessener Wiedergabepegel 0..1 (z. B. `playbackLevel` aus
   * useConversation / Speaker-Analyser in audio.ts). Definiert = Audioquelle
   * vorhanden → Weg a). `undefined` = keine Audioquelle → Weg b).
   */
  level?: number;
  /**
   * Optionales eigenes Audio-Element (z. B. Demo «Sprechen testen»).
   * Die Komponente erzeugt dafür einen eigenen AnalyserNode. Spielt das
   * Element gerade, hat es Vorrang vor `level`. Nicht mit einem Element
   * kombinieren, an dem bereits ein MediaElementSource hängt (Speaker).
   */
  audioElement?: HTMLAudioElement | null;
  /** Fertiger AnalyserNode der TTS-Ausgabe – hat höchste Priorität. */
  analyserNode?: AnalyserNode | null;
  /** Standard: optimierte Datei, siehe public/models/README.md. */
  modelUrl?: string;
  className?: string;
  /** Modellstatus für Dev-Mode/Logging: lädt, echtes GLB oder Platzhalter. */
  onStatus?: (status: "loading" | "gltf" | "fallback") => void;
};

const DEFAULT_MODEL_URL = "/models/CloudAssistant_talking.web.glb";
// Download sofort anstossen (parallel zum Rendern); der Loader nutzt
// danach dieselbe URL und liest aus dem HTTP-Cache.
useGLTF.preload(DEFAULT_MODEL_URL);
const TALK_CLIP = "Talk";
const MOUTH_OPEN = "mouthOpen";
const MOUTH_CLOSE = "mouthClose";
/** Verstärkung RMS → Mundöffnung; per Prop/Datensatz kalibrierbar. */
const LIP_SYNC_GAIN = 1.9;
const ATTACK_S = 0.04;
const RELEASE_S = 0.12;

/** Blinzeln (Display-Pixel): Pause zwischen Lidschlägen und Dauer eines Lidschlags in s. */
const BLINK_MIN_GAP_S = 2.2;
const BLINK_MAX_GAP_S = 5.5;
const BLINK_DURATION_S = 0.2;

function clamp01(value: number) {
  return Math.min(1, Math.max(0, value));
}

/** RMS-Lautstärke 0..1 aus einem AnalyserNode (Zeitbereich). */
function analyserRms(analyser: AnalyserNode, buffer: Uint8Array<ArrayBuffer>) {
  analyser.getByteTimeDomainData(buffer);
  let sum = 0;
  for (let i = 0; i < buffer.length; i++) {
    const v = (buffer[i] - 128) / 128;
    sum += v * v;
  }
  return Math.sqrt(sum / buffer.length);
}

/** Glättung mit getrennter Attack-/Release-Zeitkonstante. */
function smoothLevel(current: number, target: number, delta: number) {
  const tau = target > current ? ATTACK_S : RELEASE_S;
  return current + (target - current) * (1 - Math.exp(-delta / tau));
}

function usePrefersReducedMotion() {
  const [reduced, setReduced] = useState(
    () =>
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  useEffect(() => {
    const query = window.matchMedia("(prefers-reduced-motion: reduce)");
    const onChange = () => setReduced(query.matches);
    query.addEventListener("change", onChange);
    return () => query.removeEventListener("change", onChange);
  }, []);
  return reduced;
}

type MouthRig = {
  mesh: THREE.Mesh;
  openIndex: number;
  closeIndex: number;
};

function findMouthRig(scene: THREE.Object3D): MouthRig | null {
  let rig: MouthRig | null = null;
  scene.traverse((object) => {
    if (rig) return;
    const mesh = object as THREE.Mesh;
    const dict = mesh.morphTargetDictionary;
    if (!mesh.isMesh || !dict || !mesh.morphTargetInfluences) return;
    if (MOUTH_OPEN in dict && MOUTH_CLOSE in dict) {
      rig = {
        mesh,
        openIndex: dict[MOUTH_OPEN],
        closeIndex: dict[MOUTH_CLOSE],
      };
    }
  });
  return rig;
}

function resetMouth(rig: MouthRig | null) {
  if (!rig?.mesh.morphTargetInfluences) return;
  rig.mesh.morphTargetInfluences[rig.openIndex] = 0;
  rig.mesh.morphTargetInfluences[rig.closeIndex] = 0;
}

type SharedMouthState = {
  speaking: boolean;
  level?: number;
  analyserNode?: AnalyserNode | null;
  audioElement?: HTMLAudioElement | null;
  elementAnalyser: React.RefObject<AnalyserNode | null>;
  reducedMotion: boolean;
};

/**
 * Per-Frame-Mundlogik für das echte Modell.
 * Gibt zurück, ob Weg a) aktiv ist – dann darf der Talk-Clip nicht schreiben.
 */
function useMouthControl(
  rig: MouthRig | null,
  talkAction: THREE.AnimationAction | null,
  state: SharedMouthState,
) {
  const smoothed = useRef(0);
  const buffer = useRef(new Uint8Array(512) as Uint8Array<ArrayBuffer>);
  const stateRef = useRef(state);
  stateRef.current = state;

  // Talk-Clip (Weg b) starten/stoppen – nur ohne Audioquelle.
  // Abhängigkeit ist nur das boolesche Vorhandensein einer Quelle, nicht
  // der Pegelwert (der ändert sich pro Frame und würde fadeOut triggern).
  const hasAudioSource =
    state.analyserNode != null ||
    state.level !== undefined ||
    state.audioElement != null;
  useEffect(() => {
    if (!talkAction) return;
    if (state.speaking && !hasAudioSource) {
      talkAction.reset().setLoop(THREE.LoopRepeat, Infinity).fadeIn(0.15).play();
    } else {
      talkAction.fadeOut(0.2);
      const timer = setTimeout(() => {
        talkAction.stop();
        if (!hasAudioSource) resetMouth(rig);
      }, 220);
      return () => clearTimeout(timer);
    }
  }, [state.speaking, hasAudioSource, rig, talkAction]);

  useFrame((_, delta) => {
    if (!rig?.mesh.morphTargetInfluences) return;
    const s = stateRef.current;
    const elementPlaying =
      s.audioElement != null && !s.audioElement.paused && !s.audioElement.ended;
    const analyser = s.analyserNode ?? (elementPlaying ? s.elementAnalyser.current : null);
    const hasAudio = analyser != null || s.level !== undefined || elementPlaying;

    if (!s.speaking) {
      // Neutralzustand: beide Gewichte 0 (Talk faded parallel aus).
      smoothed.current = 0;
      if (!talkAction?.isRunning()) resetMouth(rig);
      return;
    }
    if (!hasAudio) return; // Weg b): Talk-Clip schreibt die Gewichte.

    // Weg a): RMS → glätten → Morph-Gewichte.
    let raw = 0;
    if (analyser) raw = analyserRms(analyser, buffer.current);
    else if (s.level !== undefined) raw = clamp01(s.level);
    // `level` aus audio.ts ist schon RMS×Faktor; Analyser-RMS hier skalieren.
    const target = analyser ? clamp01(raw * 4) : raw;
    smoothed.current = smoothLevel(smoothed.current, target, Math.min(delta, 0.05));
    const levelNow = smoothed.current;
    rig.mesh.morphTargetInfluences[rig.openIndex] = clamp01(levelNow * LIP_SYNC_GAIN);
    rig.mesh.morphTargetInfluences[rig.closeIndex] = levelNow < 0.05 ? 0.3 : 0;
  });
}

/**
 * Display-Gesicht (reine Pixel-Animation): Hat das Modell keine Mund-Morph-Targets,
 * zeichnet `displayMouth.ts` den Mund auf das Display und lässt die Augen blinzeln. Öffnung aus Audio-Pegel,
 * sonst synthetische Hüllkurve während `speaking`. Keine Geometrie-Änderung.
 */
function useDisplayMouth(
  scene: THREE.Object3D,
  enabled: boolean,
  state: SharedMouthState,
) {
  const [mouth, setMouth] = useState<DisplayMouth | null>(null);
  useEffect(() => {
    if (!enabled) return;
    const attached = attachDisplayMouth(scene);
    setMouth(attached);
    return () => {
      attached?.dispose();
      setMouth(null);
    };
  }, [scene, enabled]);
  const smoothed = useRef(0);
  const buffer = useRef(new Uint8Array(512) as Uint8Array<ArrayBuffer>);
  const stateRef = useRef(state);
  stateRef.current = state;
  const blink = useRef({ next: 1.8, start: -1, pending: 0 });

  useFrame(({ clock }, delta) => {
    if (!mouth) return;
    const s = stateRef.current;
    const elementPlaying =
      s.audioElement != null && !s.audioElement.paused && !s.audioElement.ended;
    const analyser =
      s.analyserNode ?? (elementPlaying ? s.elementAnalyser.current : null);
    let target = 0;
    if (s.speaking) {
      if (analyser) target = clamp01(analyserRms(analyser, buffer.current) * 4);
      else if (s.level !== undefined) target = clamp01(s.level);
      else {
        const t = clock.getElapsedTime();
        target = 0.3 + 0.45 * Math.abs(Math.sin(t * 5.2) * Math.sin(t * 1.7 + 1));
      }
    }
    smoothed.current = s.speaking
      ? smoothLevel(smoothed.current, target, Math.min(delta, 0.05))
      : smoothLevel(smoothed.current, 0, Math.min(delta, 0.05));
    mouth.setOpenness(clamp01(smoothed.current * LIP_SYNC_GAIN));

    // Blinzeln: alle 2.2–5.5 s, ab und zu doppelt. Reine Display-Pixel.
    const t = clock.getElapsedTime();
    const b = blink.current;
    if (b.start < 0 && t >= b.next) b.start = t;
    let closed = 0;
    if (b.start >= 0) {
      const p = (t - b.start) / BLINK_DURATION_S;
      if (p >= 1) {
        b.start = -1;
        if (b.pending > 0) {
          b.pending -= 1;
          b.next = t + 0.12;
        } else {
          if (Math.random() < 0.18) b.pending = 1;
          b.next = t + BLINK_MIN_GAP_S + Math.random() * (BLINK_MAX_GAP_S - BLINK_MIN_GAP_S);
        }
      } else {
        // schnell zu (40 %), etwas langsamer auf (60 %)
        closed = p < 0.4 ? p / 0.4 : 1 - (p - 0.4) / 0.6;
      }
    }
    mouth.setBlink(closed);
  });
}

/**
 * Lokale Studio-Environment (kein Download) für das PBR-Material:
 * Der weisse Kopf bekommt weiche Reflexe, das dunkle Display bleibt
 * dunkel und die cyan Gesichtslinien aus der Basisfarb-Textur lesbar.
 * Bewusst kein emissiveMap auf der Basistextur: Kopf und Display teilen
 * sich ein Material – der weisse Kopf würde sonst mitstrahlen.
 */
function StudioEnvironment() {
  const gl = useThree((state) => state.gl);
  const scene = useThree((state) => state.scene);
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04);
    scene.environment = env.texture;
    scene.environmentIntensity = 0.45;
    return () => {
      scene.environment = null;
      env.texture.dispose();
      pmrem.dispose();
    };
  }, [gl, scene]);
  return null;
}

/**
 * Hält den Kopf ganz im Bild: Die Kamera-fov ist vertikal, darum würde ein
 * schmales, hohes Feld (Vollfenster-Widget) den Kopf seitlich abschneiden.
 * Unter dem Seitenverhältnis FIT_ASPECT rückt die Kamera so weit zurück,
 * dass die sichtbare Breite gleich bleibt.
 */
const CAMERA_DISTANCE = 4.2;
const FIT_ASPECT = 0.95;
function FitCamera() {
  const camera = useThree((state) => state.camera);
  const width = useThree((state) => state.size.width);
  const height = useThree((state) => state.size.height);
  useEffect(() => {
    if (!width || !height) return;
    const aspect = width / height;
    camera.position.z = CAMERA_DISTANCE * Math.max(1, FIT_ASPECT / aspect);
    camera.updateProjectionMatrix();
  }, [camera, width, height]);
  return null;
}

function ModelScene({
  url,
  reducedMotion,
  onReady,
  ...mouthState
}: SharedMouthState & { url: string; onReady?: () => void }) {
  const group = useRef<THREE.Group>(null);
  const gltf = useGLTF(url, false, true, (loader) => {
    // Optimierte Datei nutzt meshopt-Kompression (siehe optimize:model).
    (loader as { setMeshoptDecoder?: (d: unknown) => void }).setMeshoptDecoder?.(
      MeshoptDecoder,
    );
  });
  const rig = useMemo(() => findMouthRig(gltf.scene), [gltf.scene]);
  const onReadyRef = useRef(onReady);
  onReadyRef.current = onReady;
  useEffect(() => {
    onReadyRef.current?.();
  }, [gltf]);
  const { actions } = useAnimations(gltf.animations, group);
  const talkAction = actions[TALK_CLIP] ?? null;
  useMouthControl(rig, talkAction, { ...mouthState, reducedMotion });
  // Mund nur über Display-Pixel, wenn das Modell keine Mund-Morph-Targets hat.
  useDisplayMouth(gltf.scene, !rig, { ...mouthState, reducedMotion });

  useEffect(() => {
    if (!rig && import.meta.env.DEV)
      console.info(
        "[CloudAssistant] Keine Mund-Morph-Targets – Display-Mund (Pixel) aktiv.",
      );
  }, [rig]);

  // Leichte Idle-Bewegung (Schweben/Atmen), kein Mund. Aus bei Reduced Motion.
  useFrame(({ clock }) => {
    const g = group.current;
    if (!g || reducedMotion) return;
    const t = clock.getElapsedTime();
    g.position.y = Math.sin(t * 1.15) * 0.045;
    g.rotation.y = Math.sin(t * 0.45) * 0.06;
    const breathe = 1 + Math.sin(t * 1.15) * 0.012;
    g.scale.setScalar(breathe);
  });

  return (
    <group ref={group}>
      {/* Kamera blickt von +Z auf die Front (+Z) des Modells. Das Modell
          ist um den Ursprung zentriert (per Bounding Box geprüft). */}
      <primitive object={gltf.scene} />
    </group>
  );
}

/** Prozeduraler Bot-Platzhalter, solange die GLB (noch) fehlt – gleiche Mundlogik. */
function FallbackAvatar({
  speaking,
  level,
  analyserNode,
  audioElement,
  elementAnalyser,
  reducedMotion,
}: SharedMouthState) {
  const group = useRef<THREE.Group>(null);
  const mouth = useRef<THREE.Mesh>(null);
  const smoothed = useRef(0);
  const buffer = useRef(new Uint8Array(512) as Uint8Array<ArrayBuffer>);
  const stateRef = useRef({ speaking, level, analyserNode, audioElement });
  stateRef.current = { speaking, level, analyserNode, audioElement };

  useFrame(({ clock }, delta) => {
    const s = stateRef.current;
    const elementPlaying =
      s.audioElement != null && !s.audioElement.paused && !s.audioElement.ended;
    const analyser =
      s.analyserNode ?? (elementPlaying ? elementAnalyser.current : null);
    let target = 0;
    if (s.speaking) {
      if (analyser) target = clamp01(analyserRms(analyser, buffer.current) * 4);
      else if (s.level !== undefined) target = clamp01(s.level);
      else {
        // Kein Audio: synthetische Hüllkurve als Talk-Ersatz.
        const t = clock.getElapsedTime();
        target = 0.3 + 0.45 * Math.abs(Math.sin(t * 5.2) * Math.sin(t * 1.7 + 1));
      }
    }
    smoothed.current = s.speaking
      ? smoothLevel(smoothed.current, target, Math.min(delta, 0.05))
      : 0;
    const open = clamp01(smoothed.current * LIP_SYNC_GAIN);
    if (mouth.current) {
      mouth.current.scale.set(1, Math.max(0.12, open), 1);
      const mat = mouth.current.material as THREE.MeshStandardMaterial;
      mat.opacity = 0.25 + open * 0.75;
    }
    const g = group.current;
    if (g && !reducedMotion) {
      const t = clock.getElapsedTime();
      g.position.y = Math.sin(t * 1.15) * 0.045;
      g.rotation.y = Math.sin(t * 0.45) * 0.06;
    }
  });

  return (
    <group ref={group}>
      {/* Einfacher Bot-Platzhalter (Kopf + Display), Mund öffnet sich mit dem Pegel. */}
      <mesh position={[0, 0.05, 0]}>
        <sphereGeometry args={[0.72, 40, 28]} />
        <meshStandardMaterial color="#5fb3ac" roughness={0.55} />
      </mesh>
      <mesh position={[-0.52, -0.08, 0.08]}>
        <sphereGeometry args={[0.48, 32, 24]} />
        <meshStandardMaterial color="#4aa89f" roughness={0.6} />
      </mesh>
      <mesh position={[0.52, -0.08, 0.08]}>
        <sphereGeometry args={[0.48, 32, 24]} />
        <meshStandardMaterial color="#4aa89f" roughness={0.6} />
      </mesh>
      <mesh position={[-0.28, 0.22, 0.62]}>
        <sphereGeometry args={[0.07, 16, 12]} />
        <meshStandardMaterial color="#132f3e" roughness={0.4} />
      </mesh>
      <mesh position={[0.28, 0.22, 0.62]}>
        <sphereGeometry args={[0.07, 16, 12]} />
        <meshStandardMaterial color="#132f3e" roughness={0.4} />
      </mesh>
      <mesh ref={mouth} position={[0, -0.22, 0.66]} rotation={[0.2, 0, 0]}>
        <sphereGeometry args={[0.16, 24, 16]} />
        <meshStandardMaterial color="#3d1f16" roughness={0.5} transparent />
      </mesh>
    </group>
  );
}

class CanvasBoundary extends Component<
  { fallback: ReactNode; children: ReactNode; onError?: () => void },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  componentDidCatch(error: unknown) {
    if (import.meta.env.DEV)
      console.warn("[CloudAssistant] Modell-Laden fehlgeschlagen:", error);
    this.props.onError?.();
  }
  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}

/** Eigenen Analyser für das Demo-Audio-Element aufbauen (Weg a). */
function useElementAnalyser(element: HTMLAudioElement | null | undefined) {
  const ref = useRef<AnalyserNode | null>(null);
  useEffect(() => {
    if (!element) {
      ref.current = null;
      return;
    }
    let context: AudioContext | undefined;
    try {
      context = new AudioContext();
      const source = context.createMediaElementSource(element);
      const analyser = context.createAnalyser();
      analyser.fftSize = 512;
      source.connect(analyser);
      analyser.connect(context.destination);
      ref.current = analyser;
      void context.resume().catch(() => {});
    } catch {
      // Element hängt schon an einem MediaElementSource (z. B. Speaker):
      // dann liefert `level` den Pegel – kein zweiter Source möglich.
      ref.current = null;
    }
    return () => {
      ref.current = null;
      void context?.close().catch(() => {});
    };
  }, [element]);
  return ref;
}

/**
 * Wiederverwendbarer 3D-Avatar. Lazy: Die GLB wird erst geprüft/geladen,
 * wenn die Komponente sichtbar ist; Rendern pausiert ausserhalb des
 * Viewports und bei verstecktem Tab (frameloop).
 */
export function CloudAssistantAvatar({
  speaking,
  level,
  audioElement,
  analyserNode,
  modelUrl,
  className,
  onStatus,
}: CloudAssistantAvatarProps) {
  const reducedMotion = usePrefersReducedMotion();
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  const url = modelUrl ?? DEFAULT_MODEL_URL;

  const modelStatus = failed ? "fallback" : ready ? "gltf" : "loading";
  const onStatusRef = useRef(onStatus);
  onStatusRef.current = onStatus;
  useEffect(() => {
    onStatusRef.current?.(modelStatus);
  }, [modelStatus]);
  const elementAnalyser = useElementAnalyser(audioElement);
  const wrapRef = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(true);
  // Optimistisch starten (erster Frame sofort); der Observer pausiert,
  // sobald der Avatar wirklich ausserhalb des Viewports liegt.
  const [inViewport, setInViewport] = useState(true);

  useEffect(() => {
    const onVisibility = () => setVisible(!document.hidden);
    document.addEventListener("visibilitychange", onVisibility);
    return () => document.removeEventListener("visibilitychange", onVisibility);
  }, []);

  useEffect(() => {
    const node = wrapRef.current;
    if (!node || typeof IntersectionObserver === "undefined") {
      setInViewport(true);
      return;
    }
    const observer = new IntersectionObserver(
      ([entry]) => setInViewport(entry.isIntersecting),
      { rootMargin: "80px" },
    );
    observer.observe(node);
    return () => observer.disconnect();
  }, []);

  const shared: SharedMouthState = {
    speaking,
    level,
    analyserNode,
    audioElement,
    elementAnalyser,
    reducedMotion,
  };
  const fallback = <FallbackAvatar {...shared} />;
  const active = visible && inViewport;
  const shown = ready || failed;

  return (
    <div
      ref={wrapRef}
      className={className ?? "cloud-assistant-avatar"}
      role="img"
      aria-label={
        speaking ? "3D-Assistent spricht gerade" : "3D-Assistent ist bereit"
      }
      data-speaking={speaking || undefined}
      data-model={modelStatus}
      style={{
        opacity: shown ? 1 : 0,
        transition: reducedMotion ? "none" : "opacity 300ms ease",
      }}
    >
      <p className="sr-only" role="status" aria-live="polite">
        {failed
          ? "Assistent konnte nicht geladen werden"
          : ready
            ? ""
            : "Assistent wird geladen"}
      </p>
      <Canvas
        dpr={[1, 1.75]}
        frameloop={active ? "always" : "never"}
        camera={{ position: [0, 0.15, CAMERA_DISTANCE], fov: 34, near: 0.1, far: 40 }}
        gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }}
        style={{ background: "transparent" }}
      >
        <FitCamera />
        <StudioEnvironment />
        <ambientLight intensity={0.7} />
        <directionalLight position={[2.5, 3, 4]} intensity={1.4} />
        <directionalLight position={[-3, 1, -2]} intensity={0.35} />
        {/* Während des Ladens bleibt der Bereich leer; der
            FallbackAvatar kommt erst bei nachgewiesenem Ladefehler. */}
        <Suspense fallback={null}>
          {failed ? (
            fallback
          ) : (
            <CanvasBoundary fallback={fallback} onError={() => setFailed(true)}>
              <ModelScene url={url} onReady={() => setReady(true)} {...shared} />
            </CanvasBoundary>
          )}
        </Suspense>
      </Canvas>
    </div>
  );
}

export default CloudAssistantAvatar;
