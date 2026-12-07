export function getHomeFeaturedItems(items, { getSpace, getKey, limit = 5 } = {}) {
  if (!Array.isArray(items) || !Number.isInteger(limit) || limit <= 0) return [];
  const eligible = items.filter((item) => {
    if (!item || !String(item.titre_original || "").trim()) return false;
    if (item.date_anomalie === true || item.date_statut === "future_a_verifier") return false;
    if (["archive", "a_verifier"].includes(item.statut_validation)) return false;
    return true;
  });
  const recentItems = [...eligible].sort((a, b) => {
    const summaryDifference = Number(Boolean(String(b.resume_fr || b.resume || "").trim()))
      - Number(Boolean(String(a.resume_fr || a.resume || "").trim()));
    if (summaryDifference) return summaryDifference;
    return String(b.date_publication || "").localeCompare(String(a.date_publication || ""));
  });
  const selected = [];
  const selectedKeys = new Set();
  const selectedSpaces = new Set();
  const keyOf = (item) => getKey?.(item) ?? item;
  for (const item of recentItems) {
    const space = getSpace?.(item);
    const key = keyOf(item);
    if (!space || selectedSpaces.has(space) || selectedKeys.has(key)) continue;
    selected.push(item);
    selectedSpaces.add(space);
    selectedKeys.add(key);
    if (selected.length >= limit) return selected;
  }
  for (const item of recentItems) {
    const key = keyOf(item);
    if (selectedKeys.has(key)) continue;
    selected.push(item);
    selectedKeys.add(key);
    if (selected.length >= limit) break;
  }
  return selected;
}

export function getEditorialSummary(item, language = "fr") {
  const french = String(item?.resume_fr || "").trim();
  const original = String(item?.resume || "").trim();
  const isEnglish = String(item?.langue_originale || "").toLowerCase().startsWith("en");
  const arabic = String(item?.resume_ar || "").trim();
  if (language === "ar") {
    return {
      text: arabic || original,
      status: arabic ? "translated" : original ? (isEnglish ? "original-en" : "original") : "missing",
    };
  }
  if (isEnglish && french) return { text: french, status: "translated" };
  if (original) return { text: original, status: isEnglish ? "original-en" : "original" };
  return { text: "", status: "missing" };
}
