import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { usePortal } from "../context";
import { ADVISOR, DEDUCTIBLE, DOCTOR, POLICY, POPULAR_SEARCHES, RETENTION, SEARCH_DETAILS } from "../data";
import { PIcon } from "../icons";
import type { PortalIconName } from "../icons";
import { navigate } from "../router";
import {
  AdvisorCard,
  AskButton,
  Card,
  DemoHint,
  EmptyState,
  ListRow,
  Notice,
  PageHead,
  Progress,
  Section,
} from "../ui";

/** 4.10 Versicherung, 4.22 Tab «Weitere». */
export function InsurancePage({ tab }: { tab: "health" | "other" }) {
  const { ask } = usePortal();
  const [hint, setHint] = useState("");
  const demo = (text: string) => () => setHint(`Demo: ${text}`);
  return (
    <div className="m-page">
      <PageHead title="Versicherung" />
      <div className="m-segment" role="tablist" aria-label="Versicherungsart">
        <button role="tab" aria-selected={tab === "health"} className={tab === "health" ? "is-active" : ""} onClick={() => navigate("/insurance")}>
          Krankenversicherung
        </button>
        <button role="tab" aria-selected={tab === "other"} className={tab === "other" ? "is-active" : ""} onClick={() => navigate("/insurance/other")}>
          Weitere
        </button>
      </div>
      {hint && <DemoHint>{hint}</DemoHint>}

      {tab === "health" ? (
        <div className="m-two-col">
          <div className="m-col">
            <Section
              title="Grundversicherung"
              action={
                <button className="m-icon-btn" aria-label="Grundversicherung anpassen" title="Grundversicherung anpassen" onClick={demo("Anpassen der Grundversicherung ist im Prototyp nicht möglich.")}>
                  <PIcon name="pen" size={18} />
                </button>
              }
            >
              <Card className="m-stack">
                <div>
                  <b className="m-model-title">{POLICY.modelLong}</b>
                  <small className="m-muted">gültig bis {POLICY.validUntil}</small>
                </div>
                <Progress label="Franchise" used={DEDUCTIBLE.used} total={DEDUCTIBLE.total} tone="deductible" />
                <Progress label="Selbstbehalt" used={RETENTION.used} total={RETENTION.total} tone="retention" />
                <button className="m-card-foot" onClick={demo("Die Versicherungsdetails sind im Prototyp nicht umgesetzt.")}>
                  Prämie pro Monat <b>{POLICY.premium}</b> <PIcon name="chevron-right" size={16} />
                </button>
              </Card>
              <AskButton label="Franchise und Selbstbehalt erklären lassen" onAsk={() => ask("Was ist der Unterschied zwischen Franchise und Selbstbehalt?")} />
            </Section>
            <Section title="Zusatzversicherung">
              <EmptyState text="Keine Zusatzversicherung" icon="info" />
              <p className="m-muted">
                Zusatzversicherungen ergänzen die Grundversicherung, zum Beispiel für Alternativmedizin, Zahnbehandlungen oder das Spital.
              </p>
              <div className="m-list is-compact">
                <ListRow icon="coins" title="Prämie berechnen" tone="grey" onClick={demo("Der Prämienrechner ist im Prototyp nicht umgesetzt.")} />
                <ListRow icon="user" title="Persönliche Beratung" tone="grey" onClick={demo("Terminvereinbarung ist im Prototyp nicht umgesetzt.")} />
              </div>
            </Section>
          </div>
          <div className="m-col">
            <Section title="Ihre Beratung">
              <Card>
                <AdvisorCard name={ADVISOR.name} agency={ADVISOR.agency} />
              </Card>
            </Section>
            <Section title="Beliebte Optionen">
              <div className="m-list">
                <ListRow icon="search-check" title="Was zahlt die CSS?" to="/insurance/benefit-check" />
                <ListRow icon="mic" iconTone="purple" title="Assistent fragen" subtitle="Franchise, Selbstbehalt, Rechnungen" onClick={() => ask()} />
                <ListRow icon="warning" title="Unfall melden" to="/notifications/accident-report" />
                <ListRow icon="document" title="Versicherungsbestätigung bestellen" onClick={demo("Bestellungen sind im Prototyp deaktiviert.")} />
                <ListRow icon="card" title="Neue Versichertenkarte bestellen" onClick={demo("Bestellungen sind im Prototyp deaktiviert.")} />
                <ListRow icon="child" title="Ungeborenes Kind versichern" onClick={demo("Nicht umgesetzt.")} />
                <ListRow icon="download" title="Police herunterladen" to="/profile/documents/policies" />
              </div>
            </Section>
          </div>
        </div>
      ) : (
        <Section title="Noch mehr Schutz">
          <div className="m-grid-2">
            {(
              [
                ["Reiseversicherung", "Weltweit geschützt", "plane"],
                ["Privathaftpflicht", "Schutz für alle im Haushalt", "umbrella"],
                ["Hausratversicherung", "Sicherheit zu Hause und unterwegs", "sofa"],
                ["Rechtsschutz", "Hilfe bei Rechtsstreitigkeiten", "scale"],
              ] as [string, string, PortalIconName][]
            ).map(([title, subtitle, icon]) => (
              <div className="m-offer" key={title}>
                <span className="m-offer-icon">
                  <PIcon name={icon} size={26} />
                </span>
                <b>{title}</b>
                <small>{subtitle}</small>
                <button className="m-btn is-primary is-small" onClick={demo(`Prämienrechner «${title}» ist nicht umgesetzt.`)}>
                  Prämie berechnen
                </button>
              </div>
            ))}
          </div>
        </Section>
      )}
    </div>
  );
}

type Result = { term: string; detail: string };

/** 4.11 / 4.18 Was zahlt die CSS? (Prozessseite) */
export function BenefitCheckPage() {
  const { ask } = usePortal();
  const [query, setQuery] = useState("");
  const [picker, setPicker] = useState<string | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [booked, setBooked] = useState(false);

  useEffect(() => {
    if (!picker) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.code === "Escape") setPicker(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [picker]);

  function search(event: FormEvent) {
    event.preventDefault();
    const term = query.trim();
    if (!term) return;
    const match = Object.keys(SEARCH_DETAILS).find((key) => key.toLowerCase().includes(term.toLowerCase()));
    if (match) setPicker(match);
    else setResult({ term, detail: term });
  }

  function choose(term: string, detail: string) {
    setPicker(null);
    setQuery(detail);
    setResult({ term, detail });
  }

  return (
    <div className="m-page is-narrow">
      <PageHead title="Was zahlt die CSS?" back="/insurance" />
      <form className="m-search" onSubmit={search} role="search">
        <label>
          <span className={query ? "is-floating" : ""}>Suchbegriff eingeben</span>
          <input value={query} onChange={(event) => setQuery(event.target.value)} maxLength={80} />
        </label>
        <button type="submit" aria-label="Suchen">
          <PIcon name="search" size={20} />
        </button>
      </form>

      {result ? (
        <>
          <Notice tone="rose" icon="alert">
            Die CSS leistet an «{result.detail}» keinen Beitrag aus der Grundversicherung.
          </Notice>
          <AskButton
            label="Warum nicht? Assistent fragen"
            onAsk={() => ask(`Zahlt die Grundversicherung etwas an ${result.detail}?`)}
          />
          <Section title="Lücken mit einer Zusatzversicherung schliessen">
            <div className="m-advisor-box">
              <AdvisorCard
                name={ADVISOR.name}
                agency={ADVISOR.agency}
                action={
                  booked ? (
                    <span className="m-ok">
                      <PIcon name="check-circle" size={18} /> Demo: keine echte Terminanfrage
                    </span>
                  ) : (
                    <button className="m-btn is-primary is-small" onClick={() => setBooked(true)}>
                      Termin vereinbaren
                    </button>
                  )
                }
              />
            </div>
          </Section>
          <button
            className="m-link"
            onClick={() => {
              setResult(null);
              setQuery("");
              setBooked(false);
            }}
          >
            Neue Suche
          </button>
        </>
      ) : (
        <Section title="Beliebte Suchen">
          <div className="m-list is-compact">
            {POPULAR_SEARCHES.map((term) => (
              <ListRow key={term} title={term} onClick={() => setPicker(term)} />
            ))}
            <ListRow title="Alle Leistungen" tone="grey" onClick={() => ask("Welche Leistungen zahlt die Grundversicherung?")} />
          </div>
        </Section>
      )}

      {picker && (
        <div className="m-modal-backdrop" onClick={() => setPicker(null)}>
          <div
            className="m-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="m-modal-title"
            onClick={(event) => event.stopPropagation()}
          >
            <h2 id="m-modal-title">
              Was interessiert Sie genau? <span>«{picker}»</span>
            </h2>
            <div className="m-list is-compact">
              {(SEARCH_DETAILS[picker] ?? []).map((detail) => (
                <ListRow key={detail} title={detail} onClick={() => choose(picker, detail)} />
              ))}
            </div>
            <button className="m-link" onClick={() => setPicker(null)} autoFocus>
              Abbrechen
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

/** 4.19 Hausarztpraxis wechseln (Prozessseite) */
export function DoctorChangePage() {
  const [hint, setHint] = useState("");
  return (
    <div className="m-page is-narrow">
      <PageHead title="Hausarzt wechseln (Hausarztpraxis)" back="/health/medical-help" />
      <Card className="m-doctor">
        <span className="m-row-icon is-cyan">
          <PIcon name="medkit" size={22} />
        </span>
        <div>
          <b>{DOCTOR.name}</b>
          <small>
            {DOCTOR.street}, {DOCTOR.city}
          </small>
        </div>
      </Card>
      <Notice title="Gut zu wissen">Ein Wechsel ist auf den 1. des Folgemonats möglich.</Notice>
      {hint && <DemoHint>{hint}</DemoHint>}
      <div className="m-form-actions">
        <button className="m-link" onClick={() => navigate("/health/medical-help")}>
          Abbrechen
        </button>
        <button className="m-btn is-primary" onClick={() => setHint("Demo: Die Praxissuche ist im Prototyp nicht umgesetzt.")}>
          Auswahl ändern
        </button>
      </div>
    </div>
  );
}

/** 4.20 Unfall melden (Prozessseite) */
export function AccidentReportPage() {
  const [hint, setHint] = useState("");
  const demo = () => setHint("Demo: Das Formular wird im Prototyp nicht gestartet.");
  return (
    <div className="m-page is-narrow">
      <PageHead title="Unfall melden" back="/notifications" />
      <p className="m-lead">War es ein Unfall? Dann können Sie ihn online melden. Wir führen Sie Schritt für Schritt durch die Meldung.</p>
      <div className="m-list">
        <ListRow icon="warning" title="Unfall melden" onClick={demo} />
        <ListRow icon="calendar" title="Nachbehandlung melden" onClick={demo} />
        <ListRow icon="info" title="Kein Unfall? Behandlungsgrund melden" subtitle="Wir brauchen Angaben zu einer Rechnung." onClick={demo} />
      </div>
      {hint && <DemoHint>{hint}</DemoHint>}
      <Notice
        title="Unfallmeldung schon ausgefüllt?"
        action={
          <button className="m-btn is-white is-small" onClick={demo}>
            PDF hochladen
          </button>
        }
      >
        Sparen Sie Zeit und reichen Sie Ihre ausgefüllte Unfallmeldung direkt ein.
      </Notice>
    </div>
  );
}
