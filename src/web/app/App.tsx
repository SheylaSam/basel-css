import { Suspense, lazy, useEffect, useId, useRef, useState } from "react";
import type { FormEvent } from "react";
import { AudioLab } from "./AudioLab";
import { APP_CONFIG } from "./config";
import { AUTO_DIALECT, dialects, safeLink } from "./contracts";
import type { ApertusV2Status, Language } from "./contracts";
import { DetectedDialect, V2Details, V2StatusBadge } from "./V2Details";
import { DialectAnswer } from "./DialectAnswer";
import { CalculationCard } from "./CalculationCard";
import { useConversation } from "./useConversation";
import type { Phase } from "./useConversation";
import { DevErrorBoundary, DevPanel, DevToggleButton } from "./DevPanel";
import { ApertusLoad } from "./ApertusLoad";
import { createLogger, devModeRequested, persistDevMode } from "./devLog";

const log = createLogger("app");

// three.js-Bundle lazy laden, aber den Chunk sofort beim App-Modul
// anstossen, damit er parallel zum ersten Render unterwegs ist.
const avatarChunk = import("./CloudAssistantAvatar");
const CloudAssistantAvatar = lazy(() => avatarChunk);

function Icon({
  name,
  size = 22,
}: {
  name: "mic" | "stop" | "arrow" | "shield" | "sound" | "close" | "wave" | "send";
  size?: number;
}) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {name === "mic" && (
        <>
          <rect x="9" y="2" width="6" height="13" rx="3" />
          <path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M8 22h8" />
        </>
      )}
      {name === "stop" && (
        <rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" stroke="none" />
      )}
      {name === "arrow" && <path d="M7 17 17 7M7 7h10v10" />}
      {name === "shield" && (
        <>
          <path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Z" />
          <path d="m8 12 3 3 5-6" />
        </>
      )}
      {name === "sound" && (
        <>
          <path d="m11 4-6 5H2v6h3l6 5V4ZM15 8a6 6 0 0 1 0 8M18 4a11 11 0 0 1 0 16" />
        </>
      )}
      {name === "close" && <path d="m6 6 12 12M18 6 6 18" />}
      {name === "wave" && <path d="M4 10v4M8 7v10M12 4v16M16 7v10M20 10v4" />}
      {name === "send" && <path d="M4 12 20 4l-6 16-3-7-7-1Z" />}
    </svg>
  );
}

const phaseLabels: Record<Phase, string> = {
  idle: "Bereit",
  connecting: "Verbinde …",
  permission: "Mikrofon freigeben …",
  listening: "Ich höre zu",
  thinking: "Ich denke nach",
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
  "Meine Rechnung ist da. Was zahle ich selbst, was übernimmt die Versicherung?",
  "Welche Franchise soll ich wählen?",
];

export default function App() {
  const [devOpen, setDevOpen] = useState(
    () => devModeRequested() || import.meta.env.DEV,
  );
  const [modelStatus, setModelStatus] = useState<string>("loading");
  // Bewusst einfach: fester Sprachserver-Modus, nur die Dialektwahl.
  // MockAdapter wird nicht mehr verwendet; Verbindung läuft über /voice/ws
  // (Vite-Proxy auf 127.0.0.1:8765, siehe vite.config.ts / src/voice/run.py).
  const [mode] = useState<"mock" | "server">("server");
  // Sprache der Frage. Standard Deutsch (Schweizerdeutsch wird als Deutsch erkannt);
  // Französisch und Italienisch antworten und sprechen in ihrer Sprache.
  // Ein Wechsel beendet das laufende Gespräch (useConversation).
  const [language, setLanguage] = useState<Language>("de");
  // Dialekt bei «Deutsch» und «Automatisch erkennen»; bei «auto» greift er nur,
  // wenn die Frage deutsch erkannt wird (Server/Core prüfen die Antwortsprache).
  const dialectAllowed = language !== "fr" && language !== "it";
  // Vorlesen ist ein optionales Zusatzziel; die Textantwort zählt.
  const [speak, setSpeak] = useState(false);
  // «One more thing»: die Dialektfassung mit lokaler Dialektstimme vorlesen.
  const [dialectVoice, setDialectVoice] = useState(false);
  // Dialekt der Antwort, pro Frage gelesen; "" = Hochdeutsch.
  const [dialect, setDialect] = useState("");
  const conversation = useConversation(mode, language, speak, dialect, dialectVoice);
  const { phase, turns, capabilities } = conversation;
  // Dialektstimmen schon beim Laden aus /voice/health lesen, damit der Schalter
  // «Im Dialekt sprechen» vor der ersten Frage erscheint (und nach einem Fehler
  // nicht verschwindet). Sobald ein Gespräch läuft, gilt die Angabe des Servers.
  const [healthVoices, setHealthVoices] = useState<string[]>([]);
  // Apertus CSS V2: Status und trainierte Dialekte aus /voice/health, solange kein Gespräch läuft.
  const [healthV2, setHealthV2] = useState<{ status?: ApertusV2Status; dialects: string[] }>({ dialects: [] });
  useEffect(() => {
    // Läuft ein Gespräch, gilt die Angabe des Servers (capabilities). Nach jedem Gesprächsende
    // wird neu gelesen, damit ein neu gestarteter Server ohne Stimme keine alte Liste hinterlässt.
    if (mode !== "server" || capabilities) return;
    const controller = new AbortController();
    let cancelled = false;
    const timer = setTimeout(() => controller.abort(), 4000);
    fetch("/voice/health", { signal: controller.signal })
      .then((response) => (response.ok ? response.json() : undefined))
      .then((health: { dialectVoices?: unknown; apertusV2?: unknown; v2Dialects?: unknown } | undefined) => {
        if (cancelled) return;
        const strings = (value: unknown) =>
          Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : [];
        setHealthVoices(strings(health?.dialectVoices));
        const status = health?.apertusV2;
        setHealthV2({
          status: status && typeof status === "object" ? (status as ApertusV2Status) : undefined,
          dialects: strings(health?.v2Dialects),
        });
      })
      .catch(() => {
        // Server nicht erreichbar: keine Stimme anbieten.
        if (!cancelled) {
          setHealthVoices([]);
          setHealthV2({ dialects: [] });
        }
      })
      .finally(() => clearTimeout(timer));
    return () => {
      cancelled = true;
      clearTimeout(timer);
      controller.abort();
    };
  }, [mode, capabilities]);
  const dialectVoices = capabilities?.dialectVoices ?? healthVoices;
  const v2Status = capabilities ? capabilities.apertusV2 : healthV2.status;
  const v2Dialects = capabilities ? (capabilities.v2Dialects ?? []) : healthV2.dialects;
  const v2Active = Boolean(v2Status?.configured) && v2Dialects.length > 0;
  const v2Detection = v2Active && v2Status?.hearing !== false;
  // Auswahl mit V2: automatisch, Hochdeutsch, die vier trainierten Dialekte; die übrigen
  // ausdrücklich als nicht trainiert gekennzeichnet (Wallis, Innerschweiz u.a.).
  const trainedDialects = dialects.filter((option) => v2Dialects.includes(option.value));
  const untrainedDialects = dialects.filter((option) => option.value && !v2Dialects.includes(option.value));
  useEffect(() => {
    if (!v2Detection && dialect === AUTO_DIALECT) setDialect("");
  }, [v2Detection, dialect]);
  // Gibt es die Stimme nicht mehr (Dialekt gewechselt, Server ohne Stimme), den Schalter zurücksetzen.
  const voiceAvailable = Boolean(dialect) && dialectVoices.includes(dialect);
  useEffect(() => {
    if (!voiceAvailable) setDialectVoice(false);
  }, [voiceAvailable]);
  const micButton = useRef<HTMLButtonElement>(null);
  // Getippte Fragen (text.query), wie im Portal-Widget «Assistent fragen»:
  // ohne Mikrofon testbar. Ältere Server ignorieren text.query; dann sperren statt hängen.
  const [draft, setDraft] = useState("");
  const textInput = useRef<HTMLInputElement>(null);
  const textSupported = !conversation.connected || capabilities?.text === true;
  const speakId = useId();
  const dialectVoiceId = useId();
  const latest = turns.at(-1);
  const active = ["listening", "thinking", "speaking"].includes(phase);
  const busy = ["permission", "connecting"].includes(phase);
  const mock = mode === "mock" || capabilities?.mock;
  const avatarSpeaking = phase === "speaking";

  const detectedLanguage =
    latest?.language === "de"
      ? "Deutsch"
      : latest?.language === "fr"
        ? "Französisch"
        : latest?.language === "it"
          ? "Italienisch"
          : latest?.language;

  useEffect(() => {
    document.title = `${APP_CONFIG.productName} · ${APP_CONFIG.productClaim}`;
    log.info("App gestartet", { mode, language, devOpen });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggleDev = () => {
    persistDevMode(!devOpen);
    log.info(`Dev-Mode ${!devOpen ? "geöffnet" : "geschlossen"}`);
    setDevOpen(!devOpen);
  };

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.shiftKey && event.code === "KeyD") {
        event.preventDefault();
        toggleDev();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const previousPhase = useRef<Phase>(phase);
  useEffect(() => {
    if (previousPhase.current !== phase) {
      log.info(`Phase: ${previousPhase.current} → ${phase}`, {
        connected: conversation.connected,
        online: conversation.online,
      });
      previousPhase.current = phase;
    }
  }, [phase, conversation.connected, conversation.online]);

  useEffect(() => {
    if (conversation.error) log.error(conversation.error);
  }, [conversation.error]);
  useEffect(() => {
    if (conversation.notice) log.info(`Hinweis: ${conversation.notice}`);
  }, [conversation.notice]);
  useEffect(() => {
    log.info(`Avatar-Modell: ${modelStatus}`, { speaking: avatarSpeaking });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [modelStatus]);

  function primaryAction() {
    if (phase === "listening") void conversation.stopListening();
    else void conversation.start();
  }

  useEffect(() => {
    const keydown = (event: KeyboardEvent) => {
      if (event.altKey && event.code === "KeyM" && !event.repeat) {
        event.preventDefault();
        micButton.current?.click();
      }
      if (event.code === "Escape") conversation.end();
    };
    window.addEventListener("keydown", keydown);
    return () => window.removeEventListener("keydown", keydown);
  }, [conversation.end]);

  async function submitText(event?: FormEvent) {
    event?.preventDefault();
    if (await conversation.sendText(draft)) setDraft("");
    textInput.current?.focus();
  }

  const textBlocked = busy || phase === "listening" || !textSupported;

  const buttonLabel =
    phase === "listening"
      ? "Aufnahme senden"
      : phase === "speaking" || phase === "thinking"
        ? "Unterbrechen & sprechen"
        : busy
          ? "Bitte kurz warten"
          : phase === "error"
            ? "Erneut versuchen"
            : turns.length
              ? "Weiter sprechen"
              : "Gespräch beginnen";

  const devContext: Record<string, unknown> = {
    phase,
    mode,
    language,
    verbunden: conversation.connected,
    online: conversation.online,
    mock: Boolean(mock),
    modell: modelStatus,
    spricht: avatarSpeaking,
    pegel: conversation.playbackLevel.toFixed(2),
    turns: turns.length,
    fehler: conversation.error || "–",
  };

  return (
    <div className="app-shell">
      <a className="skip-link" href="#conversation">
        Zum Gespräch
      </a>
      <DevErrorBoundary>
      <>

      <header className="topbar">
        <a className="brand" href="#" aria-label={`${APP_CONFIG.productName} Startseite`}>
          <span className="brand-mark" aria-hidden="true">
            <Icon name="wave" size={20} />
          </span>
          <span className="brand-text">
            <strong>{APP_CONFIG.productName}</strong>
            <small>{APP_CONFIG.productClaim}</small>
          </span>
        </a>
        <div className="topbar-meta">
          <span className="ai-chip">{APP_CONFIG.aiDisclosure}</span>
          <ApertusLoad />
          <span
            className={`connection-badge ${conversation.connected ? "is-connected" : ""}`}
            role="status"
          >
            <i aria-hidden="true" />
            {!conversation.online
              ? "Offline"
              : conversation.connected
                ? "Server verbunden"
                : "Nicht verbunden"}
          </span>
          <span className="project-label">{APP_CONFIG.projectLabel}</span>
          <DevToggleButton open={devOpen} onToggle={toggleDev} />
        </div>
      </header>

      <main className="layout">
        <section
          className={`stage phase-${phase}`}
          id="conversation"
          aria-labelledby="stage-heading"
        >
          <h1 id="stage-heading" className="stage-title">
            Hoi, ich bin din virtuelle Assistent für Krankeversicherig.
          </h1>

          <div className="cloud-wrap">
            {/* Leerer Platzhalter: reserviert nur den Platz, bis das
                echte 3D-Modell geladen ist (kein Bild, kein Ersatz-Bot). */}
            <Suspense fallback={<div className="bot-slot" aria-hidden="true" />}>
              <CloudAssistantAvatar
                speaking={avatarSpeaking}
                level={conversation.playbackLevel}
                onStatus={setModelStatus}
              />
            </Suspense>
          </div>

          <p className="sr-only" role="status" aria-live="polite">
            {phaseLabels[phase]}
          </p>

          <button
            ref={micButton}
            className={`mic-button ${phase === "listening" ? "recording" : ""}`}
            onClick={primaryAction}
            disabled={busy || (!conversation.online && mode === "server")}
            aria-keyshortcuts="Alt+M"
            aria-label={buttonLabel}
          >
            <Icon name={phase === "listening" ? "stop" : "mic"} size={24} />
            <span>{buttonLabel}</span>
          </button>

          <form className="text-compose" onSubmit={submitText}>
            <label className="text-compose-input">
              <span className="sr-only">Frage eintippen</span>
              <input
                ref={textInput}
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
              className="text-compose-send"
              disabled={!draft.trim() || textBlocked}
              aria-label="Frage senden"
              title="Senden"
            >
              <Icon name="send" size={18} />
            </button>
          </form>

          <div className="settings-bar">
            <label className="setting">
              <span>Sprache</span>
              <select
                value={language}
                onChange={(event) => {
                  const next = event.target.value as Language;
                  setLanguage(next);
                  // Dialekt gibt es nur für deutsche Antworten.
                  if (next === "fr" || next === "it") {
                    setDialect("");
                    setDialectVoice(false);
                  }
                }}
                disabled={phase === "listening"}
              >
                <option value="de">Deutsch</option>
                <option value="fr">Français</option>
                <option value="it">Italiano</option>
                <option value="auto">Automatisch erkennen</option>
              </select>
            </label>
            {dialectAllowed && (
            <label className="setting">
              <span>Dialekt der Antwort</span>
              <select
                value={dialect}
                onChange={(event) => setDialect(event.target.value)}
                disabled={phase === "listening"}
              >
                {v2Active ? (
                  <>
                    {v2Detection && <option value={AUTO_DIALECT}>Automatisch erkennen</option>}
                    <option value="">Hochdeutsch</option>
                    <optgroup label="Von Apertus CSS V2 trainiert">
                      {trainedDialects.map((option) => (
                        <option key={option.value} value={option.value}>
                          {option.label}
                        </option>
                      ))}
                    </optgroup>
                    <optgroup label="Nicht trainiert · experimentell, ungeprüft">
                      {untrainedDialects.map((option) => (
                        <option key={option.value} value={option.value}>
                          {option.label} (nicht trainiert)
                        </option>
                      ))}
                    </optgroup>
                  </>
                ) : (
                  dialects.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))
                )}
              </select>
            </label>
            )}
            <V2StatusBadge status={v2Status} />
            <div className="setting setting-check">
              <input
                id={speakId}
                type="checkbox"
                checked={speak}
                onChange={(event) => setSpeak(event.target.checked)}
                disabled={phase === "listening"}
              />
              <label htmlFor={speakId}>Antwort vorlesen</label>
            </div>
            {dialectAllowed && speak && voiceAvailable && (
              <div className="setting setting-check one-more-thing">
                <input
                  id={dialectVoiceId}
                  type="checkbox"
                  checked={dialectVoice}
                  onChange={(event) => setDialectVoice(event.target.checked)}
                  disabled={phase === "listening"}
                />
                <label htmlFor={dialectVoiceId}>
                  Im Dialekt sprechen (lokale Computerstimme, Prototyp)
                </label>
              </div>
            )}
          </div>
          {speak && (
            // Der Sprachserver wertet speak/dialectVoice bei text.query noch nicht aus
            // (src/voice/server.py). Entfernen, sobald er getippte Fragen vorliest.
            <p className="language-note">
              Vorgelesen werden zurzeit nur gesprochene Fragen; getippte Fragen und
              Beispielfragen beantwortet der Assistent als Text.
            </p>
          )}
          {dialectAllowed && dialect && language === "auto" && (
            <p className="language-note">
              Der Dialekt gilt nur, wenn Ihre Frage als Deutsch erkannt wird. Auf
              Französisch oder Italienisch antwortet der Assistent in dieser Sprache, ohne
              Dialekt.
            </p>
          )}
          {dialectAllowed && dialect && (
            <p className="language-note">
              {v2Active && dialect === AUTO_DIALECT
                ? "Der Dialekt wird aus Ihrer Aufnahme erkannt (Basel, Bern, Aargau, Zürich); dafür geht die Aufnahme an den Modellserver von CSCS (Clariden). Die Erkennung kann sich irren – wählen Sie den Dialekt sonst von Hand. Getippte Fragen: Hochdeutsch."
                : v2Active && v2Dialects.includes(dialect)
                  ? "Feste, geprüfte Sätze, sonst schreibt Apertus CSS V2 auf dem Modellserver von CSCS (Clariden) die Antwort um – nur die Antwort, nicht Ihre Frage. Beträge werden automatisch geprüft; bei Abweichung bleibt Hochdeutsch."
                  : "Rechenantworten auf Basel- und Zürichdeutsch: feste, geprüfte Sätze · sonst von Apertus umgeschrieben"}
            </p>
          )}

          {conversation.audioBlocked && (
            <button className="audio-unlock" onClick={conversation.resumeAudio}>
              <Icon name="sound" size={18} /> Audioantwort abspielen
            </button>
          )}

          {(conversation.error || conversation.notice) && (
            <div
              className={conversation.error ? "message error-message" : "message"}
              role={conversation.error ? "alert" : "status"}
            >
              {conversation.error || conversation.notice}
            </div>
          )}

        </section>

        <section className="transcript-card" aria-labelledby="transcript-heading">
          <div className="card-top">
            <h2 id="transcript-heading">Gesprächsverlauf</h2>
            <span className="memory-label">Nur diese Sitzung · nichts wird gespeichert</span>
          </div>
          <div
            className="transcript-scroll"
            role="log"
            tabIndex={0}
            aria-label="Gesprächsverlauf"
            aria-live="polite"
            aria-relevant="additions text"
          >
            {turns.length === 0 ? (
              <div className="empty-transcript">
                <h3>Raum für Ihre Fragen.</h3>
                <p>
                  Ihre Worte und die Antwort erscheinen hier, Quellen direkt bei der
                  Antwort. Sprechen Sie, tippen Sie, oder wählen Sie eine dieser Fragen:
                </p>
                <ul className="example-list">
                  {EXAMPLES.map((example) => (
                    <li key={example}>
                      <button
                        type="button"
                        onClick={() => void conversation.sendText(example)}
                        disabled={textBlocked}
                      >
                        «{example}»
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              turns.map((turn) => (
                <article className="turn" key={turn.id}>
                  <div className="speaker-label">
                    <span className="user-avatar">Sie</span>
                    <span>Ihre Frage {turn.partial ? "· wird erkannt" : ""}</span>
                    {turn.language && <small>{turn.language}</small>}
                  </div>
                  <p className="user-text">
                    {turn.transcript ||
                      (phase === "listening" && turn === latest
                        ? "Aufnahme läuft … Das Transkript folgt nach dem Senden."
                        : "Transkript wird verarbeitet …")}
                  </p>
                  <DetectedDialect turn={turn} />
                  {turn.answer && (
                    <div className="assistant-answer">
                      <div className="speaker-label">
                        <span className="bot-avatar" aria-hidden="true">
                          <Icon name="wave" size={13} />
                        </span>
                        <span>{APP_CONFIG.productName}</span>
                        {turn.behavior && <small>{behaviorLabels[turn.behavior]}</small>}
                      </div>
                      <DialectAnswer turn={turn} />
                      {turn.calculation && <CalculationCard calc={turn.calculation} />}
                      {turn.sources.length > 0 ? (
                        <div className="sources">
                          <h4>Quellen zur Antwort</h4>
                          {turn.sources.map((source, index) => {
                            const href = safeLink(source.url);
                            return href ? (
                              <a href={href} target="_blank" rel="noopener noreferrer" key={index}>
                                <span>{index + 1}</span>
                                {source.label}
                                <Icon name="arrow" size={15} />
                              </a>
                            ) : (
                              <p key={index}>
                                <span>{index + 1}</span>
                                {source.label}
                              </p>
                            );
                          })}
                        </div>
                      ) : (
                        <p className="source-note">
                          {mock
                            ? "UI-Demonstration · keine fachliche Antwort und keine Quellen."
                            : "Keine Quellenangaben vom Backend geliefert."}
                        </p>
                      )}
                      {turn.contacts.length > 0 && (
                        <div className="contacts">
                          <h4>Nächster Schritt</h4>
                          {turn.contacts.map((contact, index) => {
                            const href = safeLink(contact.url);
                            return (
                              <div key={index}>
                                {href ? (
                                  <a
                                    href={href}
                                    target={href.startsWith("http") ? "_blank" : undefined}
                                    rel="noopener noreferrer"
                                  >
                                    {contact.label} ↗
                                  </a>
                                ) : (
                                  <strong>{contact.label}</strong>
                                )}
                                {contact.detail && <p>{contact.detail}</p>}
                              </div>
                            );
                          })}
                        </div>
                      )}
                      <V2Details turn={turn} />
                    </div>
                  )}
                </article>
              ))
            )}
          </div>
          <div className="transcript-footer">
            <span>
              {detectedLanguage ? `Erkannt: ${detectedLanguage}` : "Transkript nach dem Senden"}
            </span>
            <button className="text-button" disabled={!turns.length} onClick={conversation.clear}>
              Verlauf löschen
            </button>
          </div>
        </section>
      </main>

      <footer className="page-footer">
        <div className="trust-row">
          <Icon name="shield" size={18} />
          <p>{APP_CONFIG.privacyHint}</p>
          <span>Keine dauerhafte Speicherung</span>
        </div>
        <AudioLab enabled={mode === "server" && !active && !busy} />
        <div className="site-footer">
          <span>{APP_CONFIG.projectLabel}</span>
          <span>Ein Prototyp. Für verständliche Antworten.</span>
        </div>
      </footer>
      </>
      </DevErrorBoundary>
      <DevPanel open={devOpen} onClose={toggleDev} context={devContext} />
    </div>
  );
}
