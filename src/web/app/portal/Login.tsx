import { useState } from "react";
import type { FormEvent } from "react";
import { PIcon, PortalLogo } from "./icons";

const LANGS = ["De", "Fr", "It", "En"];

/**
 * Demo-Schranke im Stil der myCSS-Anmeldung. KEINE echte Anmeldung:
 * Die Felder sind unkontrolliert und werden nie gelesen, gespeichert
 * oder gesendet. «Login» öffnet nur den Demo-Workspace.
 */
export function LoginScreen({ onLogin }: { onLogin: () => void }) {
  const [showPassword, setShowPassword] = useState(false);
  const [note, setNote] = useState(
    "Demo-Prototyp · keine echte Anmeldung. Eingaben werden weder geprüft noch gespeichert oder gesendet.",
  );

  function submit(event: FormEvent) {
    event.preventDefault();
    onLogin();
  }
  function demoOnly() {
    setNote("Diese Funktion gibt es im Demo-Prototyp nicht. Klicken Sie auf «Login», um den Demo-Workspace zu öffnen.");
  }

  return (
    <div className="m-root m-login">
      <div className="m-login-frame">
        <div className="m-login-top">
          <PortalLogo />
          <nav className="m-login-lang" aria-label="Sprache">
            {LANGS.map((lang) => (
              <button key={lang} className={lang === "De" ? "is-active" : ""} onClick={demoOnly}>
                {lang}
              </button>
            ))}
          </nav>
        </div>

        <div className="m-login-center">
          <h1>Login myCSS</h1>
          <form className="m-login-box" onSubmit={submit} autoComplete="off">
            <div className="m-field-group">
              <label className="m-field">
                <span className="sr-only">E-Mail</span>
                <input type="email" placeholder="E-Mail" autoComplete="off" />
              </label>
              <label className="m-field">
                <span className="sr-only">Passwort</span>
                <input type={showPassword ? "text" : "password"} placeholder="Passwort" autoComplete="off" />
                <button
                  type="button"
                  className="m-eye"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label={showPassword ? "Passwort verbergen" : "Passwort anzeigen"}
                >
                  <PIcon name="eye" size={18} />
                </button>
              </label>
            </div>
            <button type="submit" className="m-login-submit">
              Login
            </button>
            <button type="button" className="m-login-soft" onClick={demoOnly}>
              Noch nicht registriert?
            </button>
            <button type="button" className="m-login-soft" onClick={demoOnly}>
              Passwort vergessen?
            </button>
          </form>
          <p className="m-login-note" role="status">
            {note}
          </p>
        </div>

        <div className="m-login-bottom">
          <div className="m-login-links">
            <span>Datenschutz</span>
            <span>Cookie Policy</span>
          </div>
          <span className="m-login-version">v1.105.1</span>
          <span className="m-login-help">
            <PIcon name="phone" size={18} /> Benötigen Sie Hilfe?
          </span>
        </div>
      </div>
    </div>
  );
}
