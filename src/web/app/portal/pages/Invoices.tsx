import { useRef, useState } from "react";
import type { DragEvent } from "react";
import { usePortal } from "../context";
import {
  CO_PAYMENT_TOTAL,
  CSS_PAYS_TOTAL,
  CUSTOMER,
  DEDUCTIBLE,
  INVOICED,
  MONTHLY,
  MONTHS,
  OPEN_PAYMENTS,
  PROVIDER,
  RETENTION,
} from "../data";
import type { OpenPayment } from "../data";
import { PIcon } from "../icons";
import { navigate } from "../router";
import {
  AskButton,
  Card,
  DemoHint,
  EmptyState,
  ListRow,
  Notice,
  PageHead,
  PhotoPlaceholder,
  Pills,
  Section,
} from "../ui";

const SubmitAction = () => (
  <button className="m-grey-pill" onClick={() => navigate("/invoice/send-invoice")}>
    Rechnung einreichen <PIcon name="upload" size={16} />
  </button>
);

/** 4.6 Rechnungen (Übersicht) */
export function InvoicesPage() {
  return (
    <div className="m-page">
      <PageHead title="Rechnungen" actions={<SubmitAction />} />
      <OpenPayments />
      <Section title="Eingereicht">
        <EmptyState text="Es werden keine Rechnungen bearbeitet" />
        <ListRow title="Alle eingereichten Rechnungen" to="/invoice/submitted" tone="grey" />
      </Section>
      <Section title="Abgerechnet">
        <div className="m-list">
          <ListRow icon="user" title={CUSTOMER.name} subtitle={`2026 · CSS zahlt CHF ${CSS_PAYS_TOTAL}`} to="/invoice/invoiced" />
        </div>
      </Section>
      <Section title="Beliebte Optionen">
        <div className="m-list is-compact">
          <ListRow icon="card" title="Zahlungsart ändern" to="/profile/settings/payment-method" tone="grey" />
          <ListRow icon="search-check" title="Was zahlt die CSS?" to="/insurance/benefit-check" tone="grey" />
        </div>
      </Section>
    </div>
  );
}

function OpenPayments() {
  return (
    <Card className="m-payments">
      <div className="m-payments-head">
        <h2>Offene Zahlungen</h2>
        <span className="m-count">{OPEN_PAYMENTS.length}</span>
      </div>
      {OPEN_PAYMENTS.map((payment) => (
        <PaymentRow key={payment.id} payment={payment} />
      ))}
    </Card>
  );
}

function PaymentRow({ payment }: { payment: OpenPayment }) {
  const benefit = payment.kind === "benefit";
  return (
    <div className={`m-payment ${payment.overdue ? "is-overdue" : ""}`}>
      <span className="m-row-icon is-navy">
        <PIcon name={benefit ? "coins" : "document"} size={22} />
      </span>
      <div className="m-payment-title">
        <b>{payment.title}</b>
        <small>{payment.period}</small>
      </div>
      <div className="m-payment-status">
        {payment.overdue ? (
          <>
            <PIcon name="warning" size={18} /> Überfällig, Betreibung möglich
          </>
        ) : (
          <>
            <PIcon name="clock" size={18} /> Zahlung per eBill. Fällig am {payment.due}
          </>
        )}
      </div>
      <div className="m-payment-amount">
        <small>Sie bezahlen</small>
        <b>CHF {payment.amount}</b>
      </div>
      <button
        className={`m-btn ${payment.overdue ? "is-primary" : "is-secondary"} is-small`}
        onClick={() => navigate(benefit ? `/invoice/benefit-statement/${payment.id}` : "/invoice/payments")}
        aria-label={`Details: ${payment.title} ${payment.period}`}
      >
        Details
      </button>
    </div>
  );
}

/** 4.7 Zahlungen */
export function PaymentsPage() {
  return (
    <div className="m-page">
      <PageHead title="Zahlungen" actions={<SubmitAction />} />
      <OpenPayments />
    </div>
  );
}

/** 4.7 Eingereicht */
export function SubmittedPage() {
  const [tab, setTab] = useState<"progress" | "rejected">("progress");
  return (
    <div className="m-page">
      <PageHead title="Eingereicht" actions={<SubmitAction />} />
      <Pills
        label="Status"
        value={tab}
        onChange={setTab}
        options={[
          { value: "progress", label: "In Bearbeitung" },
          { value: "rejected", label: "Abgelehnt" },
        ]}
      />
      <EmptyState
        text={tab === "progress" ? "Es werden keine Rechnungen bearbeitet" : "Keine abgelehnten Rechnungen"}
      />
      <ListRow title="Abgerechnet" to="/invoice/invoiced" tone="grey" />
    </div>
  );
}

/** 4.16 Abgerechnet: Jahresübersicht mit gestapeltem Balkendiagramm. */
export function InvoicedPage() {
  const [hint, setHint] = useState("");
  const max = Math.max(...MONTHLY.map((month) => month.css + month.own));
  return (
    <div className="m-page">
      <PageHead
        title="Abgerechnet"
        actions={
          <button className="m-grey-pill" onClick={() => setHint("Demo: Filter sind im Prototyp nicht umgesetzt.")}>
            <PIcon name="sliders" size={16} /> Filter
          </button>
        }
      />
      {hint && <DemoHint>{hint}</DemoHint>}
      <button className="m-pill is-white" onClick={() => setHint("Demo: Im Prototyp gibt es nur das Jahr 2026.")}>
        2026 <PIcon name="chevron-down" size={14} />
      </button>
      <Card className="m-chart-card">
        <div className="m-chart" role="img" aria-label="Monatliche Kosten 2026: CSS zahlt und Eigenbeteiligung">
          {MONTHLY.map((month, index) => (
            <div className="m-bar" key={MONTHS[index]} title={`${MONTHS[index]}: CSS ${month.css.toFixed(2)} · Eigenbeteiligung ${month.own.toFixed(2)}`}>
              <div className="m-bar-stack">
                <span className="is-css" style={{ height: `${(month.css / max) * 100}%` }} />
                <span className="is-own" style={{ height: `${(month.own / max) * 100}%` }} />
              </div>
              <small>{MONTHS[index]}</small>
            </div>
          ))}
        </div>
        <div className="m-chart-legend" aria-hidden="true">
          <span className="is-css">CSS zahlt</span>
          <span className="is-own">Ihre Eigenbeteiligung</span>
        </div>
        <div className="m-totals">
          <div>
            <small>Ihre Eigenbeteiligung</small>
            <b className="is-own">{CO_PAYMENT_TOTAL}</b>
            <dl>
              <div>
                <dt>Franchise</dt>
                <dd>
                  {DEDUCTIBLE.used.toFixed(2)} / {DEDUCTIBLE.total}
                </dd>
              </div>
              <div>
                <dt>Selbstbehalt</dt>
                <dd>
                  {RETENTION.used.toFixed(2)} / {RETENTION.total}
                </dd>
              </div>
            </dl>
          </div>
          <div>
            <small>CSS zahlt</small>
            <b className="is-css">{CSS_PAYS_TOTAL}</b>
            <dl>
              <div>
                <dt>Grundversicherung</dt>
                <dd>{CSS_PAYS_TOTAL}</dd>
              </div>
            </dl>
          </div>
        </div>
      </Card>
      {INVOICED.map((group) => (
        <Section title={group.month} key={group.month}>
          <div className="m-list">
            {group.items.map((item) => (
              <button
                className="m-card is-hover m-invoiced"
                key={item.date + item.provider}
                onClick={() => navigate(`/invoice/benefit-statement/${OPEN_PAYMENTS[0].id}`)}
              >
                <span className="m-invoiced-head">
                  <b>{item.date}</b>
                  <small>{item.provider}</small>
                  <PIcon name="chevron-right" size={18} />
                </span>
                <span className="m-invoiced-cols">
                  <span>
                    <small>CSS</small>
                    {item.css}
                  </span>
                  <span>
                    <small>Eigenbeteiligung</small>
                    {item.own}
                  </span>
                  <span>
                    <small>Total</small>
                    <b>{item.total}</b>
                  </span>
                </span>
              </button>
            ))}
          </div>
        </Section>
      ))}
    </div>
  );
}

/** 4.8 / 4.17 Leistungsabrechnung (Prozessseite). */
export function BenefitStatementPage({ id }: { id: string }) {
  const { ask } = usePortal();
  const payment = OPEN_PAYMENTS.find((item) => item.id === id) ?? OPEN_PAYMENTS[0];
  const [extension, setExtension] = useState(false);
  const [hint, setHint] = useState("");
  return (
    <div className="m-page is-narrow">
      <PageHead title="Leistungsabrechnung" back="/invoice" />
      <dl className="m-meta">
        <div>
          <dt>Abrechnung vom</dt>
          <dd>{payment.period}</dd>
        </div>
        <div>
          <dt>Rechnungsnummer</dt>
          <dd>000000000000</dd>
        </div>
      </dl>
      <Card className="m-due">
        <small>Sie bezahlen</small>
        <b className="m-due-amount">CHF {payment.amount}</b>
        <span className={`m-due-status ${payment.overdue ? "is-overdue" : ""}`}>
          {payment.overdue ? (
            <>
              <PIcon name="warning" size={18} /> Überfällig, Betreibung möglich
            </>
          ) : (
            <>
              Zahlung per eBill. Fällig am {extension ? "verlängert (+28 Tage)" : payment.due} <PIcon name="clock" size={18} />
            </>
          )}
        </span>
        <p className="m-muted">Bitte geben Sie die Zahlung in Ihrem eBill-Postfach frei.</p>
      </Card>
      <Notice
        tone="grey"
        icon="calendar"
        title="Zahlungsfrist verlängern"
        action={
          extension ? (
            <span className="m-ok">
              <PIcon name="check-circle" size={18} /> Demo: Verlängerung angefragt (nichts gesendet)
            </span>
          ) : (
            <button className="m-btn is-primary is-small" onClick={() => setExtension(true)}>
              Verlängerung anfragen
            </button>
          )
        }
      >
        Brauchen Sie mehr Zeit? Sie können die Zahlungsfrist einmal um 28 Tage verlängern.
      </Notice>
      <AskButton
        label="Fragen zu dieser Abrechnung? Assistent fragen"
        onAsk={() =>
          ask(`Ich habe eine Leistungsabrechnung über CHF ${payment.amount}. Warum muss ich das selbst bezahlen?`)
        }
      />
      <Section title="Für Sie abgerechnet">
        <p className="m-muted">Diese Rechnung haben wir direkt bezahlt.</p>
        <Card className="m-settled">
          <div>
            <b>06.11. – 20.11.2026</b>
            <small>{PROVIDER}</small>
          </div>
          <div className="m-payment-amount">
            <small>Sie bezahlen</small>
            <b>CHF {payment.amount}</b>
          </div>
          <button className="m-btn is-primary is-small" onClick={() => setHint("Demo: Die Rechnungsdetails sind im Prototyp nicht umgesetzt.")}>
            Details ansehen
          </button>
        </Card>
        {hint && <DemoHint>{hint}</DemoHint>}
      </Section>
      <ListRow
        icon="document"
        title="Leistungsabrechnung als PDF"
        tone="grey"
        onClick={() => setHint("Demo: Im Prototyp gibt es kein PDF.")}
      />
    </div>
  );
}

/** 4.9 Rechnung einreichen (Prozessseite). Datei bleibt im Browser. */
export function SubmitInvoicePage() {
  const picker = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<{ name: string; size: number } | null>(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const [done, setDone] = useState(false);
  const [teaser, setTeaser] = useState(true);

  function take(selected?: File) {
    if (!selected) return;
    if (selected.size > 20 * 1024 * 1024) {
      setError("Die Datei ist grösser als 20 MB.");
      return;
    }
    setError("");
    // Nur Name und Grösse merken: Der Prototyp liest und sendet nichts.
    setFile({ name: selected.name, size: selected.size });
  }

  function onDrop(event: DragEvent) {
    event.preventDefault();
    setDragging(false);
    take(event.dataTransfer.files[0]);
  }

  if (done)
    return (
      <div className="m-page is-narrow">
        <PageHead title="Rechnung einreichen" back="/invoice" />
        <Card className="m-success">
          <PIcon name="check-circle" size={40} />
          <b>Demo: Rechnung «{file?.name}» wäre jetzt eingereicht.</b>
          <p className="m-muted">Im Prototyp wird nichts hochgeladen oder gespeichert.</p>
          <button className="m-btn is-primary" onClick={() => navigate("/invoice")}>
            Zu den Rechnungen
          </button>
        </Card>
      </div>
    );

  return (
    <div className="m-page is-narrow">
      <PageHead title="Rechnung einreichen" back="/invoice" />
      <div
        className={`m-dropzone ${dragging ? "is-dragging" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <PIcon name="upload" size={34} strokeWidth={1.4} />
        {file ? (
          <p>
            <b>{file.name}</b> · {(file.size / 1024).toFixed(0)} KB
          </p>
        ) : (
          <p>
            Datei hierher ziehen oder auf «Datei auswählen» klicken
            <small>(max. 20 MB)</small>
          </p>
        )}
        <button className="m-btn is-primary" onClick={() => picker.current?.click()}>
          <PIcon name="upload" size={18} /> {file ? "Andere Datei wählen" : "Datei auswählen"}
        </button>
        <input
          ref={picker}
          type="file"
          accept="application/pdf,image/*"
          hidden
          onChange={(event) => take(event.target.files?.[0])}
        />
        {error && (
          <p className="m-error" role="alert">
            {error}
          </p>
        )}
      </div>
      <Section title="Wichtig">
        <ul className="m-bullets">
          <li>Die Rechnung ist vollständig.</li>
          <li>Das Blatt mit dem QR-Code liegt bei, falls vorhanden.</li>
          <li>Alle Seiten sind gut lesbar und in der richtigen Reihenfolge.</li>
          <li>Der Rückforderungsbeleg liegt bei, falls vorhanden.</li>
        </ul>
      </Section>
      <div className="m-form-actions">
        <button className="m-link" onClick={() => navigate("/invoice")}>
          Abbrechen
        </button>
        <button className="m-btn is-primary" disabled={!file} onClick={() => setDone(true)}>
          Jetzt einreichen
        </button>
      </div>
      {teaser && (
        <aside className="m-app-teaser" aria-label="App-Hinweis">
          <button className="m-teaser-close" onClick={() => setTeaser(false)} aria-label="Teaser schliessen">
            <PIcon name="close" size={16} />
          </button>
          <PhotoPlaceholder label="App" className="m-app-teaser-photo" />
          <div>
            <b>Noch einfacher</b>
            <p>Rechnung fotografieren und direkt mit der myCSS-App einreichen.</p>
            <span className="m-app-links">
              <span>iOS-App</span>
              <span>Android-App</span>
            </span>
          </div>
        </aside>
      )}
    </div>
  );
}
