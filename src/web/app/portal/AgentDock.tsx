import { Suspense, lazy, useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { APP_CONFIG } from "../config";
import { dialects, safeLink } from "../contracts";
import { DialectAnswer } from "../DialectAnswer";
import { CalculationCard } from "../CalculationCard";
import { useConversation } from "../useConversation";
import type { Phase } from "../useConversation";
import { PIcon } from "./icons";
import { ApertusLoad } from "../ApertusLoad";
import "./agent.css";

// three.js erst laden, wenn der Assistent geöffnet wird.
const CloudAssistantAvatar = lazy(() => import("../CloudAssistantAvatar"));

const phaseLabels: Record<Phase, string> = {
  idle: "Bereit",
  connecting: "Verbinde …",
  permission: "Mikrofon freigeben …",
  listening: "Ich höre zu …",
  thinking: "Ich denke nach …",
  speaking: "Ich spreche",
  interrupted: "Unterbrochen",
  error: "Gespräch pausiert",
};

const behaviorLabels = {
  antwort: "Antwort",
  rueckfrage: "Rückfrage",
  keine_empfehlung: "Neutrale Einordnung",
  uebergabe: "Kundenservice",
  medizin: "Medizinische Beratung",
};

const EXAMPLES = [
  "Was ist der Unterschied zwischen Franchise und Selbstbehalt?",
  "Meine Rechnung ist da. Was zahle ich selbst?",
  "Konsultation 180, Labor 420, Röntgen 600 Franken. Franchise 2500. Was zahle ich?",
  "Welche Franchise passt zu mir?",
];

/** Frage, die eine Portalseite an den Assistenten übergibt. */
export type AgentRequest = { id: number; text: string };

type Props = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  customerName: string;
  /** Neue id = neue Frage: wird gesendet oder, falls gerade nicht möglich, vorbefüllt. */
  request?: AgentRequest;
  /** Launcher ausblenden, solange z.B. der Messenger unten rechts offen ist. */
  launcherHidden?: boolean;
};

/**
 * Schwebender Sprachassistent unten rechts im Portal.
 * Bleibt nach dem Login gemountet, damit Verbindung und Verlauf beim
 * Zu- und Aufklappen erhalten bleiben. Spricht über /voice/ws mit dem
 * lokalen Sprachserver (gleicher Hook wie die Vollbild-Seite #assistent).
 */
export function AgentDock({ open, onOpenChange, customerName, request, launcherHidden = false }: Props) {
  // Antwortsprache folgt der erkannten Sprache (De/Fr/It).
  // Dialekt der Antwort, pro Frage gelesen; "" = Hochdeutsch.
  const [dialect, setDialect] = useState("");
  // Vorlesen wie auf #assistent: aus, bis der Kunde es einschaltet.
  const [speak, setSpeak] = useState(false);
  const [dialectVoice, setDialectVoice] = useState(false);
  const conversation = useConversation("server", "auto", speak, dialect, speak && dialectVoice);
  const { phase, turns, capabilities } = conversation;
  // «Im Dialekt sprechen» nur, wenn der Server für den gewählten Dialekt eine Stimme hat.
  const voiceAvailable = Boolean(dialect) && (capabilities?.dialectVoices ?? []).includes(dialect);
  const scroller = useRef<HTMLDivElement>(null);
  const busy = phase === "connecting" || phase === "permission";
  const active = phase === "listening" || phase === "thinking" || phase === "speaking";
  // Ältere Server ignorieren text.query; dann Eingabe sperren statt hängen.
  const textSupported = !conversation.connected || capabilities?.text === true;
  const [expanded, setExpanded] = useState(false);
  const [draft, setDraft] = useState("");
  const input = useRef<HTMLInputElement>(null);
  const handled = useRef(0);
  const sendRef = useRef(conversation.sendText);
  sendRef.current = conversation.sendText;

  // Fragen aus dem Portal (z.B. «Abrechnung erklären lassen») direkt senden.
  // Geht das gerade nicht (Aufnahme läuft, Verbindung wird aufgebaut),
  // landet die Frage im Eingabefeld.
  useEffect(() => {
    if (!request || request.id === handled.current) return;
    handled.current = request.id;
    void sendRef.current(request.text).then((sent) => {
      if (!sent) {
        setDraft(request.text);
        input.current?.focus();
      }
    });
  }, [request]);

  useEffect(() => {
    scroller.current?.scrollTo({ top: scroller.current.scrollHeight, behavior: "smooth" });
  }, [turns, open]);

  // Minimieren beendet das Gespräch nicht; läuft gerade etwas, zeigt der
  // Launcher die Phase an. Escape minimiert.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.code !== "Escape" || !open) return;
      // Erst das Vollfenster verlassen, dann minimieren.
      if (expanded) setExpanded(false);
      else onOpenChange(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, expanded, onOpenChange]);

  // Im Vollfenster scrollt die Seite dahinter nicht mit.
  useEffect(() => {
    if (!open || !expanded) return;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = previous;
    };
  }, [open, expanded]);

  async function submitText(event?: FormEvent) {
    event?.preventDefault();
    if (await conversation.sendText(draft)) setDraft("");
    input.current?.focus();
  }

  function minimize() {
    setExpanded(false);
    onOpenChange(false);
  }

  function primaryAction() {
    if (phase === "listening") void conversation.stopListening();
    else void conversation.start();
  }

  const micLabel =
    phase === "listening"
      ? "Aufnahme senden"
      : phase === "speaking" || phase === "thinking"
        ? "Unterbrechen & sprechen"
        : busy
          ? "Bitte kurz warten …"
          : phase === "error"
            ? "Erneut versuchen"
            : turns.length
              ? "Weiter sprechen"
              : "Gespräch beginnen";

  return (
    <>
      {!open && !launcherHidden && (
        <button
          className={`p-agent-launch ${active ? "is-active" : ""}`}
          onClick={() => onOpenChange(true)}
          aria-label={`${APP_CONFIG.productName} öffnen${active ? ` · ${phaseLabels[phase]}` : ""}`}
        >
          <span className="p-agent-bubble" aria-hidden="true">
            {active ? phaseLabels[phase] : "Fragen Sie mich etwas"}
          </span>
          <span className="p-agent-face">
            <img src="/images/css-bot-head.webp" alt="" width={84} height={84} decoding="async" />
          </span>
        </button>
      )}

      <section
        className={`p-agent-panel ${expanded ? "is-expanded" : ""}`}
        hidden={!open}
        role={expanded ? "dialog" : undefined}
        aria-modal={expanded || undefined}
        aria-label={`${APP_CONFIG.productName} Sprachassistent`}
      >
        <header className="p-agent-head">
          <div className="p-agent-meta">
            <b>{APP_CONFIG.productName}</b>
            <small className={conversation.connected ? "is-online" : ""}>
              {!conversation.online
                ? "Offline"
                : conversation.connected
                  ? capabilities?.mock
                    ? "Verbunden · Demo-Antworten"
                    : "Verbunden · versteht De/Fr/It"
                  : "Bereit · versteht De/Fr/It"}
            </small>
            <ApertusLoad compact />
          </div>
          <button
            className="p-icon-btn"
            onClick={() => setExpanded(!expanded)}
            aria-label={expanded ? "Vollfenster verlassen" : "Im Vollfenster öffnen"}
            title={expanded ? "Vollfenster verlassen" : "Im Vollfenster öffnen"}
          >
            <PIcon name={expanded ? "collapse" : "expand"} size={17} />
          </button>
          <button
            className="p-icon-btn"
            onClick={minimize}
            aria-label="Assistent minimieren"
            title="Minimieren"
          >
            <PIcon name="close" size={18} />
          </button>
        </header>

        <div className={`p-agent-stage phase-${phase}`}>
          {open && (
            <Suspense fallback={<div className="p-agent-bot-slot" aria-hidden="true" />}>
              <CloudAssistantAvatar
                speaking={phase === "speaking"}
                level={conversation.playbackLevel}
                className="p-agent-bot"
              />
            </Suspense>
          )}
          <span className="p-agent-phase" role="status" aria-live="polite">
            {phaseLabels[phase]}
          </span>
        </div>

        <div
          className="p-agent-body"
          ref={scroller}
          role="log"
          aria-live="polite"
          aria-label="Gesprächsverlauf"
        >
          {turns.length === 0 ? (
            <div className="p-agent-empty">
              <p className="p-msg p-msg-bot">
                Grüezi {customerName}! Ich beantworte Fragen zu Franchise,
                Selbstbehalt, Rechnungen und Ihrer Grundversicherung. Sprechen Sie
                über das Mikrofon oder tippen Sie Ihre Frage unten ein.
              </p>
              <span className="p-agent-hint">Zum Beispiel:</span>
              <div className="p-agent-chips">
                {EXAMPLES.map((example) => (
                  <button
                    key={example}
                    onClick={() => void conversation.sendText(example)}
                    disabled={busy || phase === "listening" || !textSupported}
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            turns.map((turn) => (
              <div className="p-agent-turn" key={turn.id}>
                <p className="p-msg p-msg-user">
                  {turn.transcript ||
                    (phase === "listening" && turn === turns.at(-1)
                      ? "Aufnahme läuft …"
                      : "Wird erkannt …")}
                </p>
                {turn.answer && (
                  <div className="p-msg p-msg-bot">
                    {turn.behavior && (
                      <span className="p-msg-tag">{behaviorLabels[turn.behavior]}</span>
                    )}
                    <DialectAnswer turn={turn} />
                    {turn.calculation && <CalculationCard calc={turn.calculation} />}
                    {turn.sources.length > 0 && (
                      <div className="p-msg-sources">
                        {turn.sources.map((source, index) => {
                          const href = safeLink(source.url);
                          return href ? (
                            <a href={href} target="_blank" rel="noopener noreferrer" key={index}>
                              <PIcon name="chevron-right" size={13} />
                              {source.label}
                            </a>
                          ) : (
                            <span key={index}>{source.label}</span>
                          );
                        })}
                      </div>
                    )}
                    {turn.contacts.length > 0 && (
                      <div className="p-msg-contacts">
                        {turn.contacts.map((contact, index) => {
                          const href = safeLink(contact.url);
                          return href ? (
                            <a href={href} key={index} target="_blank" rel="noopener noreferrer">
                              {contact.label}
                            </a>
                          ) : (
                            <strong key={index}>{contact.label}</strong>
                          );
                        })}
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))
          )}
          {(conversation.error || conversation.notice) && (
            <p
              className={`p-agent-alert ${conversation.error ? "is-error" : ""}`}
              role={conversation.error ? "alert" : "status"}
            >
              {conversation.error || conversation.notice}
            </p>
          )}
        </div>

        <footer className="p-agent-foot">
          {conversation.audioBlocked && (
            <button className="p-agent-audio" onClick={conversation.resumeAudio}>
              <PIcon name="sound" size={16} /> Audioantwort abspielen
            </button>
          )}
          <form className="p-agent-compose" onSubmit={submitText}>
            <button
              type="button"
              className={`p-agent-mic ${phase === "listening" ? "is-recording" : ""}`}
              onClick={primaryAction}
              disabled={busy || !conversation.online}
              aria-label={micLabel}
              title={micLabel}
            >
              <PIcon name={phase === "listening" ? "stop" : "mic"} size={20} />
            </button>
            <label className="p-agent-input">
              <span className="sr-only">Frage eintippen</span>
              <input
                ref={input}
                value={draft}
                maxLength={1000}
                onChange={(event) => setDraft(event.target.value)}
                placeholder={
                  !textSupported
                    ? "Texteingabe: Sprachserver neu starten"
                    : phase === "listening"
                      ? "Ich höre zu … Stopp zum Senden"
                      : "Frage eintippen …"
                }
                disabled={phase === "listening" || !textSupported}
              />
            </label>
            <button
              type="submit"
              className="p-agent-send"
              disabled={!draft.trim() || busy || phase === "listening" || !textSupported}
              aria-label="Frage senden"
              title="Senden"
            >
              <PIcon name="send" size={18} />
            </button>
          </form>
          <p className="p-agent-miclabel" aria-hidden="true">
            {micLabel}
          </p>
          <div className="p-agent-dialect">
            <label>
              Dialekt der Antwort
              <select
                value={dialect}
                onChange={(event) => setDialect(event.target.value)}
                disabled={phase === "listening"}
                aria-describedby="p-agent-dialect-hint"
              >
                {dialects.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>
            {/* Das Widget erkennt die Sprache selbst («auto»): Ein Dialekt greift nur bei deutschen Fragen. */}
            <small id="p-agent-dialect-hint">
              Gilt nur für deutsche Fragen. Französisch und Italienisch werden in ihrer Sprache beantwortet.
            </small>
            {dialect && (
              <small>Von Apertus umgeschrieben · nicht von Muttersprachlern geprüft</small>
            )}
          </div>
          <div className="p-agent-speak">
            <label>
              <input
                type="checkbox"
                checked={speak}
                onChange={(event) => setSpeak(event.target.checked)}
                disabled={phase === "listening"}
              />
              Antwort vorlesen
            </label>
            {speak && voiceAvailable && (
              <label>
                <input
                  type="checkbox"
                  checked={dialectVoice}
                  onChange={(event) => setDialectVoice(event.target.checked)}
                  disabled={phase === "listening"}
                />
                Im Dialekt sprechen (Prototyp)
              </label>
            )}
            {speak && (
              // Wie auf #assistent: Der Server liest getippte Fragen (noch) nicht vor.
              <small>Vorgelesen werden gesprochene Fragen; getippte Fragen kommen als Text.</small>
            )}
          </div>
          <p className="p-agent-disclaimer">
            KI-Assistent · keine Beratung. Bitte keine Versichertennummern oder
            Gesundheitsdaten nennen.
          </p>
        </footer>
      </section>
    </>
  );
}
