import { useState } from "react";
import { AUTO_DIALECT, dialectLabel } from "./contracts";
import type { Turn } from "./useConversation";

const SOURCE_NOTES = {
  reviewed: "Feste Sätze, von Muttersprachlern geprüft",
  apertus: "Von Apertus umgeschrieben, nicht von Muttersprachlern geprüft",
  v2: "Von Apertus CSS V2 umgeschrieben · Beträge automatisch geprüft · nicht von Muttersprachlern geprüft",
} as const;

/**
 * Antworttext eines Zugs, gemeinsam für Vollbild-Seite und Portal-Assistent.
 * Mit Dialektfassung: Dialekt zuerst, pro Antwort auf Hochdeutsch umschaltbar.
 */
export function DialectAnswer({ turn }: { turn: Turn }) {
  const [standard, setStandard] = useState(false);
  if (!turn.answerDialect) {
    let note: string | undefined;
    if (turn.dialectFallback) note = `${turn.dialectFallback}`;
    else if (turn.dialectRequested === AUTO_DIALECT)
      note =
        turn.detectedDialect && turn.detectedDialect !== "de"
          ? `Erkannt: ${dialectLabel(turn.detectedDialect)} – dafür gibt es keine geprüfte Fassung, darum Hochdeutsch.`
          : "Kein trainierter Dialekt erkannt – Antwort auf Hochdeutsch.";
    else if (turn.dialectRequested) note = "Keine Dialektfassung für diese Antwort.";
    return (
      <>
        <p>{turn.answer}</p>
        {note && <small className="dialect-note">{note}</small>}
      </>
    );
  }
  const label = dialectLabel(turn.dialect);
  return (
    <>
      <div className="dialect-bar">
        <span>{standard ? "Hochdeutsch" : label}</span>
        <button
          type="button"
          className="dialect-toggle"
          onClick={() => setStandard(!standard)}
        >
          {standard ? "Dialekt anzeigen" : "Hochdeutsch anzeigen"}
        </button>
      </div>
      <p>{standard ? turn.answer : turn.answerDialect}</p>
      {!standard && turn.dialectSource && (
        <small className="dialect-note">{SOURCE_NOTES[turn.dialectSource]}</small>
      )}
    </>
  );
}
