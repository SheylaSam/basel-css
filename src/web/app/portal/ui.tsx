import type { ReactNode } from "react";
import { PIcon } from "./icons";
import type { PortalIconName } from "./icons";
import { goBack, navigate } from "./router";

/** Kleine, wiederverwendbare Bausteine im myCSS-Stil (Klassen in mycss.css). */

export function PageHead({
  title,
  back,
  actions,
}: {
  title: string;
  back?: string;
  actions?: ReactNode;
}) {
  return (
    <header className="m-pagehead">
      {back && (
        <button className="m-back" onClick={() => goBack(back)}>
          <PIcon name="chevron-left" size={16} /> Zurück
        </button>
      )}
      <div className="m-pagehead-row">
        <h1>{title}</h1>
        {actions && <div className="m-pagehead-actions">{actions}</div>}
      </div>
    </header>
  );
}

export function Section({
  title,
  action,
  children,
  className = "",
}: {
  title?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`m-section ${className}`}>
      {(title || action) && (
        <div className="m-section-head">
          {title && <h2>{title}</h2>}
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

export function Card({
  children,
  className = "",
  hover = false,
}: {
  children: ReactNode;
  className?: string;
  hover?: boolean;
}) {
  return <div className={`m-card ${hover ? "is-hover" : ""} ${className}`}>{children}</div>;
}

/** Fortschrittsbalken: Franchise lila, Selbstbehalt blau, rechts «aktuell / Maximum». */
export function Progress({
  label,
  used,
  total,
  tone,
}: {
  label: string;
  used: number;
  total: number;
  tone: "deductible" | "retention";
}) {
  const share = total ? Math.min(100, (used / total) * 100) : 0;
  return (
    <div className={`m-progress is-${tone}`}>
      <div className="m-progress-label">
        <span>{label}</span>
        <span>
          <b>{used}</b> / {total}
        </span>
      </div>
      <div
        className="m-progress-track"
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={total}
        aria-valuenow={used}
      >
        <span style={{ width: `${share}%` }} />
      </div>
    </div>
  );
}

/** Listenkarte: Icon links, Titel, Untertitel, Chevron rechts. */
export function ListRow({
  icon,
  title,
  subtitle,
  to,
  onClick,
  tone = "white",
  trailing,
  iconTone,
}: {
  icon?: PortalIconName;
  title: ReactNode;
  subtitle?: ReactNode;
  to?: string;
  onClick?: () => void;
  tone?: "white" | "grey";
  trailing?: ReactNode;
  iconTone?: "cyan" | "pink" | "purple" | "navy";
}) {
  const action = onClick ?? (to ? () => navigate(to) : undefined);
  const content = (
    <>
      {icon && (
        <span className={`m-row-icon ${iconTone ? `is-${iconTone}` : ""}`}>
          <PIcon name={icon} size={22} />
        </span>
      )}
      <span className="m-row-text">
        <b>{title}</b>
        {subtitle && <small>{subtitle}</small>}
      </span>
      {trailing}
      {action && <PIcon name="chevron-right" size={18} />}
    </>
  );
  return action ? (
    <button className={`m-row is-${tone}`} onClick={action}>
      {content}
    </button>
  ) : (
    <div className={`m-row is-${tone}`}>{content}</div>
  );
}

export function Pills<T extends string>({
  options,
  value,
  onChange,
  label,
}: {
  options: { value: T; label: string }[];
  value: T;
  onChange: (value: T) => void;
  label: string;
}) {
  return (
    <div className="m-pills" role="tablist" aria-label={label}>
      {options.map((option) => (
        <button
          key={option.value}
          role="tab"
          aria-selected={option.value === value}
          className={`m-pill ${option.value === value ? "is-active" : ""}`}
          onClick={() => onChange(option.value)}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}

export function EmptyState({ text, icon = "check-circle" }: { text: string; icon?: PortalIconName }) {
  return (
    <div className="m-empty">
      <PIcon name={icon} size={28} />
      <span>{text}</span>
    </div>
  );
}

export function Tile({
  icon,
  label,
  onClick,
  accent = false,
}: {
  icon: PortalIconName;
  label: string;
  onClick: () => void;
  accent?: boolean;
}) {
  return (
    <button className={`m-tile ${accent ? "is-accent" : ""}`} onClick={onClick}>
      <span className="m-tile-icon">
        <PIcon name={icon} size={30} strokeWidth={1.5} />
      </span>
      <span className="m-tile-label">{label}</span>
    </button>
  );
}

export function Notice({
  title,
  children,
  icon = "info",
  tone = "blue",
  action,
}: {
  title?: string;
  children: ReactNode;
  icon?: PortalIconName;
  tone?: "blue" | "grey" | "rose";
  action?: ReactNode;
}) {
  return (
    <div className={`m-notice is-${tone}`}>
      <span className="m-notice-icon">
        <PIcon name={icon} size={22} />
      </span>
      <div className="m-notice-text">
        {title && <b>{title}</b>}
        <div>{children}</div>
        {action && <div className="m-notice-action">{action}</div>}
      </div>
    </div>
  );
}

export function AdvisorCard({ name, agency, action }: { name: string; agency: string; action?: ReactNode }) {
  return (
    <div className="m-advisor">
      <span className="m-photo" aria-hidden="true">
        <PIcon name="user" size={34} strokeWidth={1.3} />
      </span>
      <div>
        <b>{name}</b>
        <small>{agency}</small>
        {action}
      </div>
    </div>
  );
}

/** Platzhalter statt echter Fotos (Spezifikation 6). */
export function PhotoPlaceholder({ label, className = "" }: { label: string; className?: string }) {
  return (
    <div className={`m-photo-ph ${className}`} role="img" aria-label={`Platzhalterbild: ${label}`}>
      <span>{label}</span>
    </div>
  );
}

/** Kennzeichnet Elemente, die im Prototyp nur angedeutet sind. */
export function DemoHint({ children }: { children: ReactNode }) {
  return (
    <p className="m-demo-hint" role="status">
      {children}
    </p>
  );
}

export function AskButton({ label, onAsk }: { label: string; onAsk: () => void }) {
  return (
    <button className="m-ask" onClick={onAsk}>
      <span className="m-ask-face" aria-hidden="true">
        <img src="/images/css-bot-head.webp" alt="" width={34} height={34} />
      </span>
      {label}
    </button>
  );
}
