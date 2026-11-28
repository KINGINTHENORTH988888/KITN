export function getFavoriteStorageKey(id) {
  const normalizedId = String(id ?? "").trim().toLowerCase();
  return normalizedId ? `id:${normalizedId}` : "";
}

export function hasFavorite(favorites, id) {
  if (!Array.isArray(favorites)) return false;
  const legacyId = String(id ?? "");
  const key = getFavoriteStorageKey(id);
  return Boolean(key && favorites.includes(key)) || Boolean(legacyId && favorites.includes(legacyId));
}

export function removeFavorite(favorites, id) {
  const safeFavorites = Array.isArray(favorites) ? favorites : [];
  const legacyId = String(id ?? "");
  const key = getFavoriteStorageKey(id);
  return safeFavorites.filter((entry) => entry !== key && entry !== legacyId);
}
