import { useEffect, useState } from "react";

import { LoginScreen } from "./features/authentication/LoginScreen";
import { ChatScreen } from "./features/chatbot/ChatScreen";
import { getMessages, loadLanguage, saveLanguage } from "./locales";
import { getCurrentUser, logout, type User } from "./services/api/auth";
import type { LanguageCode } from "./services/api/resources";

type Session = { status: "checking" } | { status: "signed-out" } | { status: "signed-in"; user: User };

function App() {
  const [language, setLanguage] = useState<LanguageCode>(loadLanguage);
  const [session, setSession] = useState<Session>({ status: "checking" });
  const t = getMessages(language);

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  // Reuse an existing Django session if the teacher is already signed in.
  useEffect(() => {
    getCurrentUser()
      .then((user) => setSession({ status: "signed-in", user }))
      .catch(() => setSession({ status: "signed-out" }));
  }, []);

  const changeLanguage = (next: LanguageCode) => {
    setLanguage(next);
    saveLanguage(next);
  };

  const signOut = async () => {
    try {
      await logout();
    } finally {
      setSession({ status: "signed-out" });
    }
  };

  if (session.status === "checking") {
    return <div className="loading-screen">{t.appName}</div>;
  }

  if (session.status === "signed-out") {
    return (
      <LoginScreen
        t={t}
        language={language}
        onLanguageChange={changeLanguage}
        onLogin={(user) => setSession({ status: "signed-in", user })}
      />
    );
  }

  return (
    <ChatScreen
      user={session.user}
      language={language}
      t={t}
      onLanguageChange={changeLanguage}
      onLogout={signOut}
    />
  );
}

export default App;
