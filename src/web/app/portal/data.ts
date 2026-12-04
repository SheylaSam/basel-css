/**
 * Frei erfundene Demo-Daten (Platzhalter aus der Portal-Spezifikation).
 * Keine echten Personen-, Policen- oder Rechnungsdaten.
 */

export const CUSTOMER = {
  firstName: "Maria",
  name: "Maria Muster",
  initials: "MM",
  insuredNumber: "000-00-000",
};

export const ADVISOR = { name: "Max Beispiel", agency: "Agentur Basel", initials: "MB" };
export const DOCTOR = {
  name: "Dr. med. Erika Beispiel",
  street: "Beispielstrasse 1",
  city: "4000 Basel",
};
export const PROVIDER = "Praxis Beispiel, Basel";

/** Franchise und Selbstbehalt im laufenden Jahr (beide ausgeschöpft). */
export const DEDUCTIBLE = { used: 300, total: 300 };
export const RETENTION = { used: 700, total: 700 };

export const POLICY = {
  model: "Hausarztmodell (HMO)",
  modelLong: "Versicherung mit Hausarztpraxis (HMO)",
  validUntil: "31.12.2026",
  premium: "CHF 530.45",
};

export type OpenPayment = {
  id: string;
  kind: "benefit" | "premium";
  title: string;
  period: string;
  amount: string;
  due?: string;
  overdue?: boolean;
};

export const OPEN_PAYMENTS: OpenPayment[] = [
  { id: "le-2026-11-27", kind: "benefit", title: "Leistungsabrechnung", period: "27.11.2026", amount: "54.10", due: "04.01.2027" },
  { id: "le-2026-10-30", kind: "benefit", title: "Leistungsabrechnung", period: "30.10.2026", amount: "54.40", due: "07.12.2026" },
  { id: "le-2026-01-30", kind: "benefit", title: "Leistungsabrechnung", period: "30.01.2026", amount: "180.60", overdue: true },
  { id: "pr-2026-02", kind: "premium", title: "Prämienrechnung", period: "01.02.2026 – 28.02.2026", amount: "514.85", overdue: true },
];

/** Gestapelte Monatswerte in CHF: CSS zahlt / Eigenbeteiligung. */
export const MONTHS = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"];
export const MONTHLY: { css: number; own: number }[] = [
  { css: 0, own: 180.6 },
  { css: 120.4, own: 210.3 },
  { css: 512.75, own: 95.2 },
  { css: 348.9, own: 61.4 },
  { css: 1210.3, own: 120.1 },
  { css: 402.5, own: 44.6 },
  { css: 268.35, own: 29.8 },
  { css: 1580.2, own: 71.9 },
  { css: 610.85, own: 58.3 },
  { css: 759.6, own: 73.7 },
  { css: 487.3, own: 54.1 },
  { css: 0, own: 0 },
];
export const CO_PAYMENT_TOTAL = "1'000.00";
export const CSS_PAYS_TOTAL = "6'301.15";

export type InvoicedItem = { date: string; provider: string; css: string; own: string; total: string };
export const INVOICED: { month: string; items: InvoicedItem[] }[] = [
  {
    month: "November",
    items: [{ date: "20.11.2026", provider: PROVIDER, css: "487.30", own: "54.10", total: "541.40" }],
  },
  {
    month: "Oktober",
    items: [
      { date: "22.10.2026", provider: "Apotheke Beispiel, Basel", css: "312.10", own: "34.70", total: "346.80" },
      { date: "08.10.2026", provider: PROVIDER, css: "447.50", own: "39.00", total: "486.50" },
    ],
  },
];

export type Message = { id: string; subject: string; preview: string; date: string; unread: boolean };
export const MESSAGES: Message[] = [
  { id: "m1", subject: "Deine neue Police ist da", preview: "Deine Police 2027 steht ab sofort unter Dokumente bereit. …", date: "31.10.2026", unread: true },
  { id: "m2", subject: "Police 2027 – wir sind für dich da", preview: "Was sich für dich im neuen Jahr ändert und wo du Hilfe bekommst. …", date: "16.10.2026", unread: true },
  { id: "m3", subject: "Neue Leistungsabrechnung", preview: "Für die Behandlung vom 20.11.2026 liegt eine Abrechnung vor. …", date: "27.11.2026", unread: true },
];

export const POLICIES: { year: string; items: { title: string; date: string }[] }[] = [
  { year: "2026", items: [{ title: "Police Grundversicherung 2027", date: "31.10.2026" }] },
  { year: "2025", items: [{ title: "Police Grundversicherung 2026", date: "30.10.2025" }] },
];

/** «Was zahlt die CSS?»: Beliebte Suchen und Unterauswahl (Abschnitt 4.18). */
export const POPULAR_SEARCHES = ["Massage", "Fitness", "Zahnbehandlung", "Brille / Kontaktlinsen", "Spital"];
export const SEARCH_DETAILS: Record<string, string[]> = {
  Massage: ["Klassische Massage", "Bindegewebsmassage", "Fussreflexzonenmassage", "Reflexzonenmassage"],
  Fitness: ["Fitnessabo", "Gruppenkurs", "Personal Training"],
  Zahnbehandlung: ["Kontrolle", "Dentalhygiene", "Zahnspange"],
  "Brille / Kontaktlinsen": ["Brillengläser", "Kontaktlinsen"],
  Spital: ["Allgemeine Abteilung", "Halbprivat", "Privat"],
};
