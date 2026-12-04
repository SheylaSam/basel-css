export type PortalIconName =
  | "home"
  | "heart"
  | "coins"
  | "document"
  | "shield"
  | "upload"
  | "mail"
  | "user"
  | "chevron-right"
  | "chevron-left"
  | "chevron-down"
  | "search"
  | "search-check"
  | "check-circle"
  | "warning"
  | "clock"
  | "calendar"
  | "pen"
  | "sliders"
  | "phone"
  | "headset"
  | "medkit"
  | "info"
  | "close"
  | "download"
  | "chat"
  | "settings"
  | "globe"
  | "card"
  | "lock"
  | "cookie"
  | "paperclip"
  | "child"
  | "pill"
  | "book"
  | "activity"
  | "plane"
  | "umbrella"
  | "sofa"
  | "scale"
  | "logout"
  | "alert"
  | "mic"
  | "stop"
  | "send"
  | "expand"
  | "collapse"
  | "sound"
  | "eye"
  | "sparkle";

const PATHS: Record<PortalIconName, string[]> = {
  home: ["M3 10.5 12 3l9 7.5", "M5 9v12h14V9", "M10 21v-6h4v6"],
  heart: ["M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8Z"],
  coins: ["M8 14A6 6 0 1 0 8 2a6 6 0 0 0 0 12Z", "M18.1 10.4A6 6 0 1 1 10.3 18", "M7 6h1v4", "M16.7 13.9l.7.7-2.8 2.8"],
  document: ["M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z", "M14 2v6h6", "M8 13h8M8 17h5"],
  shield: ["M12 2l8 4v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6Z", "M9 12l2 2 4-4"],
  upload: ["M12 16V4", "M7 9l5-5 5 5", "M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"],
  mail: ["M3 5h18v14H3Z", "M3 6l9 7 9-7"],
  user: ["M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9Z", "M3.5 21a8.5 8.5 0 0 1 17 0"],
  "chevron-right": ["M9 6l6 6-6 6"],
  "chevron-left": ["M15 6l-6 6 6 6"],
  "chevron-down": ["M6 9l6 6 6-6"],
  search: ["M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14Z", "M21 21l-5-5"],
  "search-check": ["M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14Z", "M21 21l-5-5", "M8 11l2 2 4-4"],
  "check-circle": ["M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z", "M8 12l3 3 5-6"],
  warning: ["M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z", "M12 9v4", "M12 17h.01"],
  clock: ["M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z", "M12 6v6l4 2"],
  calendar: ["M3 5h18v16H3Z", "M3 10h18", "M8 3v4M16 3v4"],
  pen: ["M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"],
  sliders: ["M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3", "M1 14h6M9 8h6M17 16h6"],
  phone: ["M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3-8.6A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z"],
  headset: ["M3 18v-6a9 9 0 0 1 18 0v6", "M21 19a2 2 0 0 1-2 2h-1v-6h3ZM3 19a2 2 0 0 0 2 2h1v-6H3Z"],
  medkit: ["M3 7h18v13H3Z", "M8 7V4h8v3", "M12 11v6M9 14h6"],
  info: ["M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z", "M12 16v-5", "M12 8h.01"],
  close: ["M6 6l12 12M18 6 6 18"],
  download: ["M12 4v12", "M7 11l5 5 5-5", "M4 20h16"],
  chat: ["M21 11.5a8.4 8.4 0 0 1-9 8.4 8.3 8.3 0 0 1-3.9-.9L3 20l1-5a8.4 8.4 0 1 1 17-3.5Z"],
  settings: ["M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z", "M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-2.7 1.1V21a2 2 0 0 1-4 0v-.2A1.6 1.6 0 0 0 7 19.4a1.6 1.6 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1A1.6 1.6 0 0 0 2.6 14H2a2 2 0 0 1 0-4h.2A1.6 1.6 0 0 0 4 7.4l.3-.3a2 2 0 1 1 2.8-2.8l.1.1A1.6 1.6 0 0 0 10 4.6V4a2 2 0 0 1 4 0v.2a1.6 1.6 0 0 0 2.7 1.1l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0 1.1 2.7H22a2 2 0 0 1 0 4h-.2a1.6 1.6 0 0 0-1.4 1Z"],
  globe: ["M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z", "M2 12h20", "M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20Z"],
  card: ["M2 5h20v14H2Z", "M2 10h20", "M6 15h4"],
  lock: ["M5 11h14v10H5Z", "M8 11V7a4 4 0 0 1 8 0v4"],
  cookie: ["M12 2a10 10 0 1 0 10 10 4 4 0 0 1-5-5 4 4 0 0 1-5-5Z", "M8.5 9.5h.01M15.5 15.5h.01M9 16h.01M12 12h.01"],
  paperclip: ["M21 11.5 12.5 20a5.5 5.5 0 0 1-7.8-7.8l8.6-8.5a3.7 3.7 0 0 1 5.2 5.2l-8.6 8.5a1.8 1.8 0 0 1-2.6-2.6l7.8-7.8"],
  child: ["M12 7a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z", "M8 22v-6H6l2-6h8l2 6h-2v6"],
  pill: ["M10.5 20.5a5 5 0 0 1-7-7l10-10a5 5 0 0 1 7 7Z", "M8.5 8.5l7 7"],
  book: ["M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5Z", "M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"],
  activity: ["M22 12h-4l-3 9L9 3l-3 9H2"],
  plane: ["M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2Z"],
  umbrella: ["M23 12a11 11 0 0 0-22 0Z", "M12 12v8a2 2 0 0 1-4 0"],
  sofa: ["M4 11V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v3", "M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2Z", "M5 18v2M19 18v2"],
  scale: ["M12 3v18", "M5 21h14", "M3 8h18", "M6 8l-3 7a3 3 0 0 0 6 0Z", "M18 8l-3 7a3 3 0 0 0 6 0Z"],
  logout: ["M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4", "M16 17l5-5-5-5", "M21 12H9"],
  alert: ["M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z", "M12 8v4", "M12 16h.01"],
  mic: ["M9 5a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0Z", "M5 10v1a7 7 0 0 0 14 0v-1", "M12 18v3M8 21h8"],
  stop: [],
  send: ["M22 2 11 13", "M22 2l-7 20-4-9-9-4Z"],
  expand: ["M15 3h6v6", "M9 21H3v-6", "M21 3l-7 7", "M3 21l7-7"],
  collapse: ["M4 14h6v6", "M20 10h-6V4", "M14 10l7-7", "M3 21l7-7"],
  sound: ["m11 4-6 5H2v6h3l6 5V4Z", "M15 8a6 6 0 0 1 0 8"],
  eye: ["M2 12s4-7 10-7 10 7 10 7-4 7-10 7-10-7-10-7Z", "M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z", "M3 3l18 18"],
  sparkle: ["M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8Z", "M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9Z"],
};

/** Linienicons im Portalstil (24er-Raster, currentColor). */
export function PIcon({
  name,
  size = 20,
  strokeWidth = 1.7,
}: {
  name: PortalIconName;
  size?: number;
  strokeWidth?: number;
}) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="p-icon"
    >
      {name === "stop" ? (
        <rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" stroke="none" />
      ) : (
        PATHS[name].map((d, index) => <path key={index} d={d} />)
      )}
    </svg>
  );
}

/**
 * Neutrale Platzhalter-Wortmarke. Bewusst NICHT das CSS-Logo
 * (Spezifikation, Abschnitt 6: Logo nicht kopieren).
 */
export function PortalLogo({ inverted = false }: { inverted?: boolean }) {
  return (
    <span className={`p-logo ${inverted ? "is-inverted" : ""}`} aria-label="myCSS Demo">
      <span className="p-logo-word">CSS</span>
      <span className="p-logo-tag">Demo</span>
    </span>
  );
}
