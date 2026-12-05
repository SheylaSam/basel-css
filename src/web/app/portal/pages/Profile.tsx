import { useState } from "react";
import { POLICIES } from "../data";
import type { Message } from "../data";
import { PIcon } from "../icons";
import { navigate } from "../router";
import { Card, DemoHint, EmptyState, ListRow, PageHead, Pills, Section } from "../ui";

/** 4.12 Mitteilungen */
export function MessagesPage({
  messages,
  onRead,
}: {
  messages: Message[];
  onRead: (id: string) => void;
}) {
  const [openId, setOpenId] = useState<string | null>(null);
  const [hint, setHint] = useState("");
  return (
    <div className="m-page">
      <PageHead
        title="Mitteilungen"
        actions={
          <button className="m-icon-btn" aria-label="Neue Nachricht" title="Neue Nachricht" onClick={() => setHint("Demo: Neue Nachrichten sind im Prototyp deaktiviert.")}>
            <PIcon name="pen" size={18} />
          </button>
        }
      />
      {hint && <DemoHint>{hint}</DemoHint>}
      <div className="m-list">
        {messages.map((message) => (
          <button
            key={message.id}
            className={`m-card is-hover m-message ${message.unread ? "is-unread" : ""}`}
            aria-expanded={openId === message.id}
            onClick={() => {
              onRead(message.id);
              setOpenId(openId === message.id ? null : message.id);
            }}
          >
            <span className="m-message-dot" aria-label={message.unread ? "ungelesen" : undefined} />
            <span className="m-message-body">
              <span className="m-message-top">
                <b>{message.subject}</b>
                <small>{message.date}</small>
              </span>
              <span className={openId === message.id ? "" : "m-clamp"}>
                {openId === message.id
                  ? `${message.preview.replace(" …", "")} Dies ist eine Demo-Mitteilung mit erfundenem Inhalt.`
                  : message.preview}
              </span>
            </span>
            <PIcon name="paperclip" size={18} />
          </button>
        ))}
      </div>
      <Section title="Aktionen">
        <div className="m-list is-compact">
          <ListRow icon="warning" title="Unfall melden" to="/notifications/accident-report" tone="grey" />
        </div>
      </Section>
    </div>
  );
}

/** 4.14 / 4.24 Dokumente */
export function DocumentsPage({ tab }: { tab: "tax" | "policies" }) {
  const [hint, setHint] = useState("");
  return (
    <div className="m-page">
      <PageHead title="Dokumente" />
      <Pills
        label="Dokumentart"
        value={tab}
        onChange={(value) => navigate(value === "tax" ? "/profile/documents" : "/profile/documents/policies")}
        options={[
          { value: "tax", label: "Steuerbescheinigungen" },
          { value: "policies", label: "Policen" },
        ]}
      />
      {tab === "tax" ? (
        <EmptyState text="Keine Dokumente vorhanden" icon="document" />
      ) : (
        <>
          {hint && <DemoHint>{hint}</DemoHint>}
          {POLICIES.map((group) => (
            <Section key={group.year} title={group.year} className="is-small-title">
              <div className="m-list">
                {group.items.map((item) => (
                  <ListRow
                    key={item.title}
                    icon="document"
                    title={item.title}
                    trailing={<small className="m-row-date">{item.date}</small>}
                    onClick={() => setHint(`Demo: «${item.title}» gibt es im Prototyp nicht als PDF.`)}
                  />
                ))}
              </div>
            </Section>
          ))}
        </>
      )}
    </div>
  );
}

/** 4.15 / 4.23 Einstellungen */
export function SettingsPage() {
  const [hint, setHint] = useState("");
  const blocked = (name: string) => () =>
    setHint(`Demo: «${name}» wird im Prototyp bewusst nicht geöffnet (sensible Daten).`);
  return (
    <div className="m-page is-narrow">
      <PageHead title="Einstellungen" />
      {hint && <DemoHint>{hint}</DemoHint>}
      <Section title="Profil ändern">
        <div className="m-list">
          <ListRow icon="user" title="Persönliche Daten" onClick={blocked("Persönliche Daten")} />
          <ListRow icon="mail" title="Versand von Dokumenten" onClick={blocked("Versand von Dokumenten")} />
        </div>
      </Section>
      <Section title="Konto verwalten">
        <div className="m-list">
          <ListRow icon="lock" title="Passwort" onClick={blocked("Passwort")} />
          <ListRow icon="globe" title="Sprache" to="/profile/settings/language" />
          <ListRow icon="card" title="Zahlungsart" to="/profile/settings/payment-method" />
          <ListRow icon="cookie" title="Cookies" onClick={blocked("Cookies")} />
        </div>
      </Section>
      <Section title="Rechtliche Hinweise">
        <div className="m-list is-compact">
          <ListRow icon="document" title="Nutzungsbedingungen" tone="grey" onClick={() => setHint("Demo: Rechtstexte sind Platzhalter.")} />
          <ListRow icon="shield" title="Datenschutz bei der CSS" tone="grey" onClick={() => setHint("Demo: Rechtstexte sind Platzhalter.")} />
        </div>
      </Section>
      <p className="m-version">Version v3.0.1850 · Demo</p>
    </div>
  );
}

const LANGUAGES = ["Deutsch", "Français", "Italiano", "English"];

/** 4.23 Sprache (Prozessseite) */
export function LanguagePage() {
  const [saved, setSaved] = useState("Deutsch");
  const [choice, setChoice] = useState("Deutsch");
  const [hint, setHint] = useState("");
  return (
    <div className="m-page is-narrow">
      <PageHead title="Sprache" back="/profile/settings" />
      <div className="m-radios" role="radiogroup" aria-label="Sprache">
        {LANGUAGES.map((language) => (
          <button
            key={language}
            role="radio"
            aria-checked={choice === language}
            className={`m-radio ${choice === language ? "is-checked" : ""}`}
            onClick={() => setChoice(language)}
          >
            {language}
            <span className="m-radio-dot" aria-hidden="true" />
          </button>
        ))}
      </div>
      {hint && <DemoHint>{hint}</DemoHint>}
      <div className="m-form-actions">
        <button className="m-link" onClick={() => navigate("/profile/settings")}>
          Abbrechen
        </button>
        <button
          className="m-btn is-primary"
          disabled={choice === saved}
          onClick={() => {
            setSaved(choice);
            setHint(`Demo: «${choice}» gespeichert. Die Oberfläche bleibt im Prototyp deutsch.`);
          }}
        >
          Speichern
        </button>
      </div>
    </div>
  );
}

/** 4.23 Zahlungsart */
export function PaymentMethodPage() {
  const [tab, setTab] = useState<"by" | "to">("by");
  const [hint, setHint] = useState("");
  return (
    <div className="m-page is-narrow">
      <PageHead title="Zahlungsart" back="/profile/settings" />
      <Pills
        label="Richtung"
        value={tab}
        onChange={setTab}
        options={[
          { value: "by", label: "Von Ihnen" },
          { value: "to", label: "An Sie" },
        ]}
      />
      <p className="m-lead">{tab === "by" ? "So bezahlen Sie Ihre Rechnungen." : "So erhalten Sie Rückzahlungen."}</p>
      <Card className="m-field-card">
        <small>Zahlungsart</small>
        <b>{tab === "by" ? "eBill" : "Bankkonto (Platzhalter)"}</b>
      </Card>
      {hint && <DemoHint>{hint}</DemoHint>}
      <Section title="Beliebte Optionen">
        <div className="m-list is-compact">
          <ListRow icon="card" title="Lastschriftverfahren (LSV) / Debit Direct (DD)" tone="grey" onClick={() => setHint("Demo: Nicht umgesetzt.")} />
          <ListRow icon="info" title="Antworten auf Ihre Fragen" tone="grey" onClick={() => setHint("Demo: Nicht umgesetzt.")} />
        </div>
      </Section>
    </div>
  );
}
