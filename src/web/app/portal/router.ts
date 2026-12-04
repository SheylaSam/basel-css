import { useEffect, useState } from "react";

/**
 * Minimales Hash-Routing für den Portal-Nachbau: #/home, #/invoice/... .
 * «#assistent» gehört weiter der Vollbild-Sprachseite (siehe main.tsx).
 */

export const DEFAULT_ROUTE = "/home";

export function currentRoute(): string {
  const hash = location.hash;
  if (!hash.startsWith("#/")) return DEFAULT_ROUTE;
  const path = hash.slice(1).replace(/\/+$/, "");
  return path || DEFAULT_ROUTE;
}

// Zählt Navigationen innerhalb des Portals, damit «Zurück» nur dann
// history.back() nutzt, wenn die vorige Seite auch zum Portal gehört.
let internalSteps = 0;

export function navigate(path: string) {
  if (location.hash === `#${path}`) {
    window.scrollTo(0, 0);
    return;
  }
  internalSteps++;
  location.hash = path;
}

export function goBack(fallback: string) {
  if (internalSteps > 0) {
    internalSteps--;
    history.back();
  } else {
    location.hash = fallback;
  }
}

export function useRoute(): string {
  const [route, setRoute] = useState(currentRoute);
  useEffect(() => {
    const onHash = () => {
      setRoute(currentRoute());
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);
  return route;
}

/** Prozessseiten: Sidebar wird abgedunkelt (Spezifikation 2). */
export const PROCESS_ROUTES = [
  "/invoice/benefit-statement",
  "/insurance/benefit-check",
  "/insurance/doctor-mutation",
  "/notifications/accident-report",
  "/profile/settings/language",
];

export const isProcessRoute = (route: string) =>
  PROCESS_ROUTES.some((prefix) => route === prefix || route.startsWith(`${prefix}/`));

/** Seiten mit grauem Hintergrund (Spezifikation 1). */
export const isGreyRoute = (route: string) =>
  route.startsWith("/health") ||
  route.startsWith("/notifications") ||
  route.startsWith("/profile") ||
  route === "/invoice/invoiced";
