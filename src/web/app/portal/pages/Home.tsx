import { usePortal } from "../context";
import { CUSTOMER, DEDUCTIBLE, OPEN_PAYMENTS, RETENTION } from "../data";
import { PIcon } from "../icons";
import { navigate } from "../router";
import { Card, PhotoPlaceholder, Progress, Section, Tile } from "../ui";

/** 4.1 Home: Versicherung, Relevant für dich, Direkt erledigen, Empfehlung. */
export function HomePage() {
  const { ask } = usePortal();
  const latest = OPEN_PAYMENTS[0];
  return (
    <div className="m-page">
      <h1 className="m-hello">Hallo {CUSTOMER.firstName}</h1>
      <div className="m-two-col">
        <div className="m-col">
          <Section title="Versicherung">
            <InsuranceCard />
          </Section>
          <Section title="Direkt erledigen">
            <div className="m-tiles">
              <Tile icon="upload" label="Rechnung einreichen" onClick={() => navigate("/invoice/send-invoice")} />
              <Tile icon="search-check" label="Was zahlt die CSS?" onClick={() => navigate("/insurance/benefit-check")} />
              <Tile icon="medkit" label="Medizinische Hilfe" onClick={() => navigate("/health/medical-help")} />
              <Tile icon="mic" label="Assistent fragen" onClick={() => ask()} accent />
            </div>
          </Section>
        </div>
        <div className="m-col">
          <Section title="Relevant für dich">
            <button
              className="m-card is-hover m-relevant"
              onClick={() => navigate(`/invoice/benefit-statement/${latest.id}`)}
            >
              <span className="m-row-icon is-cyan">
                <PIcon name="coins" size={24} />
              </span>
              <span className="m-row-text">
                <b>Neue Leistungsabrechnung</b>
                <small>
                  Du bezahlst: <b>CHF {latest.amount}</b>
                </small>
              </span>
              <PIcon name="chevron-right" size={18} />
            </button>
          </Section>
          <Section title="Empfohlen für dich">
            <a
              className="m-card is-hover m-teaser"
              href="https://www.enjoy365.ch"
              target="_blank"
              rel="noopener noreferrer"
            >
              <div className="m-teaser-text">
                <b>enjoy365 Gesundheitsshop</b>
                <span>Profitiere von attraktiven Angeboten und Top-Deals.</span>
              </div>
              <PhotoPlaceholder label="Teaser" className="m-teaser-photo" />
            </a>
          </Section>
        </div>
      </div>
    </div>
  );
}

export function InsuranceCard() {
  return (
    <Card className="m-insurance">
      <div className="m-insurance-head">
        <div>
          <b>{CUSTOMER.name}</b>
          <small>{CUSTOMER.insuredNumber}</small>
        </div>
        <span className="m-avatar" aria-hidden="true">
          {CUSTOMER.initials}
        </span>
      </div>
      <Progress label="Franchise" used={DEDUCTIBLE.used} total={DEDUCTIBLE.total} tone="deductible" />
      <Progress label="Selbstbehalt" used={RETENTION.used} total={RETENTION.total} tone="retention" />
      <button className="m-card-foot" onClick={() => navigate("/insurance")}>
        Zur Versicherung <PIcon name="chevron-right" size={16} />
      </button>
    </Card>
  );
}
