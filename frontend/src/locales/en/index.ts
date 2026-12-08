const en = {
  languageName: "English",
  appName: "ATL Teacher Assistant",
  greeting: "Hi! 👋 Welcome!",
  namaskar: "Welcome! 🙏",
  helpPrompt: "How can I help you today?",
  menuButton: "☰ Menu",
  closeMenu: "Close menu",
  language: "Language",
  logout: "Log out",

  menu: {
    syllabus: "ATL Syllabus",
    introduction: "Introduction to ATL",
    videos: "ATL Videos",
    timetable: "Timetable & Activities",
    notes: "Notes & Resources",
    news: "AIM News",
    ask: "Ask a Question",
  },

  sectionFound: "Here are the approved resources for “{section}”:",
  sectionEmpty:
    "There are no approved resources for “{section}” yet. Please check again later or contact your ATL coordinator.",
  askPrompt:
    "Please type your question below. I will answer only from approved ATL resources and share their original links.",
  answerFound: "Based on the approved ATL resources, these are the most relevant for your question:",
  ragEvidenceFound: "Here are relevant excerpts retrieved from approved ATL resources:",
  noReliableAnswer:
    "Sorry, I could not find a reliable answer to this in the approved ATL resources. I don't want to guess. Please try different words, use the ☰ Menu, or contact your ATL coordinator.",
  tooShort: "Please type a little more so I can search the approved resources.",
  otherLanguageNote: "Not available in your selected language — shown in the original language.",
  loadError: "I could not reach the resource library right now. Please check your connection and try again.",

  inputPlaceholder: "Type your question…",
  send: "Send",
  searching: "Searching indexed ATL documents and video transcripts…",
  openLink: "Open original link",
  watchVideo: "Watch video",
  citationPage: "PDF page {page}",
  citationTime: "Video timestamp {time}",

  resourceTypes: {
    pdf: "PDF",
    powerpoint: "PowerPoint",
    word: "Word",
    excel: "Excel",
    website_link: "Website",
    video: "Video",
    image: "Image",
  },

  login: {
    title: "Teacher sign in",
    subtitle: "Use the email and password registered for your account.",
    registerTitle: "Create your account",
    registerSubtitle: "Sign up for a Teacher or Student account.",
    email: "Email",
    emailExists: "User with this Email already exists.",
    firstName: "First name",
    lastName: "Last name",
    accountType: "Account type",
    teacher: "Teacher",
    student: "Student",
    employee: "Employee",
    employeeAdminOnly: "Employee accounts must be created by an authorized administrator.",
    password: "Password",
    submit: "Sign in",
    submitting: "Signing in…",
    registerSubmit: "Sign up",
    registering: "Creating account…",
    noAccount: "Don't have an account?",
    hasAccount: "Already have an account?",
    createAccount: "Sign up",
    backToLogin: "Sign in",
    registered: "Account created. You can now sign in.",
    failed: "Invalid email or password.",
    networkError: "Could not reach the server. Please try again.",
  },
};

export default en;
export type Messages = typeof en;
