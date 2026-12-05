#!/usr/bin/env node
/**
 * `npm run dev`: Sprachserver (Port 8765) und Vite (Port 5180) zusammen.
 *
 * - Läuft auf 8765 schon ein Server, wird er mitbenutzt statt doppelt gestartet.
 * - Mit src/core wird der echte Core verwendet (core:answer, liest .env selbst),
 *   sonst Demo-Antworten. `npm run dev -- --demo` erzwingt den Demo-Modus.
 * - Fehlt die Python-Umgebung, richtet `run.py --setup-only` sie einmalig ein.
 * - Ctrl+C beendet beide Prozesse.
 *
 * Nur das Frontend: `npm run dev:web`.
 */
import { spawn, spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import net from "node:net";
import path from "node:path";
import { fileURLToPath } from "node:url";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const ROOT = path.resolve(WEB, "../..");
const VOICE = path.join(ROOT, "src", "voice");
const PYTHON = path.join(VOICE, ".venv", "bin", "python");
const TTS = path.join(VOICE, ".models", "de_DE-thorsten-medium.onnx");
// Optionen per `npm run dev -- --asr medium --demo` (keine neuen Umgebungsvariablen, struktur.md Regel 2).
const args = process.argv.slice(2);
const option = (name, fallback) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const PORT = 8765; // fest, wie der Standard von voice.server und der Proxy in vite.config.ts
const ASR = option("asr", "small");
// Apertus CSS V2 über den SSH-Tunnel: `npm run dev -- --apertus-v2 http://127.0.0.1:18800`.
const APERTUS_V2 = option("apertus-v2", "");
const DEMO = args.includes("--demo");

const color = { voice: "\x1b[35m", web: "\x1b[36m", dev: "\x1b[33m", reset: "\x1b[0m" };
const log = (name, text) => {
  for (const line of String(text).split(/\r?\n/)) {
    if (line.trim()) console.log(`${color[name]}[${name}]${color.reset} ${line}`);
  }
};

function portInUse(port) {
  return new Promise((resolve) => {
    const socket = net.connect({ host: "127.0.0.1", port });
    socket.once("connect", () => {
      socket.destroy();
      resolve(true);
    });
    socket.once("error", () => resolve(false));
  });
}

const children = [];
let stopping = false;

function run(name, command, args, options = {}) {
  const child = spawn(command, args, { stdio: ["ignore", "pipe", "pipe"], ...options });
  child.on("error", (error) => {
    if (stopping) return;
    log("dev", `${name} konnte nicht gestartet werden: ${error.message}`);
    stop(1);
  });
  child.stdout.on("data", (data) => log(name, data));
  child.stderr.on("data", (data) => log(name, data));
  child.on("exit", (code, signal) => {
    if (stopping) return;
    log("dev", `${name} beendet (${signal ?? code}). Stoppe alles.`);
    stop(code ?? 1);
  });
  children.push(child);
  return child;
}

function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  for (const child of children) if (child.exitCode === null) child.kill("SIGTERM");
  setTimeout(() => process.exit(code), 1500).unref();
}
process.on("SIGINT", () => stop(0));
process.on("SIGTERM", () => stop(0));

if (!existsSync(path.join(WEB, "node_modules", ".bin", "vite"))) {
  log("dev", "Installiere die Frontend-Abhängigkeiten einmalig (npm ci) …");
  const install = spawnSync("npm", ["ci"], { cwd: WEB, stdio: "inherit" });
  if (install.status !== 0) process.exit(install.status ?? 1);
}

if (await portInUse(PORT)) {
  log("dev", `Auf Port ${PORT} läuft schon ein Sprachserver – wird mitbenutzt.`);
  log("dev", "Hinweis: Er läuft mit seinem eigenen Stand. Für neuen Servercode ihn beenden und npm run dev neu starten.");
} else {
  if (!existsSync(PYTHON) || !existsSync(TTS)) {
    log("dev", "Richte die Python-Umgebung und die Stimme einmalig ein …");
    const setup = spawnSync("python3", [path.join(VOICE, "run.py"), "--setup-only"], { stdio: "inherit" });
    if (setup.status !== 0) {
      log("dev", "Einrichtung fehlgeschlagen. Nur das Frontend: npm run dev:web");
      process.exit(setup.status ?? 1);
    }
  }
  const hasCore = existsSync(path.join(ROOT, "src", "core", "__init__.py"));
  const useCore = hasCore && !DEMO;
  if (!hasCore) log("dev", "Kein src/core auf diesem Branch – Sprachserver gibt Demo-Antworten.");
  else if (useCore && !existsSync(path.join(ROOT, ".env")))
    log("dev", "Achtung: .env fehlt im Repo-Root – der Core kann das Sprachmodell nicht erreichen.");
  log("dev", `Starte Sprachserver auf ${PORT} (${useCore ? "Core" : "Demo"}, Whisper ${ASR}) …`);
  run(
    "voice",
    PYTHON,
    [
      "-m", "voice.server",
      "--asr-model", ASR,
      "--tts-model", TTS,
      "--port", String(PORT),
      ...(useCore ? ["--core", "core:answer"] : ["--demo"]),
      ...(useCore && APERTUS_V2 ? ["--apertus-v2", APERTUS_V2] : []),
    ],
    { cwd: ROOT, env: { ...process.env, PYTHONPATH: path.join(ROOT, "src"), PYTHONUNBUFFERED: "1" } },
  );
}

run("web", path.join(WEB, "node_modules", ".bin", "vite"), ["--host", "127.0.0.1"], {
  cwd: WEB,
  env: { ...process.env, FORCE_COLOR: "1" },
});
log("dev", "Oberfläche: http://127.0.0.1:5180  ·  Ctrl+C beendet alles.");
