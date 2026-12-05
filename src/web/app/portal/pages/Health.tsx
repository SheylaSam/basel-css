import { useState } from "react";
import { usePortal } from "../context";
import { DOCTOR, POLICY } from "../data";
import { PIcon } from "../icons";
import { navigate } from "../router";
import { AskButton, Card, DemoHint, ListRow, PageHead, PhotoPlaceholder, Section } from "../ui";

/** 4.2 Gesundheit */
export function HealthPage() {
  const [hint, setHint] = useState("");
  return (
    <div className="m-page">
      <PageHead title="Gesundheit" />
      <button className="m-card is-hover m-feature" onClick={() => navigate("/health/medical-help")}>
        <div>
          <b>Medizinische Hilfe</b>
          <span>Medizinische Versorgung rund um die Uhr</span>
        </div>
        <span className="m-feature-icon is-pink">
          <PIcon name="medkit" size={30} />
        </span>
        <span className="m-card-foot as-text">
          Zur Übersicht <PIcon name="chevron-right" size={16} />
        </span>
      </button>
      <Section title="Gesundheitstipps für Sie">
        <div className="m-list">
          <ListRow
            icon="child"
            iconTone="pink"
            title="Kids Line"
            subtitle="Hilfe bei Notfällen mit Kindern, rund um die Uhr"
            onClick={() => setHint("Demo: Hier würde sich das Telefon-Modal der Kids Line öffnen (keine echte Nummer).")}
          />
          <ListRow icon="heart" iconTone="pink" title="Gesundheitsangebote" subtitle="Unterstützt in jeder Lebenslage" to="/health/health-offers" />
          <ListRow icon="activity" iconTone="pink" title="active365 & enjoy365" subtitle="Gesunder Lebensstil wird belohnt" to="/health/365" />
          <ListRow icon="coins" iconTone="pink" title="Gesundheitskonto" subtitle="Beiträge an Ihre Gesundheit" to="/health/health-account" />
        </div>
        {hint && <DemoHint>{hint}</DemoHint>}
      </Section>
    </div>
  );
}

/** 4.3 Medizinische Hilfe */
export function MedicalHelpPage() {
  const [hint, setHint] = useState("");
  const { ask } = usePortal();
  const demo = (text: string) => () => setHint(`Demo: ${text}`);
  return (
    <div className="m-page">
      <PageHead title="Medizinische Hilfe" back="/health" />
      <Card className="m-model">
        <small className="m-eyebrow">Ihr Versicherungsmodell</small>
        <b className="m-model-title">{POLICY.modelLong}</b>
        <p>Ihre Praxis ist immer Ihre erste Anlaufstelle.</p>
        <button className="m-btn is-secondary" onClick={() => ask("Wie funktioniert das Hausarztmodell?")}>
          So funktioniert's
        </button>
      </Card>
      <div className="m-list">
        <ListRow icon="medkit" title="Ihre Hausarztpraxis" subtitle={`${DOCTOR.name}, ${DOCTOR.street}, ${DOCTOR.city}`} />
        <ListRow icon="child" title="Kids Line anrufen" subtitle="Bei Notfällen mit Kindern, 24/7" onClick={demo("Anruf bei der Kids Line ist im Prototyp deaktiviert.")} />
        <ListRow icon="phone" title="Medizinische Beratung 24/7" subtitle="Fachperson anrufen" onClick={demo("Telefonberatung ist im Prototyp deaktiviert.")} />
      </div>
      {hint && <DemoHint>{hint}</DemoHint>}
      <div className="m-list is-compact">
        <ListRow icon="warning" title="Unfall melden" to="/notifications/accident-report" tone="grey" />
        <ListRow icon="pen" title="Hausarztpraxis wechseln" to="/insurance/doctor-mutation" tone="grey" />
      </div>
      <Section title="Weitere Angebote">
        <div className="m-list">
          <ListRow icon="search" title="Symptome prüfen mit der Well-App" subtitle="Ersteinschätzung online" onClick={demo("Externe App, im Prototyp nicht verlinkt.")} />
          <ListRow icon="user" title="Zweitmeinung" subtitle="Unabhängige Fachmeinung einholen" onClick={demo("Zweitmeinung ist im Prototyp nicht umgesetzt.")} />
          <ListRow icon="heart" title="Care Management" subtitle="Begleitung bei komplexen Behandlungen" onClick={demo("Care Management ist im Prototyp nicht umgesetzt.")} />
        </div>
      </Section>
    </div>
  );
}

const OFFERS: [string, string][] = [
  ["Angst", "Onlinetraining bei Angst"],
  ["Krebs", "Coaching bei Krebs"],
  ["Chronische Müdigkeit", "Coaching bei Erschöpfung"],
  ["Ernährung", "Onlinetraining für gesunde Ernährung"],
  ["Bewegung", "Onlinetraining für mehr Bewegung"],
  ["Familie", "Coaching für Familien"],
  ["Bluthochdruck", "Onlinetraining bei Bluthochdruck"],
  ["Alter & Pflege", "Coaching für Angehörige"],
  ["Schmerzen", "Onlinetraining bei Schmerzen"],
  ["Schlaf", "Onlinetraining für besseren Schlaf"],
  ["Stress", "Onlinetraining gegen Stress"],
];

/** 4.4 Gesundheitsangebote */
export function HealthOffersPage() {
  const [hint, setHint] = useState("");
  const demo = (name: string) => () => setHint(`Demo: «${name}» ist im Prototyp nur angedeutet.`);
  return (
    <div className="m-page">
      <PageHead title="Gesundheitsangebote" back="/health" />
      <Card className="m-coach">
        <span className="m-feature-icon is-cyan">
          <PIcon name="headset" size={28} />
        </span>
        <div>
          <b>Gesundheitscoach</b>
          <p>Lassen Sie sich persönlich zu Gesundheitsthemen beraten.</p>
          <button className="m-link" onClick={demo("Gesundheitscoach")}>
            So geht's <PIcon name="chevron-right" size={14} />
          </button>
        </div>
      </Card>
      {hint && <DemoHint>{hint}</DemoHint>}
      <Section title="Angebote zu Gesundheitsthemen">
        <div className="m-grid-3">
          {OFFERS.map(([title, text]) => (
            <ListRow key={title} title={title} subtitle={text} onClick={demo(title)} />
          ))}
        </div>
      </Section>
      <Section title="Medikamente beziehen">
        <div className="m-list">
          <ListRow icon="pill" title="Generika" onClick={demo("Generika")} />
          <ListRow icon="pill" title="Online-Apotheken" onClick={demo("Online-Apotheken")} />
        </div>
      </Section>
      <Section title="Gesundheitswissen">
        <div className="m-list">
          <ListRow icon="book" title="Gesundheitslexikon" onClick={demo("Gesundheitslexikon")} />
          <ListRow icon="book" title="Hausmittel" onClick={demo("Hausmittel")} />
        </div>
      </Section>
    </div>
  );
}

/** 4.5 Gesundheitskonto */
export function HealthAccountPage() {
  const { ask } = usePortal();
  return (
    <div className="m-page">
      <PageHead title="Gesundheitskonto" back="/health" />
      <Card className="m-intro">
        <div>
          <p className="m-lead">Mit dem Gesundheitskonto unterstützen wir Ihre Aktivitäten für die Gesundheit.</p>
          <ul className="m-bullets">
            <li>Bis zu CHF 800 pro Jahr an Ihre Kosten.</li>
            <li>Zusätzlich bis zu CHF 1'000 für einen Check-up alle zwei Jahre.</li>
            <li>Voraussetzung: eine passende Zusatzversicherung (z.B. myFlex, Classic).</li>
          </ul>
        </div>
        <PhotoPlaceholder label="Familie beim Turnen" className="m-intro-photo" />
      </Card>
      <Section title="Was zahlt die CSS?">
        <Card>
          <p>Prüfen Sie in wenigen Schritten, ob und wie viel die CSS an eine Leistung bezahlt.</p>
          <div className="m-actions">
            <button className="m-btn is-primary" onClick={() => navigate("/insurance/benefit-check")}>
              Jetzt prüfen
            </button>
            <AskButton label="Assistent fragen" onAsk={() => ask("Was zahlt die Grundversicherung an einen Check-up?")} />
          </div>
        </Card>
      </Section>
      <div className="m-list is-compact">
        <ListRow icon="user" title="Persönliche Beratung" tone="grey" onClick={() => navigate("/insurance")} />
        <ListRow icon="globe" title="Mehr erfahren" subtitle="css.ch (extern)" tone="grey" onClick={() => window.open("https://www.css.ch", "_blank", "noopener")} />
      </div>
    </div>
  );
}

/** 4.21 active365 & enjoy365 */
export function Health365Page() {
  return (
    <div className="m-page">
      <PageHead title="Gesunder Lebensstil wird belohnt" back="/health" />
      <div className="m-banner">
        <div>
          <b>active365</b>
          <p>Punkte sammeln und bis zu CHF 400 pro Jahr erhalten.</p>
          <a href="https://www.css.ch" target="_blank" rel="noopener noreferrer" className="m-link is-light">
            Mehr erfahren <PIcon name="chevron-right" size={14} />
          </a>
        </div>
        <div className="m-phone-mock" aria-hidden="true">
          <span />
        </div>
      </div>
      <Section title="enjoy365 – der Shop für Kundinnen und Kunden mit Zusatzversicherung">
        <p className="m-muted">Profitiere von Rabatten, befristeten Top-Deals und Partnerangeboten.</p>
        <div className="m-grid-3">
          {["Müesli", "Fitness-Tracker", "Seife"].map((product) => (
            <Card key={product} className="m-product" hover>
              <PhotoPlaceholder label={product} />
              <b>{product}</b>
            </Card>
          ))}
        </div>
      </Section>
    </div>
  );
}
