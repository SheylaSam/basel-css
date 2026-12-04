import { StrictMode, Suspense, lazy, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import Portal from "./portal/Portal";
import { installGlobalCapture } from "./devLog";
import "./style.css";

// Früh installieren, damit auch Fehler vor dem Öffnen des Dev-Panels
// im Log-Puffer landen (siehe app/devLog.ts).
installGlobalCapture();

// Bisherige Vollbild-Sprachseite, erreichbar unter #assistent. Lazy, damit
// three.js nicht schon auf der Login-Seite des Portals geladen wird.
const VoicePage = lazy(() => import("./App"));

const isVoiceRoute = () => location.hash === "#assistent";

function Root() {
  const [voice, setVoice] = useState(isVoiceRoute);
  useEffect(() => {
    const onHash = () => setVoice(isVoiceRoute());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);
  return voice ? (
    <Suspense fallback={null}>
      <VoicePage />
    </Suspense>
  ) : (
    <Portal />
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <Root />
  </StrictMode>,
);
