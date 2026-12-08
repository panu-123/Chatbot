import { LANGUAGES, type Messages } from "../../locales";
import type { Resource } from "../../services/api/resources";

function safeLink(url: string): string | null {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" || parsed.protocol === "http:" ? parsed.href : null;
  } catch {
    return null;
  }
}

export function ResourceCard({ resource, t }: { resource: Resource; t: Messages }) {
  const link = safeLink(resource.original_source);
  const languageLabel =
    LANGUAGES.find((language) => language.code === resource.language)?.label ?? resource.language;
  const isVideo = resource.resource_type === "video";

  return (
    <article className="resource-card">
      <div className="resource-meta">
        <span className={`badge ${isVideo ? "badge-video" : ""}`}>
          {t.resourceTypes[resource.resource_type] ?? resource.resource_type}
        </span>
        <span className="badge badge-quiet">{languageLabel}</span>
      </div>
      <h3>{resource.title}</h3>
      {resource.description && <p>{resource.description}</p>}
      {link && (
        <a className="resource-link" href={link} target="_blank" rel="noopener noreferrer">
          {isVideo ? `▶ ${t.watchVideo}` : t.openLink} ↗
        </a>
      )}
    </article>
  );
}
