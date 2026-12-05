/**
 * Zentrale Produktkonfiguration der Voice-Oberfläche.
 *
 * Der Produktname steht nur hier. Für eine Umbenennung genügt es,
 * `productName` (und bei Bedarf `productClaim`) anzupassen – Kopfzeile,
 * Titel, Transkript-Beschriftungen und Screenreader-Texte lesen von hier.
 * Keine Secrets, keine API-Schlüssel: Diese Datei läuft im Browser.
 */
export const APP_CONFIG = {
  /** Vorläufiger Produktname, vom Team zentral änderbar. */
  productName: "CSS Voice",
  /** Kurzer Anspruch unter dem Namen, kein offizieller CSS-Claim. */
  productClaim: "Einfach darüber sprechen.",
  /** Kennzeichnung als KI, wird in Kopfzeile und Vertrauenszeile gezeigt. */
  aiDisclosure: "KI-Assistent · Demo",
  /** Team-/Projektkontext für die Hackathon-Abgabe. */
  projectLabel: "404 Sleep Not Found × Hack Apertus Basel",
  /** Hinweistext, der nie persönliche Daten anfordert. */
  privacyHint:
    "Sie sprechen mit einer KI. Bitte keine Versichertennummern, persönlichen Rechnungsdaten oder Gesundheitsangaben nennen. Keine medizinische Beratung.",
} as const;
