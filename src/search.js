export function normalizeSearchText(value) {
  return String(value ?? "")
    .normalize("NFD")
    .replaceAll(/[\u0640]/gu, "")
    .replaceAll(/\p{M}+/gu, "")
    .toLocaleLowerCase()
    .replaceAll(/[^\p{L}\p{N}\s]+/gu, " ")
    .replaceAll(/\s+/g, " ")
    .trim();
}

export function matchesSearchQuery(text, query) {
  const normalizedQuery = normalizeSearchText(query);
  if (!normalizedQuery) return true;
  const normalizedText = normalizeSearchText(text);
  return normalizedQuery.split(" ").every((term) => normalizedText.includes(term));
}


export function getSearchResultWindow(items, limit = 12) {
  const safeItems = Array.isArray(items) ? items : [];
  const safeLimit = Number.isInteger(limit) && limit > 0 ? limit : 12;
  return {
    items: safeItems.slice(0, safeLimit),
    total: safeItems.length
  };
}
