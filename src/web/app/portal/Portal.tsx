import { useCallback, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { AgentDock } from "./AgentDock";
import type { AgentRequest } from "./AgentDock";
import { PortalContext } from "./context";
import { CUSTOMER, MESSAGES } from "./data";
import type { Message } from "./data";
import { LoginScreen } from "./Login";
import { ContactOverlay, MessengerWidget } from "./pages/Contact";
import { Health365Page, HealthAccountPage, HealthOffersPage, HealthPage, MedicalHelpPage } from "./pages/Health";
import { HomePage } from "./pages/Home";
import { AccidentReportPage, BenefitCheckPage, DoctorChangePage, InsurancePage } from "./pages/Insurance";
import {
  BenefitStatementPage,
  InvoicedPage,
  InvoicesPage,
  PaymentsPage,
  SubmitInvoicePage,
  SubmittedPage,
} from "./pages/Invoices";
import { DocumentsPage, LanguagePage, MessagesPage, PaymentMethodPage, SettingsPage } from "./pages/Profile";
import { navigate, useRoute } from "./router";
import { Shell } from "./Shell";
import { PageHead } from "./ui";
import "./mycss.css";

const SESSION_KEY = "portal-demo-session";

/**
 * Klickbarer Nachbau des myCSS-Portals (siehe myCSS-portal-spec.md) mit
 * dem Sprachassistenten als Hackathon-Funktion unten rechts.
 * Alle Daten sind erfunden; der Login ist nur eine Demo-Schranke.
 */
export default function Portal() {
  const route = useRoute();
  const [loggedIn, setLoggedIn] = useState(() => sessionStorage.getItem(SESSION_KEY) === "1");
  const [agentOpen, setAgentOpen] = useState(false);
  const [request, setRequest] = useState<AgentRequest>();
  const [contactOpen, setContactOpen] = useState(false);
  const [messengerOpen, setMessengerOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>(MESSAGES);

  useEffect(() => {
    document.title = loggedIn ? "myCSS · Demo-Portal" : "Login myCSS · Demo";
  }, [loggedIn]);

  const ask = useCallback((question?: string) => {
    setContactOpen(false);
    setMessengerOpen(false);
    setAgentOpen(true);
    if (question) setRequest((previous) => ({ id: (previous?.id ?? 0) + 1, text: question }));
  }, []);
  const openContact = useCallback(() => {
    setAgentOpen(false);
    setContactOpen(true);
  }, []);
  const actions = useMemo(() => ({ ask, openContact }), [ask, openContact]);

  function login() {
    sessionStorage.setItem(SESSION_KEY, "1");
    setLoggedIn(true);
    navigate("/home");
  }
  function logout() {
    sessionStorage.removeItem(SESSION_KEY);
    setAgentOpen(false);
    setContactOpen(false);
    setMessengerOpen(false);
    setLoggedIn(false);
  }

  if (!loggedIn) return <LoginScreen onLogin={login} />;

  const unread = messages.filter((message) => message.unread).length;
  const markRead = (id: string) =>
    setMessages((previous) =>
      previous.map((message) => (message.id === id ? { ...message, unread: false } : message)),
    );

  return (
    <PortalContext.Provider value={actions}>
      <div className="m-root">
      <Shell route={route} unread={unread} onLogout={logout} onOpenContact={openContact}>
        {renderRoute(route, messages, markRead)}
      </Shell>
      {contactOpen && (
        <ContactOverlay onClose={() => setContactOpen(false)} onMessenger={() => setMessengerOpen(true)} />
      )}
      {messengerOpen && <MessengerWidget onClose={() => setMessengerOpen(false)} />}
      <AgentDock
        open={agentOpen}
        onOpenChange={setAgentOpen}
        firstName={CUSTOMER.firstName}
        request={request}
        launcherHidden={messengerOpen || contactOpen}
      />
      </div>
    </PortalContext.Provider>
  );
}

function renderRoute(route: string, messages: Message[], markRead: (id: string) => void): ReactNode {
  const [, section, page, detail] = route.split("/");
  switch (section) {
    case "home":
      return <HomePage />;
    case "health":
      if (!page) return <HealthPage />;
      if (page === "medical-help") return <MedicalHelpPage />;
      if (page === "health-offers") return <HealthOffersPage />;
      if (page === "health-account") return <HealthAccountPage />;
      if (page === "365") return <Health365Page />;
      break;
    case "invoice":
      if (!page) return <InvoicesPage />;
      if (page === "payments") return <PaymentsPage />;
      if (page === "submitted") return <SubmittedPage />;
      if (page === "invoiced") return <InvoicedPage />;
      if (page === "send-invoice") return <SubmitInvoicePage />;
      if (page === "benefit-statement") return <BenefitStatementPage id={detail ?? ""} />;
      break;
    case "insurance":
      if (!page) return <InsurancePage tab="health" />;
      if (page === "other") return <InsurancePage tab="other" />;
      if (page === "benefit-check") return <BenefitCheckPage />;
      if (page === "doctor-mutation") return <DoctorChangePage />;
      break;
    case "notifications":
      if (!page) return <MessagesPage messages={messages} onRead={markRead} />;
      if (page === "accident-report") return <AccidentReportPage />;
      break;
    case "profile":
      if (page === "documents") return <DocumentsPage tab={detail === "policies" ? "policies" : "tax"} />;
      if (page === "settings" && !detail) return <SettingsPage />;
      if (page === "settings" && detail === "language") return <LanguagePage />;
      if (page === "settings" && detail === "payment-method") return <PaymentMethodPage />;
      break;
  }
  return <NotFound />;
}

function NotFound() {
  return (
    <div className="m-page">
      <PageHead title="Seite nicht gefunden" />
      <p className="m-lead">Diese Seite gibt es im Prototyp nicht.</p>
      <button className="m-btn is-primary" onClick={() => navigate("/home")}>
        Zur Startseite
      </button>
    </div>
  );
}
