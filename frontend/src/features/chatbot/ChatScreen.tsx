import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";

import { LanguageSwitcher } from "../../components/LanguageSwitcher";
import { format, type Messages } from "../../locales";
import { askRagQuestion, type RagPassage } from "../../services/api/chatbot";
import type { User } from "../../services/api/auth";
import { listResources, type LanguageCode, type Resource } from "../../services/api/resources";
import { MENU_ORDER, resourcesForSection, type MenuKey } from "./menu";
import { ResourceCard } from "./ResourceCard";
import { sortByLanguage } from "./search";

const MAX_SECTION_RESULTS = 10;

interface ChatMessage {
  id: number;
  from: "user" | "bot";
  text: string;
  resources?: Resource[];
  passages?: RagPassage[];
  note?: string;
  tone?: "warning";
}

interface ChatScreenProps {
  user: User;
  language: LanguageCode;
  t: Messages;
  onLanguageChange: (language: LanguageCode) => void;
  onLogout: () => void;
}

export function ChatScreen({ user, language, t, onLanguageChange, onLogout }: ChatScreenProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [menuOpen, setMenuOpen] = useState(false);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const resourcesRef = useRef<Promise<Resource[]> | null>(null);
  const nextId = useRef(1);
  const endRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Load the approved resource library once (existing GET /api/v1/resources/).
  const getResources = useCallback(() => {
    if (!resourcesRef.current) {
      resourcesRef.current = listResources().catch((error: unknown) => {
        resourcesRef.current = null; // allow a retry on the next question
        throw error;
      });
    }
    return resourcesRef.current;
  }, []);

  useEffect(() => {
    getResources().catch(() => undefined);
  }, [getResources]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, busy]);

  const push = (message: Omit<ChatMessage, "id">) => {
    const id = nextId.current;
    nextId.current += 1;
    setMessages((current) => [...current, { ...message, id }]);
  };

  const languageNote = (found: Resource[]) =>
    found.length > 0 && !found.some((resource) => resource.language === language)
      ? t.otherLanguageNote
      : undefined;

  const showSection = (key: Exclude<MenuKey, "ask">, resources: Resource[], label: string) => {
    const found = sortByLanguage(resourcesForSection(key, resources), language).slice(
      0,
      MAX_SECTION_RESULTS,
    );
    if (found.length === 0) {
      push({ from: "bot", text: format(t.sectionEmpty, { section: label }), tone: "warning" });
    } else {
      push({
        from: "bot",
        text: format(t.sectionFound, { section: label }),
        resources: found,
        note: languageNote(found),
      });
    }
  };

  const withResources = async (work: (resources: Resource[]) => void) => {
    setBusy(true);
    try {
      work(await getResources());
    } catch {
      push({ from: "bot", text: t.loadError, tone: "warning" });
    } finally {
      setBusy(false);
    }
  };

  const chooseMenuItem = (key: MenuKey) => {
    setMenuOpen(false);
    const label = t.menu[key];
    push({ from: "user", text: label });

    if (key === "ask") {
      push({ from: "bot", text: t.askPrompt });
      window.setTimeout(() => inputRef.current?.focus(), 50);
      return;
    }
    void withResources((resources) => showSection(key, resources, label));
  };

  const askQuestion = (event: FormEvent) => {
    event.preventDefault();
    const question = input.trim();
    if (!question || busy) return;
    setInput("");
    push({ from: "user", text: question });
    setBusy(true);
    void askRagQuestion(question)
      .then(({ passages }) => {
        if (passages.length === 0) {
          push({ from: "bot", text: t.noReliableAnswer, tone: "warning" });
          return;
        }
        push({
          from: "bot",
          text: t.ragEvidenceFound,
          passages,
          note: languageNote(passages.map((passage) => passage.resource)),
        });
      })
      .catch(() => {
        push({ from: "bot", text: t.loadError, tone: "warning" });
      })
      .finally(() => setBusy(false));
  };

  return (
    <div className="chat-shell">
      <header className="chat-header">
        <div className="chat-title">
          <span className="brand-mark" aria-hidden="true">
            K
          </span>
          <div>
            <strong>{t.appName}</strong>
            <span>{user.first_name || user.email}</span>
          </div>
        </div>
        <div className="chat-actions">
          <LanguageSwitcher value={language} onChange={onLanguageChange} label={t.language} />
          <button type="button" className="text-button" onClick={onLogout}>
            {t.logout}
          </button>
        </div>
      </header>

      <main className="chat-log" aria-live="polite">
        <section className="welcome-card" aria-label={t.appName}>

          <h1>{t.appName}</h1>
          <p className="welcome-namaskar">{t.namaskar}</p>
          <p className="welcome-help">{t.helpPrompt}</p>
          <button type="button" className="menu-button" onClick={() => setMenuOpen(true)}>
            {t.menuButton}
          </button>
        </section>

        {messages.map((message) => (
          <div key={message.id} className={`bubble-row ${message.from}`}>
            <div className={`bubble ${message.from} ${message.tone ?? ""}`}>
              <p>{message.text}</p>
              {message.resources && (
                <div className="resource-list">
                  {message.resources.map((resource) => (
                    <ResourceCard key={resource.id} resource={resource} t={t} />
                  ))}
                </div>
              )}
              {message.passages && (
                <div className="resource-list">
                  {message.passages.map((passage, index) => (
                    <div
                      className="rag-passage"
                      key={`${passage.resource.id}-${passage.page_number}-${passage.start_seconds}-${index}`}
                    >
                      <ResourceCard resource={passage.resource} t={t} />
                      {(passage.page_number !== null || passage.start_seconds !== null) && (
                        <p className="bubble-note">
                          {passage.page_number !== null
                            ? format(t.citationPage, { page: String(passage.page_number) })
                            : format(t.citationTime, {
                                time: formatTimestamp(passage.start_seconds ?? 0),
                              })}
                        </p>
                      )}
                      <blockquote className="rag-excerpt">{passage.excerpt}</blockquote>
                    </div>
                  ))}
                </div>
              )}
              {message.note && <p className="bubble-note">{message.note}</p>}
            </div>
          </div>
        ))}

        {busy && (
          <div className="bubble-row bot">
            <div className="bubble bot typing">{t.searching}</div>
          </div>
        )}
        <div ref={endRef} />
      </main>

      <form className="composer" onSubmit={askQuestion}>
        <button
          type="button"
          className="icon-button"
          aria-label={t.menuButton}
          onClick={() => setMenuOpen(true)}
        >
          ☰
        </button>
        <input
          ref={inputRef}
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder={t.inputPlaceholder}
          aria-label={t.inputPlaceholder}
          maxLength={500}
          enterKeyHint="send"
        />
        <button type="submit" className="send-button" disabled={busy || !input.trim()}>
          {t.send}
        </button>
      </form>

      {menuOpen && (
        <div className="menu-overlay" role="presentation" onClick={() => setMenuOpen(false)}>
          <nav
            className="menu-sheet"
            aria-label={t.menuButton}
            onClick={(event) => event.stopPropagation()}
          >
            <div className="menu-sheet-header">
              <strong>{t.menuButton}</strong>
              <button
                type="button"
                className="icon-button"
                aria-label={t.closeMenu}
                onClick={() => setMenuOpen(false)}
              >
                ✕
              </button>
            </div>
            {MENU_ORDER.map((key) => (
              <button
                key={key}
                type="button"
                className="menu-item"
                onClick={() => chooseMenuItem(key)}
              >
                {t.menu[key]}
              </button>
            ))}
          </nav>
        </div>
      )}
    </div>
  );
}

function formatTimestamp(seconds: number): string {
  const totalSeconds = Math.floor(seconds);
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const remainingSeconds = totalSeconds % 60;
  return hours > 0
    ? `${hours}:${String(minutes).padStart(2, "0")}:${String(remainingSeconds).padStart(2, "0")}`
    : `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;
}
