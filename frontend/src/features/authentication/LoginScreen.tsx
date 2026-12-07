import { useState, type FormEvent } from "react";

import { LanguageSwitcher } from "../../components/LanguageSwitcher";
import type { Messages } from "../../locales";
import { login, type User } from "../../services/api/auth";
import { ApiError } from "../../services/api/client";
import type { LanguageCode } from "../../services/api/resources";

interface LoginScreenProps {
  t: Messages;
  language: LanguageCode;
  onLanguageChange: (language: LanguageCode) => void;
  onLogin: (user: User) => void;
}

// Uses the existing POST /api/v1/auth/login/ session endpoint.
export function LoginScreen({ t, language, onLanguageChange, onLogin }: LoginScreenProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      onLogin(await login(email, password));
    } catch (caught) {
      setError(caught instanceof ApiError && caught.status === 400 ? t.login.failed : t.login.networkError);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="login-shell">
      <div className="login-top">
        <LanguageSwitcher value={language} onChange={onLanguageChange} label={t.language} />
      </div>
      <form className="login-card" onSubmit={submit}>
        <span className="brand-mark" aria-hidden="true">
          K
        </span>
        <p className="welcome-hi">{t.namaskar}</p>
        <h1>{t.appName}</h1>
        <h2>{t.login.title}</h2>
        <p className="login-subtitle">{t.login.subtitle}</p>

        <label className="field">
          <span>{t.login.email}</span>
          <input
            type="email"
            autoComplete="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </label>
        <label className="field">
          <span>{t.login.password}</span>
          <input
            type="password"
            autoComplete="current-password"
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>

        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}

        <button type="submit" className="send-button wide" disabled={submitting}>
          {submitting ? t.login.submitting : t.login.submit}
        </button>
      </form>
    </div>
  );
}
