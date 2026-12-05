import { useEffect, useRef, useState } from "react";

/** Live-Auslastung von Apertus (GET /voice/apertus): gemessen an echten Anfragen, sonst kleine Messprobe. */

type Recent = { alter_s: number; s: number; ok: boolean };
type ModelLoad = {
  anfragen: number;
  fehler: number;
  median_s: number | null;
  tokens_pro_s: number | null;
  stufe: Level;
  letzte: Recent[];
};
type Level = "normal" | "langsam" | "überlastet" | "unbekannt";
type Load = { available: boolean; stufe?: Level; fenster_s?: number; modelle?: Record<string, ModelLoad> };

const ORDER = ["8B", "70B", "hört mit"];
const ROLE: Record<string, string> = {
  "8B": "Router",
  "70B": "Antworten",
  "hört mit": "Audio mithören",
};
const POLL_MS = 10_000;
const FETCH_MS = 2_000;

function seconds(value: number | null) {
  return value == null ? "–" : `${value.toFixed(1).replace(".", ",")} s`;
}

export function ApertusLoad({ compact = false }: { compact?: boolean }) {
  const [load, setLoad] = useState<Load | null>(null);
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  const openRef = useRef(false);
  openRef.current = open;

  useEffect(() => {
    let stopped = false;
    let timer: number | undefined;
    const poll = async () => {
      window.clearTimeout(timer);
      if (document.hidden) return; // pausiert; visibilitychange setzt fort
      const abort = new AbortController();
      const cut = window.setTimeout(() => abort.abort(), FETCH_MS);
      try {
        // Messprobe nur auf Wunsch: Panel offen und Tab sichtbar (sonst nur lesen).
        const probe = openRef.current && document.visibilityState === "visible" ? "?probe=1" : "";
        const response = await fetch(`/voice/apertus${probe}`, { cache: "no-store", signal: abort.signal });
        const data = response.ok ? ((await response.json()) as Load) : null;
        if (!stopped) setLoad(data);
      } catch {
        if (!stopped) setLoad(null);
      } finally {
        window.clearTimeout(cut);
      }
      if (!stopped) timer = window.setTimeout(poll, POLL_MS);
    };
    const onVisible = () => {
      if (!document.hidden && !stopped) void poll();
    };
    document.addEventListener("visibilitychange", onVisible);
    void poll();
    return () => {
      stopped = true;
      window.clearTimeout(timer);
      document.removeEventListener("visibilitychange", onVisible);
    };
  }, []);

  useEffect(() => {
    if (!open) return;
    const close = (event: MouseEvent) => {
      if (box.current && !box.current.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, [open]);

  if (!load?.available) return null;
  const level = load.stufe ?? "unbekannt";
  const models = ORDER.filter((name) => load.modelle?.[name]).map((name) => [name, load.modelle![name]] as const);

  return (
    <div className={`apertus-load ${compact ? "is-compact" : ""}`} ref={box}>
      <button
        type="button"
        className={`apertus-badge level-${level}`}
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        title="Auslastung von Apertus (CSCS), live gemessen"
      >
        <i aria-hidden="true" />
        Apertus: {level === "unbekannt" ? "wird gemessen …" : level}
      </button>
      {open && (
        <div className="apertus-panel" role="dialog" aria-label="Apertus-Auslastung">
          <b>Apertus-Auslastung</b>
          <small>
            Letzte {Math.round((load.fenster_s ?? 300) / 60)} Minuten, gemessen an echten Anfragen; ohne Gespräche, solange
            dieses Fenster offen ist, eine kleine Messanfrage pro Minute.
          </small>
          {models.length === 0 && <p className="apertus-empty">Noch keine Messung, kommt in wenigen Sekunden.</p>}
          {models.map(([name, m]) => (
            <div className="apertus-row" key={name}>
              <div className="apertus-row-head">
                <span className={`apertus-dot level-${m.stufe}`} aria-hidden="true" />
                <b>{name === "hört mit" ? "Hört mit" : `Apertus ${name}`}</b>
                <small>{ROLE[name]}</small>
                <span className="apertus-level">{m.stufe}</span>
              </div>
              <div className="apertus-stats">
                <span>Median {seconds(m.median_s)}</span>
                {m.tokens_pro_s != null && <span>{Math.round(m.tokens_pro_s)} Tokens/s</span>}
                <span>
                  {m.anfragen} {m.anfragen === 1 ? "Anfrage" : "Anfragen"}{m.fehler ? `, ${m.fehler} Fehler` : ""}
                </span>
              </div>
              <div className="apertus-bars" aria-hidden="true">
                {m.letzte.map((r, i) => (
                  <i
                    key={i}
                    className={r.ok ? "" : "is-error"}
                    style={{ height: `${Math.max(15, Math.min(100, (r.s / 10) * 100))}%` }}
                    title={`${seconds(r.s)} · vor ${r.alter_s} s`}
                  />
                ))}
              </div>
              <small className="apertus-axis">Dauer der letzten Anfragen (voller Balken = 10 s)</small>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
