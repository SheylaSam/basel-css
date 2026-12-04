import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { installGlobalCapture } from "./devLog";
import "./style.css";

// Früh installieren, damit auch Fehler vor dem Öffnen des Dev-Panels
// im Log-Puffer landen (siehe app/devLog.ts).
installGlobalCapture();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
