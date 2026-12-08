import type { Messages } from "../en";

const mr: Messages = {
  languageName: "मराठी",
  appName: "ATL Teacher Assistant",
  greeting: "नमस्ते! 👋 स्वागत आहे!",
  namaskar: "नमस्कार! 🙏",
  helpPrompt: "आज मी तुमची काय मदत करू?",
  menuButton: "☰ मेनू",
  closeMenu: "मेनू बंद करा",
  language: "भाषा",
  logout: "लॉग आउट",

  menu: {
    syllabus: "ATL अभ्यासक्रम",
    introduction: "ATL ची ओळख",
    videos: "ATL व्हिडिओ",
    timetable: "वेळापत्रक आणि उपक्रम",
    notes: "नोट्स आणि संसाधने",
    news: "AIM बातम्या",
    ask: "प्रश्न विचारा",
  },

  sectionFound: "“{section}” साठी मान्यताप्राप्त संसाधने ही आहेत:",
  sectionEmpty:
    "“{section}” साठी अजून कोणतेही मान्यताप्राप्त संसाधन उपलब्ध नाही. कृपया नंतर पाहा किंवा तुमच्या ATL समन्वयकांशी संपर्क साधा.",
  askPrompt:
    "कृपया खाली तुमचा प्रश्न लिहा. मी फक्त मान्यताप्राप्त ATL संसाधनांवर आधारित उत्तर देईन आणि त्यांच्या मूळ लिंक देईन.",
  answerFound: "मान्यताप्राप्त ATL संसाधनांपैकी तुमच्या प्रश्नासाठी सर्वात उपयुक्त ही आहेत:",
  ragEvidenceFound: "मान्यताप्राप्त ATL संसाधनांमधून मिळालेले संबंधित उतारे:",
  noReliableAnswer:
    "माफ करा, मान्यताप्राप्त ATL संसाधनांमध्ये याचे विश्वसनीय उत्तर सापडले नाही. मी अंदाज लावू इच्छित नाही. कृपया वेगळ्या शब्दांत विचारा, ☰ मेनू वापरा किंवा तुमच्या ATL समन्वयकांशी संपर्क साधा.",
  tooShort: "कृपया थोडे अधिक लिहा, म्हणजे मी मान्यताप्राप्त संसाधनांमध्ये शोधू शकेन.",
  otherLanguageNote: "तुम्ही निवडलेल्या भाषेत उपलब्ध नाही — मूळ भाषेत दाखवले आहे.",
  loadError: "आत्ता संसाधन लायब्ररीशी संपर्क होऊ शकला नाही. कृपया कनेक्शन तपासा आणि पुन्हा प्रयत्न करा.",

  inputPlaceholder: "तुमचा प्रश्न लिहा…",
  send: "पाठवा",
  searching: "अनुक्रमित ATL दस्तऐवज आणि व्हिडिओ प्रतिलेखांमध्ये शोधत आहे…",
  openLink: "मूळ लिंक उघडा",
  watchVideo: "व्हिडिओ पाहा",
  citationPage: "PDF पृष्ठ {page}",
  citationTime: "व्हिडिओ वेळ {time}",

  resourceTypes: {
    pdf: "PDF",
    powerpoint: "PowerPoint",
    word: "Word",
    excel: "Excel",
    website_link: "वेबसाइट",
    video: "व्हिडिओ",
    image: "चित्र",
  },

  login: {
    title: "शिक्षक साइन इन",
    subtitle: "तुमच्या खात्यासाठी नोंदणीकृत ईमेल आणि पासवर्ड वापरा.",
    registerTitle: "तुमचे खाते तयार करा",
    registerSubtitle: "शिक्षक किंवा विद्यार्थी खात्यासाठी साइन अप करा.",
    email: "ईमेल",
    emailExists: "या ईमेलचा वापरकर्ता आधीपासून अस्तित्वात आहे.",
    firstName: "पहिले नाव",
    lastName: "आडनाव",
    accountType: "खात्याचा प्रकार",
    teacher: "शिक्षक",
    student: "विद्यार्थी",
    employee: "कर्मचारी",
    employeeAdminOnly: "कर्मचारी खाती फक्त अधिकृत प्रशासक तयार करू शकतात.",
    password: "पासवर्ड",
    submit: "साइन इन करा",
    submitting: "साइन इन होत आहे…",
    registerSubmit: "साइन अप करा",
    registering: "खाते तयार होत आहे…",
    noAccount: "तुमचे खाते नाही का?",
    hasAccount: "तुमचे आधीपासून खाते आहे का?",
    createAccount: "साइन अप करा",
    backToLogin: "साइन इन करा",
    registered: "खाते तयार झाले. आता तुम्ही साइन इन करू शकता.",
    failed: "ईमेल किंवा पासवर्ड चुकीचा आहे.",
    networkError: "सर्व्हरशी संपर्क होऊ शकला नाही. कृपया पुन्हा प्रयत्न करा.",
  },
};

export default mr;
