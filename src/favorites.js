export function getFavoriteStorageKey(id) {
  const normalizedId = String(id ?? "").trim().toLowerCase();
  return normalizedId ? `id:${normalizedId}` : "";
}

function normalizeStoredFavorite(entry) {
  if (typeof entry !== "string") return "";
  const value = entry.trim();
  if (!value) return "";
  if (value.toLowerCase().startsWith("id:")) {
    const id = value.slice(3).trim().toLowerCase();
    return id ? `id:${id}` : "";
  }
  // Non-ID keys (DOI, URL and title fallbacks) are already namespaced.
  if (/^(doi|url|title):/i.test(value)) return value;
  // Raw IDs are legacy entries; normalize them to the canonical representation.
  return getFavoriteStorageKey(value);
}

export function normalizeFavoriteEntries(...lists) {
  const normalized = [];
  const seen = new Set();
  for (const list of lists) {
    if (!Array.isArray(list)) continue;
    for (const entry of list) {
      const key = normalizeStoredFavorite(entry);
      if (!key || seen.has(key)) continue;
      seen.add(key);
      normalized.push(key);
    }
  }
  return normalized;
}

export function hasFavorite(favorites, id) {
  if (!Array.isArray(favorites)) return false;
  const key = getFavoriteStorageKey(id);
  if (!key) return false;
  return favorites.some((entry) => normalizeStoredFavorite(entry) === key);
}

export function removeFavorite(favorites, id) {
  const safeFavorites = Array.isArray(favorites) ? favorites : [];
  const key = getFavoriteStorageKey(id);
  if (!key) return [...safeFavorites];
  return safeFavorites.filter((entry) => normalizeStoredFavorite(entry) !== key);
}
