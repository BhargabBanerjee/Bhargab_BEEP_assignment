const STORAGE_KEY = "northstar.saved-jobs.v1";

export function readSavedJobs() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(saved) ? saved.filter((job) => job && typeof job === "object") : [];
  } catch {
    return [];
  }
}

export function writeSavedJobs(jobs) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(jobs));
    return true;
  } catch {
    return false;
  }
}

export function jobKey(job) {
  return String(job.id || `${job.company || ""}|${job.title || ""}|${job.city || ""}|${job.url || ""}`);
}
