import { useState } from "react";
import { dialects } from "./contracts";
import type { Turn } from "./useConversation";

/**
 * Antworttext eines Zugs, gemeinsam für Vollbild-Seite und Portal-Assistent.
 * Mit Dialektfassung: Dialekt zuerst, pro Antwort auf Hochdeutsch umschaltbar.
 */
export function DialectAnswer({ turn }: { turn: Turn }) {
  const [standard, setStandard] = useState(false);
  if (!turn.answerDialect)
    return (
      <>
        <p>{turn.answer}</p>
        {turn.dialectRequested && (
          <small className="dialect-note">Keine Dialektfassung für diese Antwort.</small>
        )}
      </>
    );
  const label =
    dialects.find((dialect) => dialect.value === turn.dialect)?.label ?? turn.dialect;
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
    </>
  );
}
