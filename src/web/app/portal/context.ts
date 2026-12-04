import { createContext, useContext } from "react";

export type PortalActions = {
  /** Öffnet den Sprachassistenten; mit Frage wird sie direkt gesendet. */
  ask: (question?: string) => void;
  openContact: () => void;
};

export const PortalContext = createContext<PortalActions>({
  ask: () => undefined,
  openContact: () => undefined,
});

export const usePortal = () => useContext(PortalContext);
