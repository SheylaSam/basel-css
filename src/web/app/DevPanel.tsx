import {
  Component,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import {
  clearLogEntries,
  countByLevel,
  createLogger,
  getLogEntries,
  subscribeLog,
  type LogEntry,
  type LogLevel,
} from "./devLog";

const log = createLogger("react");
const LEVELS: LogLevel[] = ["debug", "info", "warn", "error"];

function formatElapsed(ms: number) {
  const totalSeconds = ms / 1000;
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = (totalSeconds % 60).toFixed(1).padStart(4, "0");
  return minutes ? `+${minutes}m ${seconds}s` : `+${seconds}s`;
}

function entryLine(entry: LogEntry) {
  const base = `[${entry.time}] [${formatElapsed(entry.elapsedMs)}] [${entry.level.toUpperCase()}] [${entry.scope}] ${entry.message}`;
  return entry.detail ? `${base}\n  ${entry.detail.replace(/\n/g, "\n  ")}` : base;
}

/** Fehlergrenze: Rendern-Fehler landen im Log statt weisser Seite. */
export class DevErrorBoundary extends Component<
  { children: ReactNode },
  { error: Error | null }
> {
  state: { error: Error | null } = { error: null };
  static getDerivedStateFromError(error: Error) {
    return { error };
  }
  componentDidCatch(error: Error, info: unknown) {
    log.error(`Render-Fehler: ${error.message}`, { error, info });
  }
  render() {
    if (this.state.error) {
      return (
        <div className="dev-crash" role="alert">
          <strong>Die Oberfläche ist abgestürzt.</strong>
          <p>{this.state.error.message}</p>
          <p>
            Details stehen im Dev-Panel (Button «Dev» oben rechts oder
            Ctrl+Shift+D). Seite neu laden stellt den Zustand wieder her.
          </p>
          <button className="secondary-button" onClick={() => window.location.reload()}>
            Seite neu laden
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

/** Dev-Button mit Fehler-Badge für die Kopfzeile. */
export function DevToggleButton({
  open,
  onToggle,
}: {
  open: boolean;
  onToggle: () => void;
}) {
  const [entries, setEntries] = useState<LogEntry[]>(getLogEntries);
  useEffect(() => subscribeLog(setEntries), []);
  const counts = countByLevel(entries);
  return (
    <button
      className={`dev-toggle${open ? " is-open" : ""}`}
      onClick={onToggle}
      aria-pressed={open}
      aria-keyshortcuts="Control+Shift+D"
      title="Dev-Mode: Logs & Fehler (Ctrl+Shift+D)"
    >
      <code>&lt;/&gt;</code> Dev
      {counts.error > 0 && (
        <span className="dev-badge dev-badge-error" aria-label={`${counts.error} Fehler`}>
          {counts.error}
        </span>
      )}
      {counts.error === 0 && counts.warn > 0 && (
        <span className="dev-badge dev-badge-warn" aria-label={`${counts.warn} Warnungen`}>
          {counts.warn}
        </span>
      )}
    </button>
  );
}

export function DevPanel({
  open,
  onClose,
  context,
}: {
  open: boolean;
  onClose: () => void;
  /** Live-Kontext (Phase, Modellstatus, Pegel …) als Schlüssel/Wert. */
  context: Record<string, unknown>;
}) {
  const [entries, setEntries] = useState<LogEntry[]>(getLogEntries);
  const [levels, setLevels] = useState<Set<LogLevel>>(new Set(LEVELS));
  const [query, setQuery] = useState("");
  const [paused, setPaused] = useState(false);
  const [autoScroll, setAutoScroll] = useState(true);
  const [expanded, setExpanded] = useState<number | null>(null);
  const [copied, setCopied] = useState(false);
  const listRef = useRef<HTMLDivElement>(null);
  const pausedRef = useRef(paused);
  pausedRef.current = paused;

  useEffect(
    () =>
      subscribeLog((next) => {
        if (!pausedRef.current) setEntries(next);
      }),
    [],
  );

  useEffect(() => {
    if (open && autoScroll && listRef.current)
      listRef.current.scrollTop = listRef.current.scrollHeight;
  }, [entries, open, autoScroll]);

  const counts = countByLevel(entries);
  const scopes = useMemo(
    () => [...new Set(entries.map((entry) => entry.scope))].sort(),
    [entries],
  );
  const [scope, setScope] = useState("all");
  const visible = entries.filter(
    (entry) =>
      levels.has(entry.level) &&
      (scope === "all" || entry.scope === scope) &&
      (!query ||
        `${entry.scope} ${entry.message} ${entry.detail ?? ""}`
          .toLowerCase()
          .includes(query.toLowerCase())),
  );
  const lastError = [...entries].reverse().find((entry) => entry.level === "error");

  if (!open) return null;

  const asText = () => visible.map(entryLine).join("\n");
  async function copyLogs() {
    try {
      await navigator.clipboard.writeText(asText());
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      /* Clipboard verweigert – Download bleibt als Weg */
    }
  }
  function downloadLogs() {
    const payload = {
      exportedAt: new Date().toISOString(),
      userAgent: navigator.userAgent,
      context,
      entries: visible,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `css-voice-devlog-${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <section className="dev-panel" aria-label="Dev-Mode: Logs und Fehler">
      <header className="dev-panel-head">
        <strong>
          <code>&lt;/&gt;</code> Dev-Mode
        </strong>
        <span className="dev-counts">
          {counts.total} Einträge · {counts.error} Fehler · {counts.warn} Warnungen
        </span>
        <div className="dev-actions">
          <button onClick={() => setPaused((v) => !v)} aria-pressed={paused}>
            {paused ? "▶ Weiter" : "⏸ Pause"}
          </button>
          <button onClick={() => void copyLogs()}>{copied ? "✓ Kopiert" : "Kopieren"}</button>
          <button onClick={downloadLogs}>JSON ↓</button>
          <button
            onClick={() => {
              clearLogEntries();
              setEntries([]);
            }}
          >
            Leeren
          </button>
          <button onClick={onClose} aria-label="Dev-Panel schliessen">
            ✕
          </button>
        </div>
      </header>

      <div className="dev-context" aria-label="Aktueller Kontext">
        {Object.entries(context).map(([key, value]) => (
          <span key={key}>
            <em>{key}:</em> {String(value)}
          </span>
        ))}
        <span>
          <em>scopes:</em> {scopes.join(", ") || "–"}
        </span>
      </div>

      {lastError && (
        <p className="dev-last-error" role="alert">
          Letzter Fehler [{lastError.scope}] {lastError.message}
        </p>
      )}

      <div className="dev-filters">
        {LEVELS.map((level) => (
          <label key={level}>
            <input
              type="checkbox"
              checked={levels.has(level)}
              onChange={(event) =>
                setLevels((previous) => {
                  const next = new Set(previous);
                  if (event.target.checked) next.add(level);
                  else next.delete(level);
                  return next;
                })
              }
            />
            {level}
          </label>
        ))}
        <label>
          Scope{" "}
          <select value={scope} onChange={(event) => setScope(event.target.value)}>
            <option value="all">alle</option>
            {scopes.map((name) => (
              <option key={name} value={name}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Logs durchsuchen …"
          aria-label="Logs durchsuchen"
        />
        <label>
          <input
            type="checkbox"
            checked={autoScroll}
            onChange={(event) => setAutoScroll(event.target.checked)}
          />
          Auto-Scroll
        </label>
      </div>

      <div className="dev-log-list" ref={listRef} role="log" aria-label="Log-Einträge">
        {visible.length === 0 ? (
          <p className="dev-empty">Keine Einträge für diesen Filter.</p>
        ) : (
          visible.map((entry) => (
            <div
              key={entry.id}
              className={`dev-entry dev-${entry.level}${entry.detail ? " has-detail" : ""}`}
              onClick={() => entry.detail && setExpanded(expanded === entry.id ? null : entry.id)}
            >
              <span className="dev-time">{formatElapsed(entry.elapsedMs)}</span>
              <span className="dev-level">{entry.level}</span>
              <span className="dev-scope">[{entry.scope}]</span>
              <span className="dev-message">{entry.message}</span>
              {expanded === entry.id && entry.detail && <pre>{entry.detail}</pre>}
            </div>
          ))
        )}
      </div>
      <footer className="dev-panel-foot">
        Aufzeichnung: console.*, window.onerror, unhandledrejection, Ressourcen-Fehler ·
        Ringpuffer 300 · Aktivierung: <code>?dev=1</code>, Button oder Ctrl+Shift+D ·
        Export enthält Kontext + User-Agent.
      </footer>
    </section>
  );
}
