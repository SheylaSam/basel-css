import { useEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import { AudioLab } from "./AudioLab";
import { languages, safeLink } from "./contracts";
import type { Language } from "./contracts";
import { useConversation } from "./useConversation";
import type { Phase } from "./useConversation";

function Icon({
  name,
  size = 22,
}: {
  name: "mic" | "stop" | "arrow" | "shield" | "sound" | "close";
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
        <rect
          x="6"
          y="6"
          width="12"
          height="12"
          rx="2"
          fill="currentColor"
          stroke="none"
        />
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
    </svg>
  );
}

const phaseLabels: Record<Phase, string> = {
  idle: "Bereit, wenn du es bist",
  connecting: "Verbindet …",
  permission: "Mikrofon freigeben …",
  listening: "Ich höre zu",
  thinking: "Wird verarbeitet",
  speaking: "Die KI antwortet",
  interrupted: "Antwort unterbrochen",
  error: "Gespräch pausiert",
};
const behaviorLabels = {
  antwort: "Antwort",
  rueckfrage: "Rückfrage",
  keine_empfehlung: "Neutrale Einordnung",
  uebergabe: "Kundenservice",
  medizin: "Medizinische Beratung",
};

export default function App() {
  const [mode, setMode] = useState<"mock" | "server">("mock");
  const modeChosen = useRef(false);
  // Reading aloud is an optional stretch goal; the text answer is what counts.
  const [speak, setSpeak] = useState(false);
  const [language, setLanguage] = useState<Language>("auto");
  const conversation = useConversation(mode, language, speak);
  const { phase, turns, capabilities } = conversation;
  const micButton = useRef<HTMLButtonElement>(null);
  const latest = turns.at(-1);
  const active = ["listening", "thinking", "speaking"].includes(phase);
  const busy = ["permission", "connecting"].includes(phase);
  const mock = mode === "mock" || capabilities?.mock;
  const languageInfo = languages.find((item) => item.value === language)!;
  const detectedLanguage =
    latest?.language === "de"
      ? "Deutsch"
      : latest?.language === "fr"
        ? "Französisch"
        : latest?.language === "it"
          ? "Italienisch"
          : latest?.language;

  useEffect(() => {
    // Start in server mode when the voice server runs with the real core,
    // so a reload during the demo never falls back to the UI mock.
    const abort = new AbortController();
    fetch("/voice/health", { signal: abort.signal })
      .then((response) => (response.ok ? response.json() : undefined))
      .then((health?: { mock?: unknown }) => {
        if (health?.mock === false && !modeChosen.current) setMode("server");
      })
      .catch(() => undefined);
    return () => abort.abort();
  }, []);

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

  return (
    <>
      <a className="skip-link" href="#conversation">
        Zum Gespräch
      </a>
      <header className="site-header">
        <a
          className="brand"
          href="#"
          aria-label="CSS Sprachassistent Startseite"
        >
          <span className="brand-symbol" aria-hidden="true">
            ✳
          </span>
          <span>css</span>
          <span className="brand-divider" />
          <span className="brand-caption">An deiner Seite.</span>
        </a>
        <div className="project-badge">
          <span className="tiny-cross">+</span> 404 Sleep Not Found{" "}
          <span className="badge-line" /> Hack Apertus
        </div>
      </header>
      <main>
        <section className="intro" aria-labelledby="page-title">
          <div>
            <div className="eyebrow">
              <span /> DEIN KI-SPRACHASSISTENT
            </div>
            <h1 id="page-title">
              Einfach darüber
              <br />
              <span>sprechen.</span>
            </h1>
            <p>
              Fragen zur Krankenversicherung?
              <br className="mobile-break" /> Wir nehmen uns einen Moment dafür.
            </p>
          </div>
          <div className="intro-aside">
            <div className="privacy-icon">
              <Icon name="shield" size={23} />
            </div>
            <p>
              Eine Frage stellen.
              <br />
              In Ruhe verstehen.
            </p>
            <span>KI-Demo · keine persönlichen Daten angeben</span>
          </div>
        </section>

        <div className="workspace" id="conversation">
          <section
            className={`call-card phase-${phase}`}
            aria-labelledby="call-heading"
          >
            <div className="card-top">
              <h2 id="call-heading">
                <span className="section-number">01</span> Dein Gespräch
              </h2>
              <span
                className={`connection-badge ${conversation.connected ? "is-connected" : ""}`}
              >
                <i />
                {!conversation.online
                  ? "Offline"
                  : conversation.connected
                    ? mock
                      ? "Mock verbunden"
                      : "Server verbunden"
                    : "Nicht verbunden"}
              </span>
            </div>
            <div className="call-body">
              <div
                className="voice-visual"
                style={{ "--level": conversation.level } as CSSProperties}
                aria-hidden="true"
              >
                <div className="orbit orbit-one" />
                <div className="orbit orbit-two" />
                <div className="voice-orb">
                  <div className="orb-shine" />
                  <div className="sound-bars">
                    {[0, 1, 2, 3, 4].map((bar) => (
                      <i
                        key={bar}
                        style={{
                          height: `${(bar % 2 ? 18 : bar === 2 ? 30 : 10) + conversation.level * (20 + bar * 7)}px`,
                        }}
                      />
                    ))}
                  </div>
                </div>
                <span className="orb-spark spark-one" />
                <span className="orb-spark spark-two" />
              </div>
              <div className="call-status" role="status" aria-live="polite">
                <span className={active ? "status-dot active" : "status-dot"} />
                {phaseLabels[phase]}
              </div>
              <p className="call-instruction">
                {phase === "listening"
                  ? "Sprich deine Frage. Zum Senden noch einmal klicken."
                  : phase === "speaking"
                    ? "Du kannst die Antwort jederzeit unterbrechen."
                    : phase === "thinking"
                      ? "Deine Aufnahme wird verarbeitet. Du kannst neu ansetzen."
                      : "Ein Klick. Deine Frage. Ein Gespräch."}
              </p>
              <button
                ref={micButton}
                className={`mic-button ${phase === "listening" ? "recording" : ""}`}
                onClick={primaryAction}
                disabled={busy || (!conversation.online && mode === "server")}
                aria-keyshortcuts="Alt+M"
                aria-label={buttonLabel}
              >
                <Icon name={phase === "listening" ? "stop" : "mic"} />
                <span>{buttonLabel}</span>
              </button>
              <div className="call-secondary">
                {conversation.connected || busy ? (
                  <button className="text-button" onClick={conversation.end}>
                    Gespräch beenden <Icon name="close" size={14} />
                  </button>
                ) : (
                  <span>
                    <kbd>⌥</kbd> / <kbd>Alt</kbd> + <kbd>M</kbd> zum Sprechen
                  </span>
                )}
                {(phase === "speaking" ||
                  phase === "thinking" ||
                  conversation.audioBlocked) && (
                  <button
                    className="text-button"
                    onClick={conversation.interrupt}
                  >
                    Antwort stoppen
                  </button>
                )}
              </div>
              {conversation.audioBlocked && (
                <button
                  className="audio-unlock"
                  onClick={conversation.resumeAudio}
                >
                  <Icon name="sound" size={18} /> Audioantwort abspielen
                </button>
              )}
            </div>
            {(conversation.error || conversation.notice) && (
              <div
                className={
                  conversation.error ? "message error-message" : "message"
                }
                role={conversation.error ? "alert" : "status"}
              >
                {conversation.error || conversation.notice}
              </div>
            )}
            <div className="call-settings">
              <label>
                <span>Antwortsprache</span>
                <select
                  value={language}
                  onChange={(event) =>
                    setLanguage(event.target.value as Language)
                  }
                  disabled={active || busy}
                >
                  {languages.map((item) => (
                    <option key={item.value} value={item.value}>
                      {item.label}
                    </option>
                  ))}
                </select>
              </label>
              <label className="speak-toggle">
                <input
                  type="checkbox"
                  checked={speak}
                  onChange={(event) => setSpeak(event.target.checked)}
                />
                <span>
                  Antwort vorlesen
                  <small>Optional · nur Hochdeutsch</small>
                </span>
              </label>
              <div className="fallback-label">
                <span className="fallback-icon">↗</span>
                <span>
                  Sprechknopf-Modus
                  <small>
                    {speak
                      ? "Aufnehmen → senden → zuhören"
                      : "Aufnehmen → senden → lesen"}
                  </small>
                </span>
              </div>
            </div>
            {language !== "de" && (
              <p className="language-note">{languageInfo.note}</p>
            )}
          </section>

          <section
            className="transcript-card"
            aria-labelledby="transcript-heading"
          >
            <div className="card-top">
              <h2 id="transcript-heading">
                <span className="section-number">02</span> Zum Mitlesen
              </h2>
              <span className="memory-label">Nur diese Sitzung</span>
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
                  <div className="quote-mark" aria-hidden="true">
                    “
                  </div>
                  <h3>Raum für deine Fragen.</h3>
                  <p>
                    Deine Worte und die Antwort erscheinen hier. Quellen findest
                    du direkt bei der Antwort.
                  </p>
                  <div className="example-question">
                    <span>ZUM BEISPIEL</span>
                    <p>
                      «Was ist eigentlich der Unterschied zwischen Franchise und
                      Selbstbehalt?»
                    </p>
                  </div>
                </div>
              ) : (
                turns.map((turn) => (
                  <article className="turn" key={turn.id}>
                    <div className="speaker-label">
                      <span className="user-avatar">Du</span>
                      <span>
                        Deine Frage {turn.partial ? "· wird erkannt" : ""}
                      </span>
                      {turn.language && <small>{turn.language}</small>}
                    </div>
                    <p className="user-text">
                      {turn.transcript ||
                        (turn.failed
                          ? "Diese Aufnahme wurde nicht verarbeitet."
                          : phase === "listening" && turn === latest
                            ? "Aufnahme läuft … Das Transkript folgt nach dem Senden."
                            : "Transkript wird verarbeitet …")}
                    </p>
                    {turn.answer && (
                      <div className="assistant-answer">
                        <div className="speaker-label">
                          <span className="bot-avatar">✳</span>
                          <span>CSS KI-Assistent</span>
                          {turn.behavior && (
                            <small>{behaviorLabels[turn.behavior]}</small>
                          )}
                        </div>
                        <p>{turn.answer}</p>
                        {turn.sources.length > 0 ? (
                          <div className="sources">
                            <h4>Quellen zur Antwort</h4>
                            {turn.sources.map((source, index) => {
                              const href = safeLink(source.url);
                              return href ? (
                                <a
                                  href={href}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  key={index}
                                >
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
                                      target={
                                        href.startsWith("http")
                                          ? "_blank"
                                          : undefined
                                      }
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
                      </div>
                    )}
                  </article>
                ))
              )}
            </div>
            <div className="transcript-footer">
              <span>
                {detectedLanguage
                  ? `Erkannt: ${detectedLanguage}`
                  : "Transkript nach dem Senden"}
                {detectedLanguage && language === "de-CH"
                  ? " · Dialekt ungeprüft"
                  : ""}
              </span>
              <button
                className="text-button"
                disabled={!turns.length}
                onClick={conversation.clear}
              >
                Verlauf löschen
              </button>
            </div>
          </section>
        </div>

        <section
          className={`mode-banner ${mock ? "demo" : ""}`}
          aria-label="Betriebsmodus"
        >
          <div>
            <span className="mode-tag">{mock ? "DEMO" : "LOKAL"}</span>
            <p>
              {mode === "mock" ? (
                <>
                  <strong>Du testest gerade die Oberfläche.</strong> Echte
                  Mikrofonaufnahme, vorbereitete Audioantwort. Keine
                  Spracherkennung oder Versicherungsberatung.
                </>
              ) : capabilities?.mock ? (
                <>
                  <strong>Lokale Sprache, Demo-Antwort.</strong>{" "}
                  {capabilities.asr
                    ? "Whisper erkennt deine Aufnahme."
                    : "ASR ist noch nicht konfiguriert."}{" "}
                  Die fachliche Core-Logik ist nicht verbunden.
                </>
              ) : (
                <>
                  <strong>Verbindung mit deinem Sprachserver.</strong>{" "}
                  {capabilities
                    ? `${capabilities.asr ? "ASR bereit" : "ASR fehlt"} · ${capabilities.tts ? "Audioausgabe bereit" : "Audioausgabe fehlt"}`
                    : "Der Server meldet seine verfügbaren Funktionen beim Gesprächsstart."}
                </>
              )}
            </p>
          </div>
          <label>
            <span className="sr-only">Betriebsmodus wählen</span>
            <select
              value={mode}
              disabled={active || busy}
              onChange={(event) => {
                modeChosen.current = true;
                setMode(event.target.value as "mock" | "server");
              }}
            >
              <option value="mock">UI-Mock</option>
              <option value="server">Lokaler Sprachserver</option>
            </select>
          </label>
        </section>
        <div className="trust-row">
          <Icon name="shield" size={18} />
          <p>
            Du sprichst mit einer KI. Bitte keine Versichertennummern,
            persönlichen Rechnungsdaten oder Gesundheitsangaben nennen. Keine
            medizinische Beratung.
          </p>
          <span>Keine dauerhafte Speicherung</span>
        </div>
        <AudioLab enabled={mode === "server" && !active && !busy} />
      </main>
      <footer className="site-footer">
        <span>
          404 Sleep Not Found <span>×</span> Hack Apertus Basel
        </span>
        <span>Ein Prototyp. Für verständliche Antworten.</span>
      </footer>
    </>
  );
}
