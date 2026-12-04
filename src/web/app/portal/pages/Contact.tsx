import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { usePortal } from "../context";
import { CUSTOMER } from "../data";
import { PIcon } from "../icons";
import type { PortalIconName } from "../icons";
import { navigate } from "../router";

type Props = { onClose: () => void; onMessenger: () => void };

/**
 * 4.13 Hilfe & Kontakt als Vollbild-Overlay. Hackathon-Andockpunkt:
 * Suchfeld und «Frage stellen» gehen an den Sprachassistenten.
 */
export function ContactOverlay({ onClose, onMessenger }: Props) {
  const { ask } = usePortal();
  const [query, setQuery] = useState("");
  const [showAll, setShowAll] = useState(false);
  const [hint, setHint] = useState("");
  const closeButton = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    closeButton.current?.focus();
    const onKey = (event: KeyboardEvent) => {
      if (event.code === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = previous;
    };
  }, [onClose]);

  const go = (path: string) => () => {
    onClose();
    navigate(path);
  };
  const askBot = (question?: string) => {
    onClose();
    ask(question);
  };

  function submit(event: FormEvent) {
    event.preventDefault();
    if (query.trim()) askBot(query.trim());
  }

  const actions: { label: string; run: () => void }[] = [
    { label: "Steuerbescheinigung herunterladen", run: go("/profile/documents") },
    { label: "Unfall melden", run: go("/notifications/accident-report") },
    { label: "Versicherung anpassen", run: go("/insurance") },
    { label: "Frage stellen", run: () => askBot() },
    { label: "Offerte anfordern", run: go("/insurance/other") },
  ];
  const more: { label: string; run: () => void }[] = [
    { label: "Rechnung einreichen", run: go("/invoice/send-invoice") },
    { label: "Was zahlt die CSS?", run: go("/insurance/benefit-check") },
    { label: "Hausarzt wechseln", run: go("/insurance/doctor-mutation") },
    { label: "Zahlungsart ändern", run: go("/profile/settings/payment-method") },
  ];

  const contacts: { label: string; icon: PortalIconName; run: () => void }[] = [
    {
      label: "Kundendienst",
      icon: "phone",
      run: () => setHint("Demo: Im Prototyp gibt es keine Telefonnummer."),
    },
    {
      label: "Messenger",
      icon: "chat",
      run: () => {
        onClose();
        onMessenger();
      },
    },
    { label: "Persönliche Beratung", icon: "user", run: go("/insurance") },
  ];

  return (
    <div className="m-contact" role="dialog" aria-modal="true" aria-label="Hilfe und Kontakt">
      <div className="m-contact-dim" onClick={onClose} aria-hidden="true" />
      <div className="m-contact-panel">
        <button ref={closeButton} className="m-contact-close" onClick={onClose} aria-label="Schliessen">
          <PIcon name="close" size={22} />
        </button>
        <div className="m-contact-inner">
          <div className="m-bubbles">
            <span>Hallo {CUSTOMER.firstName}</span>
            <span>Wie können wir dir helfen?</span>
          </div>
          <form className="m-contact-search" onSubmit={submit} role="search">
            <label>
              <span className="sr-only">Suchbegriff oder Frage</span>
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Suchbegriff oder Frage eingeben"
                maxLength={300}
              />
            </label>
            <button type="submit" aria-label="Den Assistenten fragen">
              <PIcon name="search" size={20} />
            </button>
          </form>
          <p className="m-contact-note">
            <PIcon name="sparkle" size={14} /> Deine Frage beantwortet der KI-Assistent.
          </p>
          <div className="m-quick">
            {[...actions, ...(showAll ? more : [])].map((action) => (
              <button
                key={action.label}
                className={action.label === "Frage stellen" ? "is-ai" : ""}
                onClick={action.run}
              >
                {action.label === "Frage stellen" && <PIcon name="mic" size={16} />}
                {action.label}
              </button>
            ))}
            {!showAll && (
              <button className="is-outline" onClick={() => setShowAll(true)}>
                Alle anzeigen
              </button>
            )}
          </div>
          <h2>Kontakt aufnehmen</h2>
          <div className="m-contacts">
            {contacts.map((contact) => (
              <button key={contact.label} onClick={contact.run}>
                <span>
                  <PIcon name={contact.icon} size={26} />
                </span>
                {contact.label}
              </button>
            ))}
          </div>
          {hint && (
            <p className="m-contact-hint" role="status">
              {hint}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

/** 4.25 Messenger-Widget unten rechts (Demo, sendet nichts). */
export function MessengerWidget({ onClose }: { onClose: () => void }) {
  const [draft, setDraft] = useState("");
  const [sent, setSent] = useState<string[]>([]);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => input.current?.focus(), []);

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!draft.trim()) return;
    setSent([...sent, draft.trim()]);
    setDraft("");
  }

  return (
    <section className="m-messenger" aria-label="Messenger">
      <header>
        <b>Messenger</b>
        <button onClick={onClose} aria-label="Messenger schliessen">
          <PIcon name="close" size={18} />
        </button>
      </header>
      <div className="m-messenger-body">
        <span className="m-messenger-icon">
          <PIcon name="headset" size={30} />
        </span>
        <b>Hallo vom CSS Messenger</b>
        <p>Montag bis Freitag, 08:00 bis 18:00 Uhr. Wir antworten innert 24 Stunden.</p>
        {sent.map((text, index) => (
          <p className="m-messenger-msg" key={index}>
            {text}
          </p>
        ))}
        {sent.length > 0 && <small className="m-muted">Demo: Nachrichten werden nicht gesendet.</small>}
      </div>
      <form onSubmit={submit}>
        <label>
          <span className="sr-only">Nachricht</span>
          <input
            ref={input}
            value={draft}
            maxLength={500}
            onChange={(event) => setDraft(event.target.value)}
            placeholder="Nachricht schreiben …"
          />
        </label>
        <button type="submit" aria-label="Senden" disabled={!draft.trim()}>
          <PIcon name="send" size={16} />
        </button>
      </form>
    </section>
  );
}
