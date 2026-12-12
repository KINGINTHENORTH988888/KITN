import { renderVeilleSection } from "./veilleModule.js";

const FAVORITES_STORAGE_KEY = "kitn_veille_favorites_v1";
const WORKFLOW_STORAGE_KEY = "kitn_veille_workflow_v1";

function loadJsonStorage(key, fallback) {
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    return parsed ?? fallback;
  } catch {
    return fallback;
  }
}

function saveJsonStorage(key, value) {
  try {
    window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Ignore storage quota or private mode errors
  }
}

async function fetchVeillePayload() {
  const candidates = [
    "/public/data/index/search-index.json",
    "/data/index/search-index.json",
    "./public/data/index/search-index.json",
    "./data/index/search-index.json",
  ];
  for (const url of candidates) {
    try {
      const resp = await fetch(url, { cache: "no-store" });
      if (resp.ok) {
        const data = await resp.json();
        if (data && Array.isArray(data.items)) {
          return data;
        }
      }
    } catch {
      // Try next candidate path
    }
  }
  return { generated_at: "", active_sources: 0, items: [] };
}

function resolveContainer(selector = "#veille-root") {
  const existing = document.querySelector(selector);
  if (existing) return existing;
  const fallback = document.createElement("div");
  fallback.id = selector.replace(/^#/, "");
  (document.querySelector("main") || document.body).appendChild(fallback);
  return fallback;
}

export async function initVeillePage(selector = "#veille-root") {
  const container = resolveContainer(selector);
  const payload = await fetchVeillePayload();
  const savedFavorites = loadJsonStorage(FAVORITES_STORAGE_KEY, []);
  const savedWorkflow = loadJsonStorage(WORKFLOW_STORAGE_KEY, {});

  const hydratedItems = (Array.isArray(payload.items) ? payload.items : []).map((item) => {
    const patch = item && item.id && savedWorkflow[item.id] ? savedWorkflow[item.id] : null;
    return patch ? { ...item, ...patch } : item;
  });

  renderVeilleSection(
    container,
    { ...payload, items: hydratedItems },
    {
      favoriteIds: Array.isArray(savedFavorites) ? savedFavorites : [],
      onFavoritesChange: (nextFavorites) => {
        saveJsonStorage(FAVORITES_STORAGE_KEY, nextFavorites);
      },
      onStatusChange: (updatedItem) => {
        if (!updatedItem || !updatedItem.id) return;
        const nextWorkflow = { ...savedWorkflow };
        nextWorkflow[updatedItem.id] = {
          statut_workflow: updatedItem.statut_workflow,
          statut_validation: updatedItem.statut_validation,
          ecarte: Boolean(updatedItem.ecarte),
          historique_verification: updatedItem.historique_verification || [],
        };
        saveJsonStorage(WORKFLOW_STORAGE_KEY, nextWorkflow);
      },
    }
  );
}

if (typeof document !== "undefined") {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      initVeillePage();
    });
  } else {
    initVeillePage();
  }
}
