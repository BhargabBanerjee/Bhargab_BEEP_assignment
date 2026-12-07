const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[character]));

const initials = (company) => String(company || "?").trim().split(/\s+/).slice(0, 2).map((part) => part[0] || "").join("").toUpperCase();
const tone = (value) => {
  const tones = ["", "tone-teal", "tone-coral", "tone-blue"];
  return tones[[...String(value || "")].reduce((sum, char) => sum + char.charCodeAt(0), 0) % tones.length];
};

function safeExternalUrl(value) {
  try {
    const url = new URL(value);
    return ["https:", "http:"].includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}

function postedDate(value) {
  if (!value) return "";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.valueOf())) return "";
  return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" }).format(parsed);
}

function sourceName(value) {
  try { return new URL(value).hostname.replace(/^www\./, ""); }
  catch { return "Original source"; }
}

export function jobCard(job, savedKeys) {
  const key = escapeHtml(String(job.id || `${job.company}|${job.title}|${job.city}|${job.url}`));
  const externalUrl = safeExternalUrl(job.url);
  const date = postedDate(job.posted_on);
  const isSaved = savedKeys.has(String(job.id || `${job.company}|${job.title}|${job.city}|${job.url}`));
  const badges = [
    job.fresher_eligible ? '<span class="badge badge-fresher">Fresher-friendly</span>' : "",
    job.internship ? '<span class="badge badge-intern">Internship</span>' : "",
  ].filter(Boolean).join("");
  return `<article class="job-card">
    <div class="job-mark ${tone(job.company)}" aria-hidden="true">${escapeHtml(initials(job.company))}</div>
    <div class="job-main">
      <div class="job-title-row"><h4 class="job-title">${escapeHtml(job.title || "Role details unavailable")}</h4>${badges}</div>
      <div class="job-company">${escapeHtml(job.company || "Company not listed")}</div>
      <div class="job-meta">
        ${job.city ? `<span class="meta-chip location">⌖ ${escapeHtml(job.city)}</span>` : ""}
        ${job.experience ? `<span class="meta-chip">${escapeHtml(job.experience)}</span>` : ""}
        ${date ? `<span class="meta-chip">Posted ${escapeHtml(date)}</span>` : ""}
        ${externalUrl ? `<span class="meta-chip">${escapeHtml(sourceName(externalUrl))}</span>` : ""}
      </div>
    </div>
    <div class="job-actions">
      <button class="save-button ${isSaved ? "saved" : ""}" type="button" data-save-job="${key}" aria-label="${isSaved ? "Remove saved job" : "Save job"}" aria-pressed="${isSaved}">
        <svg viewBox="0 0 24 24" fill="${isSaved ? "currentColor" : "none"}" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 4.8A1.8 1.8 0 0 1 7.8 3h8.4A1.8 1.8 0 0 1 18 4.8V21l-6-3.8L6 21z"/></svg>
      </button>
      ${externalUrl ? `<a class="job-link" href="${escapeHtml(externalUrl)}" target="_blank" rel="noopener noreferrer">View opportunity <span aria-hidden="true">↗</span></a>` : '<span class="meta-chip">Source link unavailable</span>'}
    </div>
  </article>`;
}

export function previewCard(job, index) {
  const badge = job.fresher_eligible ? "Fresher-friendly" : job.internship ? "Internship" : escapeHtml(job.experience || "Opportunity");
  return `<div class="preview-job">
    <span class="company-mark ${["", "teal", "coral"][index % 3]}">${escapeHtml(initials(job.company))}</span>
    <span><span class="preview-job-title">${escapeHtml(job.title || "Opportunity")}</span><span class="preview-job-company">${escapeHtml(job.company || "Company")} · ${escapeHtml(job.city || "Location not listed")}</span></span>
    <span class="preview-job-tag">${badge}</span>
  </div>`;
}

export function emptyState({ saved = false, query = false } = {}) {
  if (saved) return `<div class="empty-state saved-empty"><span class="empty-icon saved-empty-icon"><svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M9 5.5h14a2 2 0 0 1 2 2v19l-9-5.5-9 5.5v-19a2 2 0 0 1 2-2Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M13 11h6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg></span><span class="saved-empty-kicker">A LITTLE SPACE FOR WHAT'S NEXT</span><h3>Your shortlist starts here.</h3><p>Save the opportunities that feel promising. They will be ready here whenever you want to pick up the search.</p><a class="button button-primary" href="#discover">Explore opportunities <span aria-hidden="true">&#8594;</span></a></div>`;
  if (query) return `<div class="empty-state"><span class="empty-icon">⌕</span><h3>No roles match those filters.</h3><p>Try a broader keyword or another city. The right opportunity may be one search away.</p><button class="button button-primary" type="button" data-reset-search>Clear filters <span>→</span></button></div>`;
  return `<div class="empty-state"><span class="empty-icon">✧</span><h3>Nothing new in this view yet.</h3><p>Try all opportunities or check back as new roles are added to the feed.</p><button class="button button-primary" type="button" data-show-all>See all opportunities <span>→</span></button></div>`;
}

export function errorState(offline = false) {
  return `<div class="error-state"><span class="empty-icon">${offline ? "⌁" : "↻"}</span><h3>${offline ? "You seem to be offline." : "We could not reach the job feed."}</h3><p>${offline ? "Reconnect to the internet, then try again. Your saved roles are still on this device." : "The opportunity feed did not respond. Give it a moment and try again."}</p><button class="button button-primary" type="button" data-retry>Try again <span>↻</span></button></div>`;
}
