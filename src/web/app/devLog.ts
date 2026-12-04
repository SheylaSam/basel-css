/**
 * Integrierter Dev-Mode: nachvollziehbare Logs & Fehler im Frontend.
 *
 * - Ringpuffer (max. 300 Einträge) mit Level, Scope, Zeit + Detaildaten.
 * - Fängt console.*, window.onerror, unhandledrejection und
 *   Ressourcen-Fehler (z. B. fehlgeschlagene Modell-/Datei-Loads) ab.
 * - Die Aufzeichnung läuft immer (günstig, begrenzt); das Panel dazu
 *   wird nur im Dev-Mode gezeigt – Fehler von *vor* dem Öffnen sind
 *   also trotzdem sichtbar.
 * - Aktivierung: ?dev=1 in der URL oder localStorage "css-voice-dev"="1",
 *   umschaltbar per Button / Ctrl+Shift+D (siehe App.tsx).
 */

export type LogLevel = "debug" | "info" | "warn" | "error";

export type LogEntry = {
  id: number;
  /** Wanduhrzeit als ISO-String. */
  time: string;
  /** Millisekunden seit Installations-/Seitenstart. */
  elapsedMs: number;
  level: LogLevel;
  scope: string;
  message: string;
  /** JSON-sicher serialisiertes Detail (gekürzt), falls vorhanden. */
  detail?: string;
};

const MAX_ENTRIES = 300;
const MAX_DETAIL_LENGTH = 4000;
export const DEV_STORAGE_KEY = "css-voice-dev";

const startedAt = Date.now();
let nextId = 1;
let entries: LogEntry[] = [];
const listeners = new Set<(entries: LogEntry[]) => void>();
let capturing = false;

function notify() {
  const snapshot = [...entries];
  listeners.forEach((listener) => listener(snapshot));
}

/** Macht beliebige Werte JSON-sicher und kürzt lange Ausgaben. */
export function serializeDetail(value: unknown): string | undefined {
  if (value === undefined) return undefined;
  let text: string;
  try {
    if (value instanceof Error) {
      text = `${value.name}: ${value.message}${value.stack ? `\n${value.stack}` : ""}`;
    } else if (typeof value === "string") {
      text = value;
    } else {
      const seen = new WeakSet<object>();
      text = JSON.stringify(
        value,
        (_key, val: unknown) => {
          if (val instanceof Error)
            return { name: val.name, message: val.message, stack: val.stack };
          if (typeof val === "bigint") return `${val}n`;
          if (typeof val === "function") return `[function ${val.name || "anonymous"}]`;
          if (val && typeof val === "object") {
            if (seen.has(val)) return "[circular]";
            seen.add(val);
          }
          return val;
        },
        2,
      );
    }
  } catch {
    text = String(value);
  }
  return text.length > MAX_DETAIL_LENGTH
    ? `${text.slice(0, MAX_DETAIL_LENGTH)}… [gekürzt]`
    : text;
}

/** Einen Eintrag in den Puffer schreiben (ohne Console-Ausgabe). */
export function devLog(
  level: LogLevel,
  scope: string,
  message: string,
  detail?: unknown,
) {
  const entry: LogEntry = {
    id: nextId++,
    time: new Date().toISOString(),
    elapsedMs: Date.now() - startedAt,
    level,
    scope,
    message,
    detail: serializeDetail(detail),
  };
  entries = [...entries.slice(-(MAX_ENTRIES - 1)), entry];
  notify();
  return entry;
}

/** Bequemer Scoped-Logger, z. B. `const log = createLogger("avatar")`. */
export function createLogger(scope: string) {
  return {
    debug: (message: string, detail?: unknown) => devLog("debug", scope, message, detail),
    info: (message: string, detail?: unknown) => devLog("info", scope, message, detail),
    warn: (message: string, detail?: unknown) => devLog("warn", scope, message, detail),
    error: (message: string, detail?: unknown) => devLog("error", scope, message, detail),
  };
}

export function getLogEntries() {
  return [...entries];
}

export function clearLogEntries() {
  entries = [];
  notify();
}

/** Auf neue Einträge hören; gibt die Abmelde-Funktion zurück. */
export function subscribeLog(listener: (entries: LogEntry[]) => void) {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

/** Zähler für Badges, z. B. Fehlerzahl am Dev-Button. */
export function countByLevel(list: LogEntry[]) {
  return {
    total: list.length,
    debug: list.filter((e) => e.level === "debug").length,
    info: list.filter((e) => e.level === "info").length,
    warn: list.filter((e) => e.level === "warn").length,
    error: list.filter((e) => e.level === "error").length,
  };
}

/** Ist der Dev-Mode laut URL/localStorage gewünscht? */
export function devModeRequested(): boolean {
  try {
    const params = new URLSearchParams(window.location.search);
    if (params.get("dev") === "1") return true;
    if (params.get("dev") === "0") return false;
    return window.localStorage.getItem(DEV_STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

export function persistDevMode(enabled: boolean) {
  try {
    window.localStorage.setItem(DEV_STORAGE_KEY, enabled ? "1" : "0");
  } catch {
    /* privater Modus o. Ä. – Toggle wirkt dann nur für die Sitzung */
  }
}

/**
 * Console + globale Fehler in den Puffer spiegeln. Idempotent:
 * Mehrfachaufruf (StrictMode) installiert die Hooks nur einmal.
 * Originale Console bleibt erhalten – Dev-Ausgaben erscheinen
 * weiterhin in den Browser-DevTools.
 */
export function installGlobalCapture() {
  if (capturing || typeof window === "undefined") return;
  capturing = true;

  const levels: [string, LogLevel][] = [
    ["log", "info"],
    ["info", "info"],
    ["debug", "debug"],
    ["warn", "warn"],
    ["error", "error"],
  ];
  const mutableConsole = console as unknown as Record<
    string,
    (...args: unknown[]) => void
  >;
  for (const [method, level] of levels) {
    const original = mutableConsole[method].bind(console);
    mutableConsole[method] = (...args: unknown[]) => {
      original(...args);
      const [first, ...rest] = args;
      devLog(
        level,
        "console",
        typeof first === "string" ? first : serializeDetail(first) ?? String(first),
        rest.length ? rest : undefined,
      );
    };
  }

  window.addEventListener("error", (event) => {
    // Capture-Phase erwischt auch Ressourcen-Fehler (kein message-Feld).
    if (event.message) {
      devLog("error", "window", event.message, {
        source: event.filename,
        line: event.lineno,
        column: event.colno,
        error: event.error,
      });
    }
  });
  window.addEventListener(
    "error",
    (event) => {
      const target = event.target as (EventTarget & { src?: string; href?: string }) | null;
      const url = target?.src ?? target?.href;
      if (url) devLog("error", "resource", `Ressource fehlgeschlagen: ${url}`);
    },
    true,
  );
  window.addEventListener("unhandledrejection", (event) => {
    devLog("error", "promise", "Unbehandelte Promise-Ablehnung", event.reason);
  });

  devLog("info", "dev", "Log-Aufzeichnung aktiv (console, Fehler, Ressourcen).");
}
