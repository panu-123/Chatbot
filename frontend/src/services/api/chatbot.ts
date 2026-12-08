import { apiRequest } from "./client";
import type { Resource } from "./resources";

export interface RagPassage {
  resource: Resource;
  excerpt: string;
  page_number: number | null;
  start_seconds: number | null;
}

interface RagAnswer {
  passages: RagPassage[];
}

export function askRagQuestion(question: string): Promise<RagAnswer> {
  return apiRequest<RagAnswer>("/chatbot/ask/", {
    method: "POST",
    body: { question },
  });
}
