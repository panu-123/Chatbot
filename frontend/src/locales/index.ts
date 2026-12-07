import en, { type Messages } from "./en";
import hi from "./hi";
import mr from "./mr";
import type { LanguageCode } from "../services/api/resources";

export type { Messages };

export const LANGUAGES: { code: LanguageCode; label: string }[] = [
  { code: "en", label: "English" },
  { code: "hi", label: "हिन्दी" },
  { code: "mr", label: "मराठी" },
];

const catalogs: Record<LanguageCode, Messages> = { en, hi, mr };

export function getMessages(language: LanguageCode): Messages {
  return catalogs[language] ?? en;
}

export function format(template: string, values: Record<string, string>): string {
  return template.replace(/\{(\w+)\}/g, (match, key: string) => values[key] ?? match);
}

const STORAGE_KEY = "karigar.language";

export function loadLanguage(): LanguageCode {
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved === "en" || saved === "hi" || saved === "mr") return saved;
  } catch {
    // Storage can be unavailable (private mode); fall back to English.
  }
  return "en";
}

export function saveLanguage(language: LanguageCode) {
  try {
    window.localStorage.setItem(STORAGE_KEY, language);
  } catch {
    // Ignore — the choice still applies for this visit.
  }
}
