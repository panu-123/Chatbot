// Keyword matching of teacher questions against approved resources.
// No AI service is used: an answer is only ever a list of approved
// resources whose own title/description/tags/category match the question.

import type { LanguageCode, Resource } from "../../services/api/resources";

// Words that carry no meaning for search (English, Hindi, Marathi).
const STOPWORDS = new Set(
  `a an the is are was were be been am do does did to of in on at for from by with and or but
  not no yes this that these those it its i me my we our you your he she they them their what
  which who whom whose when where why how can could should would will shall may might must
  please tell show give share find get want need know about any some all more most there here
  have has had into onto than then also just only very so if as up out use using via per
  hi hello namaste namaskar sir madam maam teacher teachers
  क्या कैसे कब कहाँ कहां क्यों कौन कौनसा कौन-सा है हैं था थे थी हो होता होती होते में से
  को का की के पर और या भी तो यह ये वह वे इस उस इन उन मैं मुझे मेरा मेरी हम हमें आप आपका
  आपकी कृपया बताइए बताओ बताएं बताएँ दिखाइए चाहिए करें करना करते कर एक लिए साथ बारे बारेमें
  काय कसे कसा कशी कधी कुठे का कोण आहे आहेत होते होता होती मध्ये चा ची चे च्या ला ना ने
  आणि किंवा पण हे ही हा ते त्या मी मला माझा माझी आम्ही आम्हाला तुम्ही तुमचा तुमची कृपया
  सांगा दाखवा पाहिजे करा करणे साठी बद्दल एक करावे करावा करावी करू करायचे कसं करे करूँ जाता जाती
  जाते होगा होगी`
    .split(/\s+/)
    .filter(Boolean),
);

// Words that appear in almost every ATL resource. On their own they cannot
// identify a specific answer, so they are not used for ranking.
const GENERIC = new Set([
  "atl", "atal", "tinkering", "lab", "labs", "aim",
  "एटीएल", "अटल", "टिंकरिंग", "लैब", "लॅब", "प्रयोगशाला",
]);

// Small Hindi/Marathi → English glossary so questions typed in Hindi or
// Marathi can still find resources whose titles are in English.
// Extend this list as more approved resources are added.
const GLOSSARY: Record<string, string[]> = {
  वीडियो: ["video"], विडियो: ["video"], व्हिडिओ: ["video"], व्हिडीओ: ["video"],
  पाठ्यक्रम: ["syllabus", "curriculum"], अभ्यासक्रम: ["syllabus", "curriculum"],
  सिलेबस: ["syllabus"],
  परिचय: ["introduction", "overview"], ओळख: ["introduction", "overview"],
  समय: ["timetable", "schedule"], सारणी: ["timetable"], "समय-सारणी": ["timetable", "schedule"],
  वेळापत्रक: ["timetable", "schedule"],
  गतिविधि: ["activity"], गतिविधियाँ: ["activity"], गतिविधियां: ["activity"], उपक्रम: ["activity"],
  नोट्स: ["notes"], संसाधन: ["resource"], संसाधने: ["resource"],
  पोर्टल: ["portal"], डैशबोर्ड: ["dashboard"], डॅशबोर्ड: ["dashboard"],
  प्रबंधन: ["manage", "management"], व्यवस्थापन: ["manage", "management"],
  अनुपालन: ["compliance"], दिशानिर्देश: ["guidelines"], मार्गदर्शक: ["guidelines"],
  ट्यूटोरियल: ["tutorial"], प्रशिक्षण: ["training", "tutorial"],
  स्कूल: ["school"], विद्यालय: ["school"], शाळा: ["school"], शाला: ["school"],
  प्रश्न: ["query"], समस्या: ["query"], शंका: ["query"],
  उपयोग: ["utilisation", "utilization"], प्रमाणपत्र: ["certificate"],
  एकीकरण: ["integrate"], जोड़ना: ["integrate"],
};

const DEVANAGARI = /[ऀ-ॿ]/;

// Exact glossary hit first, otherwise a close word form
// (e.g. "व्यवस्थापित" → "व्यवस्थापन").
function glossaryLookup(token: string): string[] {
  if (GLOSSARY[token]) return GLOSSARY[token];
  if (!DEVANAGARI.test(token)) return [];
  for (const [key, translations] of Object.entries(GLOSSARY)) {
    const shorter = Math.min(key.length, token.length);
    if (shorter >= 4 && commonPrefix(key, token) >= Math.max(4, shorter - 3)) return translations;
  }
  return [];
}

export function tokenize(text: string): string[] {
  return text
    .toLowerCase()
    .normalize("NFC")
    .split(/[^\p{L}\p{M}\p{N}-]+/u)
    .flatMap((token) => (GLOSSARY[token] ? [token] : token.split("-")))
    .filter((token) => token.length >= 2);
}

// Each keyword group is one idea from the question, with translations.
export interface KeywordGroup {
  original: string;
  variants: string[];
}

export function extractKeywords(question: string): {
  groups: KeywordGroup[];
  genericOnly: boolean;
} {
  const seen = new Set<string>();
  const groups: KeywordGroup[] = [];
  let hadGeneric = false;

  for (const token of tokenize(question)) {
    if (STOPWORDS.has(token) || seen.has(token)) continue;
    seen.add(token);
    if (GENERIC.has(token)) {
      hadGeneric = true;
      continue;
    }
    groups.push({ original: token, variants: [token, ...glossaryLookup(token)] });
  }
  return { groups: groups.slice(0, 8), genericOnly: groups.length === 0 && hadGeneric };
}

function commonPrefix(a: string, b: string): number {
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i += 1;
  return i;
}

// "manage" ↔ "management", "integrate" ↔ "integration", "video" ↔ "videos".
export function wordsMatch(keyword: string, word: string): boolean {
  if (keyword === word) return true;
  if (DEVANAGARI.test(keyword)) {
    return keyword.length >= 3 && word.length >= 3 && (word.startsWith(keyword) || keyword.startsWith(word));
  }
  if (keyword.length < 4 || word.length < 4) return false;
  const shorter = Math.min(keyword.length, word.length);
  return commonPrefix(keyword, word) >= Math.max(4, shorter - 3);
}

interface Field {
  words: string[];
  weight: number;
}

function resourceFields(resource: Resource): Field[] {
  return [
    { words: tokenize(resource.title), weight: 3 },
    { words: tokenize(resource.tags.join(" ")), weight: 2 },
    { words: tokenize(resource.category), weight: 1.5 },
    { words: tokenize(resource.description), weight: 1 },
  ];
}

export interface ScoredResource {
  resource: Resource;
  score: number;
  matchedGroups: number;
}

export function scoreResource(resource: Resource, groups: KeywordGroup[]): ScoredResource {
  const fields = resourceFields(resource);
  let score = 0;
  let matchedGroups = 0;
  for (const group of groups) {
    let best = 0;
    for (const field of fields) {
      if (field.weight <= best) continue;
      if (field.words.some((word) => group.variants.some((variant) => wordsMatch(variant, word)))) {
        best = field.weight;
      }
    }
    if (best > 0) {
      matchedGroups += 1;
      score += best;
    }
  }
  return { resource, score, matchedGroups };
}

export function sortByLanguage(resources: Resource[], language: LanguageCode): Resource[] {
  return [...resources].sort(
    (a, b) => Number(b.language === language) - Number(a.language === language),
  );
}

export const MAX_RESULTS = 5;

/**
 * Returns approved resources relevant to the question, best first.
 * A resource counts as a reliable match only when it covers at least half
 * of the meaningful words in the question (and as many as the best match);
 * otherwise nothing is returned
 * and the chat says it could not find a reliable answer.
 */
export function findRelevantResources(
  question: string,
  resources: Resource[],
  language: LanguageCode,
): Resource[] {
  const { groups } = extractKeywords(question);
  if (groups.length === 0) return [];
  const required = Math.max(1, Math.ceil(groups.length / 2));

  const scored = resources
    .map((resource) => scoreResource(resource, groups))
    .filter((item) => item.matchedGroups >= required);
  // Keep only the resources that match as much of the question as the best one,
  // so a partial match is never shown next to a much better one.
  const best = Math.max(0, ...scored.map((item) => item.matchedGroups));

  return scored
    .filter((item) => item.matchedGroups === best)
    .sort(
      (a, b) =>
        b.matchedGroups - a.matchedGroups ||
        b.score - a.score ||
        Number(b.resource.language === language) - Number(a.resource.language === language),
    )
    .slice(0, MAX_RESULTS)
    .map((item) => item.resource);
}
