import type { Messages } from "../../locales";
import type { Resource } from "../../services/api/resources";
import { extractKeywords, scoreResource } from "./search";

export type MenuKey = keyof Messages["menu"];

// The order here is the order shown in the ☰ Menu.
export const MENU_ORDER: MenuKey[] = [
  "syllabus",
  "introduction",
  "videos",
  "timetable",
  "notes",
  "news",
  "ask",
];

/**
 * How each menu section picks resources from the approved library.
 * A resource appears in a section when its category equals one of the
 * section's category names (case-insensitive), or its title/tags/category
 * contain one of the section's keywords. Employees can therefore place a
 * resource in a section simply by setting its category, e.g. "ATL Syllabus".
 */
const SECTION_RULES: Record<Exclude<MenuKey, "ask">, { categories: string[]; keywords: string }> = {
  syllabus: {
    categories: ["ATL Syllabus", "Syllabus", "Curriculum", "ATL Curriculum", "ATL Course","syllabus", "level 1"],
    keywords: "syllabus curriculum",
  },
  introduction: {
    categories: ["Introduction to ATL", "Introduction", "About ATL","intro ATL"],
    keywords: "introduction overview",
  },
  videos: {
    categories: ["ATL Videos"],
    keywords: "",
  },
  timetable: {
    categories: ["Timetable & Activities", "Timetable", "Activities"],
    keywords: "timetable schedule activity activities calendar",
  },
  notes: {
    categories: ["Notes & Resources", "Notes", "Resources"],
    keywords: "notes handbook guide manual",
  },
  news: {
    categories: ["AIM News"],
    keywords: "",
  },
};

// "Notes & Resources" also lists every approved document file.
const DOCUMENT_TYPES = new Set<Resource["resource_type"]>(["pdf", "word", "powerpoint", "excel"]);

export function resourcesForSection(key: MenuKey, resources: Resource[]): Resource[] {
  if (key === "ask") return [];

  const rule = SECTION_RULES[key];
  const categories = rule.categories.map((name) => name.toLowerCase());
  const { groups } = extractKeywords(rule.keywords);

  return resources.filter((resource) => {
    if (key === "videos" && resource.resource_type === "video") return true;
    if (key === "notes" && DOCUMENT_TYPES.has(resource.resource_type)) return true;
    if (categories.includes(resource.category.trim().toLowerCase())) return true;
    if (groups.length === 0) return false;
    // Only titles, tags and category decide section membership, not descriptions.
    const noDescription = { ...resource, description: "" };
    return scoreResource(noDescription, groups).matchedGroups > 0;
  });
}
