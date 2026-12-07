import { LANGUAGES } from "../locales";
import type { LanguageCode } from "../services/api/resources";

interface LanguageSwitcherProps {
  value: LanguageCode;
  onChange: (language: LanguageCode) => void;
  label: string;
}

export function LanguageSwitcher({ value, onChange, label }: LanguageSwitcherProps) {
  return (
    <label className="language-switcher">
      <span className="visually-hidden">{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value as LanguageCode)}>
        {LANGUAGES.map((language) => (
          <option key={language.code} value={language.code}>
            {language.label}
          </option>
        ))}
      </select>
    </label>
  );
}
