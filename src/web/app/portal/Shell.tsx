import { useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { CUSTOMER, OPEN_PAYMENTS } from "./data";
import { PIcon, PortalLogo } from "./icons";
import type { PortalIconName } from "./icons";
import { isGreyRoute, isProcessRoute, navigate } from "./router";

type NavItem = {
  path: string;
  label: string;
  icon: PortalIconName;
  badge?: number;
  children?: { path: string; label: string; icon?: PortalIconName }[];
};

const OVERDUE = OPEN_PAYMENTS.filter((payment) => payment.overdue).length;

const NAV: NavItem[] = [
  { path: "/home", label: "Home", icon: "home" },
  {
    path: "/health",
    label: "Gesundheit",
    icon: "heart",
    children: [
      { path: "/health/medical-help", label: "Medizinische Hilfe" },
      { path: "/health/health-offers", label: "Gesundheitsangebote" },
      { path: "/health/health-account", label: "Gesundheitskonto" },
    ],
  },
  {
    path: "/invoice",
    label: "Rechnungen",
    icon: "coins",
    badge: OVERDUE,
    children: [
      { path: "/invoice/payments", label: "Zahlungen" },
      { path: "/invoice/submitted", label: "Eingereicht" },
      { path: "/invoice/invoiced", label: "Abgerechnet" },
      { path: "/invoice/send-invoice", label: "Rechnung einreichen", icon: "upload" },
    ],
  },
  { path: "/insurance", label: "Versicherung", icon: "document" },
];

const within = (route: string, path: string) => route === path || route.startsWith(`${path}/`);

type Props = {
  route: string;
  unread: number;
  onLogout: () => void;
  onOpenContact: () => void;
  children: ReactNode;
};

/** Rahmen nach Spezifikation 2: Sidebar links, Pills oben rechts. */
export function Shell({ route, unread, onLogout, onOpenContact, children }: Props) {
  const process = isProcessRoute(route);
  return (
    <div className={`m-shell ${isGreyRoute(route) ? "is-grey" : ""}`}>
      <aside className={`m-sidebar ${process ? "is-dimmed" : ""}`}>
        <button className="m-sidebar-logo" onClick={() => navigate("/home")} aria-label="Zur Startseite">
          <PortalLogo />
        </button>
        <nav className="m-nav" aria-label="Hauptnavigation">
          {NAV.map((item) => {
            const active = within(route, item.path);
            return (
              <div key={item.path} className={`m-nav-group ${active ? "is-active" : ""}`}>
                <button
                  className="m-nav-main"
                  aria-current={route === item.path ? "page" : undefined}
                  onClick={() => navigate(item.path)}
                >
                  <PIcon name={item.icon} size={22} strokeWidth={active ? 2.1 : 1.6} />
                  <span>{item.label}</span>
                  {item.badge ? (
                    <span className="m-badge" aria-label={`${item.badge} überfällig`}>
                      {item.badge}
                    </span>
                  ) : null}
                </button>
                {active && item.children && (
                  <div className="m-nav-sub">
                    {item.children.map((child) => (
                      <button
                        key={child.path}
                        className={`${within(route, child.path) ? "is-active" : ""} ${child.icon ? "is-action" : ""}`}
                        aria-current={within(route, child.path) ? "page" : undefined}
                        onClick={() => navigate(child.path)}
                      >
                        {child.icon && <PIcon name={child.icon} size={15} />}
                        {child.label}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </nav>
        <div className="m-account" aria-label="Konto">
          <div className="m-account-who">
            <span className="m-avatar is-small" aria-hidden="true">
              {CUSTOMER.initials}
            </span>
            <span className="m-account-name">
              <b>{CUSTOMER.name}</b>
              <small>{CUSTOMER.insuredNumber}</small>
            </span>
          </div>
          <button className="m-logout" onClick={onLogout} title="Abmelden">
            <PIcon name="logout" size={18} />
            <span>Abmelden</span>
          </button>
        </div>
        {process && <div className="m-sidebar-overlay" aria-hidden="true" />}
      </aside>

      <div className="m-main">
        <div className="m-topbar">
          <button
            className={`m-top-pill ${route.startsWith("/notifications") ? "is-active" : ""}`}
            onClick={() => navigate("/notifications")}
          >
            <PIcon name="mail" size={18} />
            <span className="m-top-label">Mitteilungen</span>
            {unread > 0 && (
              <span className="m-badge" aria-label={`${unread} ungelesen`}>
                {unread}
              </span>
            )}
          </button>
          <ProfileMenu route={route} onLogout={onLogout} />
          <button className="m-top-pill is-help" onClick={onOpenContact}>
            <PIcon name="chat" size={18} />
            <span className="m-top-label">Hilfe &amp; Kontakt</span>
          </button>
        </div>
        <main className="m-content">{children}</main>
      </div>
    </div>
  );
}

function ProfileMenu({ route, onLogout }: { route: string; onLogout: () => void }) {
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onPointer = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.code === "Escape") setOpen(false);
    };
    document.addEventListener("pointerdown", onPointer);
    window.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("pointerdown", onPointer);
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  useEffect(() => setOpen(false), [route]);

  return (
    <div className="m-profile" ref={root}>
      <button
        className={`m-top-pill ${route.startsWith("/profile") ? "is-active" : ""}`}
        aria-haspopup="menu"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        <PIcon name="user" size={18} />
        <span className="m-top-label">Profil</span>
        <PIcon name="chevron-down" size={14} />
      </button>
      {open && (
        <div className="m-menu" role="menu">
          <button role="menuitem" onClick={() => navigate("/profile/documents")}>
            <PIcon name="document" size={18} /> Dokumente
          </button>
          <button role="menuitem" onClick={() => navigate("/profile/settings")}>
            <PIcon name="settings" size={18} /> Einstellungen
          </button>
          <button role="menuitem" onClick={onLogout}>
            <PIcon name="logout" size={18} /> Abmelden
          </button>
        </div>
      )}
    </div>
  );
}
