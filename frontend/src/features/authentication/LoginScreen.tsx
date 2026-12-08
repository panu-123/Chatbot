import { useState, type FormEvent } from "react";

import { LanguageSwitcher } from "../../components/LanguageSwitcher";
import type { Messages } from "../../locales";
import { login, register, type User } from "../../services/api/auth";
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
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [accountType, setAccountType] = useState<"teacher" | "student" | "employee">("teacher");
  const [error, setError] = useState("");
  const [emailError, setEmailError] = useState("");
  const [notice, setNotice] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const changeMode = (nextMode: "login" | "register") => {
    setMode(nextMode);
    setError("");
    setEmailError("");
    setNotice("");
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    setEmailError("");
    setNotice("");
    setSubmitting(true);
    try {
      if (mode === "register") {
        await register({
          email,
          password,
          first_name: firstName,
          last_name: lastName,
          account_type: accountType,
        });
        setMode("login");
        setNotice(t.login.registered);
        return;
      }
      onLogin(await login(email, password));
    } catch (caught) {
      if (mode === "register" && caught instanceof ApiError && caught.status === 400) {
        const data = caught.data as Record<string, unknown> | null;
        const emailMessages = data && Array.isArray(data.email) ? data.email : [];
        if (emailMessages.length > 0) {
          const firstMessage = String(emailMessages[0]);
          setEmailError(
            firstMessage.toLowerCase().includes("already exists")
              ? t.login.emailExists
              : firstMessage,
          );
        } else {
          const passwordMessages = data && Array.isArray(data.password) ? data.password : [];
          const firstNameMessages = data && Array.isArray(data.first_name) ? data.first_name : [];
          const lastNameMessages = data && Array.isArray(data.last_name) ? data.last_name : [];
          const accountTypeMessages = data && Array.isArray(data.account_type) ? data.account_type : [];
          const messages = [
            ...passwordMessages,
            ...firstNameMessages,
            ...lastNameMessages,
            ...accountTypeMessages,
          ];
          setError(messages.length > 0 ? messages.map(String).join(" ") : caught.message);
        }
      } else {
        setError(
          caught instanceof ApiError && caught.status === 400
            ? t.login.failed
            : t.login.networkError,
        );
      }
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
        <h2>{mode === "login" ? t.login.title : t.login.registerTitle}</h2>
        <p className="login-subtitle">
          {mode === "login" ? t.login.subtitle : t.login.registerSubtitle}
        </p>

        {mode === "register" && (
          <>
            <label className="field">
              <span>{t.login.firstName}</span>
              <input
                type="text"
                autoComplete="given-name"
                required
                value={firstName}
                onChange={(event) => setFirstName(event.target.value)}
              />
            </label>
            <label className="field">
              <span>{t.login.lastName}</span>
              <input
                type="text"
                autoComplete="family-name"
                required
                value={lastName}
                onChange={(event) => setLastName(event.target.value)}
              />
            </label>
            <label className="field">
              <span>{t.login.accountType}</span>
              <select
                value={accountType}
                onChange={(event) =>
                  setAccountType(event.target.value as "teacher" | "student" | "employee")
                }
              >
                <option value="teacher">{t.login.teacher}</option>
                <option value="student">{t.login.student}</option>
                <option value="employee">{t.login.employee}</option>
              </select>
            </label>
            {accountType === "employee" && (
              <p className="login-subtitle">{t.login.employeeAdminOnly}</p>
            )}
          </>
        )}
        <label className="field">
          <span>{t.login.email}</span>
          <input
            type="email"
            autoComplete="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
          {emailError && (
            <span className="field-error" role="alert">
              {emailError}
            </span>
          )}
        </label>
        <label className="field">
          <span>{t.login.password}</span>
          <input
            type="password"
            autoComplete={mode === "login" ? "current-password" : "new-password"}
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

        {notice && (
          <p className="form-success" role="status">
            {notice}
          </p>
        )}

        <button
          type="submit"
          className="send-button wide"
          disabled={submitting}
        >
          {submitting
            ? mode === "login"
              ? t.login.submitting
              : t.login.registering
            : mode === "login"
              ? t.login.submit
              : t.login.registerSubmit}
        </button>
        <p className="auth-switch">
          {mode === "login" ? t.login.noAccount : t.login.hasAccount}{" "}
          <button
            type="button"
            className="text-button"
            onClick={() => changeMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? t.login.createAccount : t.login.backToLogin}
          </button>
        </p>
      </form>
    </div>
  );
}
