const API_BASE = document.querySelector('meta[name="jobfeed-api-base"]')?.content.trim().replace(/\/+$/, "") || "";
const apiUrl = (path) => `${API_BASE}/${path}`;

export async function getJobs({ city = "", query = "", category = "all" } = {}) {
  const params = new URLSearchParams({
    city: city.trim(),
    q: query.trim(),
    category,
    fresher_only: category === "fresher" ? "true" : "false",
  });
  const response = await fetch(`${apiUrl("jobs")}?${params}`, {
    headers: { Accept: "application/json" },
    signal: AbortSignal.timeout(12000),
  });
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
  if (!Array.isArray(body)) throw new Error("The job feed returned an unexpected response.");
  return body;
}

export async function getCities() {
  const response = await fetch(apiUrl("cities"), { headers: { Accept: "application/json" } });
  const body = await response.json();
  if (!response.ok || !Array.isArray(body)) throw new Error("Could not load city options.");
  return body;
}
