import { dialectLabel, safeLink } from "./contracts";
import type { ApertusV2Status } from "./contracts";
import type { Turn } from "./useConversation";

const STEP_LABELS: Record<string, string> = {
  dialect: "Dialekterkennung",
  normalize: "Hörfassung",
  translate: "Dialektfassung",
};
const STATUS_LABELS: Record<string, string> = {
  ok: "verwendet",
  skipped: "übersprungen",
  unavailable: "nicht erreichbar",
  timeout: "zu langsam",
  error: "Fehler",
};

/** Kurzer Modellstatus für die Einstellungen; nur sichtbar, wenn der Server mit V2 läuft. */
export function V2StatusBadge({ status }: { status?: ApertusV2Status }) {
  if (!status?.configured) return null;
  const state = status.paused
    ? "down"
    : status.reachable === true
      ? "ok"
      : status.reachable === false
        ? "down"
        : "unknown";
  const text = status.paused
    ? "Apertus CSS V2 pausiert nach Ausfall · Dialekt über den Core"
    : state === "ok"
      ? "Apertus CSS V2 verbunden"
      : state === "down"
        ? "Apertus CSS V2 nicht erreichbar · Dialekt über den Core"
        : "Apertus CSS V2 · Status wird geprüft";
  return (
    <span className={`v2-badge is-${state}`} title={status.error ?? status.model ?? undefined}>
      <span aria-hidden="true" className="v2-dot" />
      {text}
    </span>
  );
}

/** Erkannter Dialekt in der normalen Ansicht: ruhig und ohne erfundene Sicherheit. */
export function DetectedDialect({ turn }: { turn: Turn }) {
  if (turn.detectedDialect === undefined) return null;
  const label = turn.detectedDialect ? dialectLabel(turn.detectedDialect) : undefined;
  return (
    <small className="detected-dialect">
      {label ? `Erkannt: ${label} (automatisch, kann falsch sein)` : "Dialekt nicht erkannt"}
    </small>
  );
}

/** Technische Demo-Ansicht eines Zugs: Pipeline-Schritte, Latenzen, Lexikonbelege. */
export function V2Details({ turn }: { turn: Turn }) {
  if (!turn.v2 && turn.whisperText === undefined && turn.latencySeconds === undefined) return null;
  const steps = Object.entries(turn.v2?.latency ?? {});
  return (
    <details className="tech-details">
      <summary>
        Technische Details
        {turn.latencySeconds !== undefined && <span> · {turn.latencySeconds.toFixed(1)} s gesamt</span>}
      </summary>
      <dl>
        {turn.whisperText !== undefined && (
          <>
            <dt>Rohtranskript (Whisper)</dt>
            <dd>{turn.whisperText}</dd>
          </>
        )}
        {turn.normalizedText !== undefined && (
          <>
            <dt>Hörfassung (Apertus CSS V2)</dt>
            <dd>{turn.normalizedText ?? "keine"}</dd>
          </>
        )}
        {turn.questionSource && (
          <>
            <dt>Frage an den Core</dt>
            <dd>{turn.questionSource === "v2" ? "Hörfassung von V2 (geprüft)" : "Whisper-Transkript"}</dd>
          </>
        )}
        {turn.v2 && (
          <>
            <dt>Apertus CSS V2</dt>
            <dd>
              {STATUS_LABELS[turn.v2.status] ?? turn.v2.status}
              {turn.v2.reason ? ` · ${turn.v2.reason}` : ""}
            </dd>
          </>
        )}
        {steps.map(([step, seconds]) => (
          <div key={step} className="tech-row">
            <dt>{STEP_LABELS[step] ?? step}</dt>
            <dd>{seconds.toFixed(2)} s</dd>
          </div>
        ))}
      </dl>
      {turn.lexicon && turn.lexicon.length > 0 && (
        <div className="lexicon-hints">
          <h5>Lexikonbelege (historisch, ungeprüft · nicht in der Antwort verwendet)</h5>
          <ul>
            {turn.lexicon.map((hint, index) => {
              const href = safeLink(hint.source ?? undefined);
              return (
                <li key={index}>
                  {hint.lemma} → «{hint.variant}» · {hint.region}
                  {hint.place ? `, ${hint.place}` : ""} ·{" "}
                  {href ? (
                    <a href={href} target="_blank" rel="noopener noreferrer">
                      Quelle
                    </a>
                  ) : (
                    "ohne Quelle"
                  )}{" "}
                  · {hint.license}
                </li>
              );
            })}
          </ul>
        </div>
      )}
    </details>
  );
}
