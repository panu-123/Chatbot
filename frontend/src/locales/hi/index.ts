import type { Messages } from "../en";

const hi: Messages = {
  languageName: "हिन्दी",
  appName: "Karigar Teacher Assistant",
  greeting: "नमस्ते! 👋 स्वागत है!",
  namaskar: "नमस्कार! 🙏",
  helpPrompt: "आज मैं आपकी क्या मदद करूँ?",
  menuButton: "☰ मेनू",
  closeMenu: "मेनू बंद करें",
  language: "भाषा",
  logout: "लॉग आउट",

  menu: {
    syllabus: "ATL पाठ्यक्रम",
    introduction: "ATL का परिचय",
    videos: "ATL वीडियो",
    timetable: "समय-सारणी और गतिविधियाँ",
    notes: "नोट्स और संसाधन",
    ask: "प्रश्न पूछें",
  },

  sectionFound: "“{section}” के लिए स्वीकृत संसाधन ये हैं:",
  sectionEmpty:
    "“{section}” के लिए अभी कोई स्वीकृत संसाधन उपलब्ध नहीं है। कृपया बाद में देखें या अपने ATL समन्वयक से संपर्क करें।",
  askPrompt:
    "कृपया नीचे अपना प्रश्न लिखें। मैं केवल स्वीकृत ATL संसाधनों के आधार पर उत्तर दूँगा और उनकी मूल लिंक साझा करूँगा।",
  answerFound: "स्वीकृत ATL संसाधनों में से आपके प्रश्न के लिए सबसे उपयुक्त ये हैं:",
  noReliableAnswer:
    "क्षमा करें, स्वीकृत ATL संसाधनों में इसका कोई विश्वसनीय उत्तर नहीं मिला। मैं अनुमान नहीं लगाना चाहता। कृपया दूसरे शब्दों में पूछें, ☰ मेनू देखें या अपने ATL समन्वयक से संपर्क करें।",
  tooShort: "कृपया थोड़ा और लिखें ताकि मैं स्वीकृत संसाधनों में खोज सकूँ।",
  otherLanguageNote: "आपकी चुनी हुई भाषा में उपलब्ध नहीं — मूल भाषा में दिखाया गया है।",
  loadError: "अभी संसाधन लाइब्रेरी से संपर्क नहीं हो पाया। कृपया अपना कनेक्शन जाँचें और फिर कोशिश करें।",

  inputPlaceholder: "अपना प्रश्न लिखें…",
  send: "भेजें",
  searching: "स्वीकृत संसाधनों में खोज रहे हैं…",
  openLink: "मूल लिंक खोलें",
  watchVideo: "वीडियो देखें",

  resourceTypes: {
    pdf: "PDF",
    powerpoint: "PowerPoint",
    word: "Word",
    excel: "Excel",
    website_link: "वेबसाइट",
    video: "वीडियो",
    image: "चित्र",
  },

  login: {
    title: "शिक्षक साइन इन",
    subtitle: "अपने खाते के लिए पंजीकृत ईमेल और पासवर्ड का उपयोग करें।",
    email: "ईमेल",
    password: "पासवर्ड",
    submit: "साइन इन करें",
    submitting: "साइन इन हो रहा है…",
    failed: "ईमेल या पासवर्ड गलत है।",
    networkError: "सर्वर से संपर्क नहीं हो पाया। कृपया फिर कोशिश करें।",
  },
};

export default hi;
