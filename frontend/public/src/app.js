import { getCities, getJobs } from "./api.js";
import { emptyState, errorState, jobCard, previewCard } from "./components.js";
import { jobKey, readSavedJobs, writeSavedJobs } from "./saved.js";

const state = { category: "all", view: "discover", saved: readSavedJobs(), request: 0, toastTimer: null };
const $ = (selector) => document.querySelector(selector);
const results = $("#job-results");
const form = $("#search-form");
const roleInput = $("#role-input");
const cityInput = $("#city-input");
const countLabel = $("#result-count");
const feedStatus = $(".feed-status");

function setStatus(message, mode = "online") {
  $("#feed-status-text").textContent = message;
  feedStatus.classList.toggle("is-online", mode === "online");
  feedStatus.classList.toggle("is-error", mode === "error");
}

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("visible");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => toast.classList.remove("visible"), 2600);
}

function updateSavedCount() {
  $("#saved-count").textContent = String(state.saved.length);
}

function updateHeading() {
  const savedView = state.view === "saved";
  $("#discover").classList.toggle("saved-view", savedView);
  $("#discover .section-kicker").textContent = savedView ? "YOUR SHORTLIST" : "THE OPPORTUNITY DESK";
  $("#discover-title").textContent = savedView ? "Good roles are worth keeping close." : "Find the right role. Without the noise.";
  $("#discover .discovery-heading p").textContent = savedView
    ? "Your saved opportunities, ready when you are."
    : "Search the live job feed, then narrow it down to what feels right.";
  $("#results-title").textContent = savedView ? "Saved opportunities" : ({ all: "All opportunities", fresher: "Fresher-friendly roles", internship: "Internships" }[state.category]);
  $("#results-subtitle").textContent = savedView ? "Kept here for your next step." : "Thoughtful opportunities, gathered in one place.";
  form.hidden = savedView;
  $(".filter-sidebar").hidden = savedView;
  $("#clear-filters").hidden = savedView;
  feedStatus.hidden = savedView;
}

function renderPreview(jobs) {
  const preview = $("#hero-job-preview");
  if (!jobs.length) {
    preview.innerHTML = '<div class="preview-job"><span class="company-mark">✦</span><span><span class="preview-job-title">Your next role is out there</span><span class="preview-job-company">Search to find your fit</span></span><span class="preview-job-tag">Explore</span></div>';
    return;
  }
  preview.innerHTML = jobs.slice(0, 3).map(previewCard).join("");
}

function renderSaved() {
  const savedKeys = new Set(state.saved.map(jobKey));
  countLabel.textContent = `${state.saved.length} ${state.saved.length === 1 ? "role" : "roles"}`;
  results.setAttribute("aria-busy", "false");
  results.innerHTML = state.saved.length
    ? state.saved.map((job) => jobCard(job, savedKeys)).join("")
    : emptyState({ saved: true });
  updateHeading();
}

function renderJobs(jobs) {
  documentJobs = jobs;
  const savedKeys = new Set(state.saved.map(jobKey));
  countLabel.textContent = `${jobs.length} ${jobs.length === 1 ? "role" : "roles"}`;
  results.setAttribute("aria-busy", "false");
  results.innerHTML = jobs.length
    ? jobs.map((job) => jobCard(job, savedKeys)).join("")
    : emptyState({ query: Boolean(roleInput.value.trim() || cityInput.value.trim()) });
  renderPreview(jobs);
  updateHeading();
}

async function loadJobs() {
  if (state.view === "saved") return renderSaved();
  const request = ++state.request;
  results.setAttribute("aria-busy", "true");
  results.innerHTML = '<div class="skeleton-card"></div><div class="skeleton-card"></div><div class="skeleton-card"></div>';
  setStatus("Connecting to live feed", "loading");
  updateHeading();
  try {
    const jobs = await getJobs({ city: cityInput.value, query: roleInput.value, category: state.category });
    if (request !== state.request) return;
    setStatus("Live opportunities", "online");
    renderJobs(jobs);
  } catch (error) {
    if (request !== state.request) return;
    setStatus("Feed unavailable", "error");
    results.setAttribute("aria-busy", "false");
    results.innerHTML = errorState(!navigator.onLine);
    renderPreview([]);
    if (navigator.onLine) console.error("Job feed request failed:", error);
  }
}

function activateCategory(category) {
  state.category = category;
  state.view = "discover";
  const radio = document.querySelector(`input[name="category"][value="${category}"]`);
  if (radio) radio.checked = true;
  loadJobs();
}

function openDiscover() {
  state.view = "discover";
  document.querySelectorAll(".nav-link").forEach((link) => link.classList.toggle("active", link.dataset.view === "discover"));
  loadJobs();
}

function closeMobileMenu() {
  $("#main-nav").classList.remove("open");
  $("#menu-toggle").setAttribute("aria-expanded", "false");
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  state.view = "discover";
  document.querySelectorAll(".nav-link").forEach((link) => link.classList.toggle("active", link.dataset.view === "discover"));
  loadJobs();
});

cityInput.addEventListener("change", () => {
  state.view = "discover";
  loadJobs();
});

document.querySelectorAll('input[name="category"]').forEach((input) => input.addEventListener("change", () => activateCategory(input.value)));

$("#clear-filters").addEventListener("click", () => {
  roleInput.value = "";
  cityInput.value = "";
  activateCategory("all");
});

document.querySelectorAll("[data-view]").forEach((link) => link.addEventListener("click", (event) => {
  const view = link.dataset.view;
  closeMobileMenu();
  if (view === "saved") {
    event.preventDefault();
    state.view = "saved";
    document.querySelectorAll(".nav-link").forEach((item) => item.classList.toggle("active", item === link));
    renderSaved();
  } else if (view === "discover") {
    state.view = "discover";
    document.querySelectorAll(".nav-link").forEach((item) => item.classList.toggle("active", item === link));
    loadJobs();
  }
}));

document.querySelectorAll("[data-category]").forEach((link) => link.addEventListener("click", () => {
  closeMobileMenu();
  activateCategory(link.dataset.category);
  document.querySelectorAll(".nav-link").forEach((item) => item.classList.toggle("active", item === link));
}));

$("#menu-toggle").addEventListener("click", () => {
  const menu = $("#main-nav");
  const open = menu.classList.toggle("open");
  $("#menu-toggle").setAttribute("aria-expanded", String(open));
});

document.addEventListener("click", (event) => {
  const saveButton = event.target.closest("[data-save-job]");
  if (saveButton) {
    const key = saveButton.dataset.saveJob;
    const current = [...state.saved];
    if (current.some((job) => jobKey(job) === key)) {
      state.saved = current.filter((job) => jobKey(job) !== key);
      showToast("Removed from your saved roles.");
    } else {
      const job = state.view === "saved" ? null : documentJobs.find((item) => jobKey(item) === key);
      if (!job) return;
      state.saved = [job, ...current];
      showToast("Saved for when you are ready.");
    }
    if (!writeSavedJobs(state.saved)) showToast("This browser could not save your shortlist.");
    updateSavedCount();
    if (state.view === "saved") renderSaved();
    else renderJobs(documentJobs);
    return;
  }
  if (event.target.closest("[data-retry]")) loadJobs();
  if (event.target.closest("[data-reset-search]")) {
    roleInput.value = "";
    cityInput.value = "";
    activateCategory("all");
  }
  if (event.target.closest("[data-show-all]")) activateCategory("all");
});

let documentJobs = [];

window.addEventListener("offline", () => {
  if (state.view !== "saved") {
    setStatus("You are offline", "error");
    results.setAttribute("aria-busy", "false");
    results.innerHTML = errorState(true);
  }
});
window.addEventListener("online", () => { if (state.view !== "saved") loadJobs(); });

updateSavedCount();
getCities().then((cities) => {
  const selectedCity = cityInput.value;
  const anyLocation = cityInput.options[0].cloneNode(true);
  cityInput.replaceChildren(anyLocation);
  for (const city of cities) {
    const option = document.createElement("option");
    option.value = city;
    option.textContent = city;
    cityInput.append(option);
  }
  cityInput.value = selectedCity;
}).catch(() => {
  // The HTML contains the current dataset's cities as a fallback.
});
loadJobs();
