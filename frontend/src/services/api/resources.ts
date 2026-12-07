import { apiRequest } from "./client";

export type LanguageCode = "en" | "hi" | "mr";

// Mirrors the read fields of apps.resources.serializers.ResourceSerializer
export interface Resource {
  id: number;
  title: string;
  description: string;
  resource_type: "pdf" | "powerpoint" | "word" | "excel" | "website_link" | "video" | "image";
  language: LanguageCode;
  category: string;
  tags: string[];
  original_source: string;
}

interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ResourceFilters {
  search?: string;
  category?: string;
  resource_type?: Resource["resource_type"];
  language?: LanguageCode;
}

const PAGE_SIZE = 100; // the API's max_page_size
const MAX_PAGES = 20;

// Reads every active resource the signed-in user may see, page by page,
// through the existing GET /api/v1/resources/ endpoint.
export async function listResources(filters: ResourceFilters = {}): Promise<Resource[]> {
  const all: Resource[] = [];
  for (let page = 1; page <= MAX_PAGES; page += 1) {
    const params = new URLSearchParams({ page_size: String(PAGE_SIZE), page: String(page) });
    for (const [key, value] of Object.entries(filters)) {
      if (value) params.set(key, value);
    }
    const data = await apiRequest<Paginated<Resource>>(`/resources/?${params.toString()}`);
    all.push(...data.results);
    if (!data.next) break;
  }
  return all;
}
