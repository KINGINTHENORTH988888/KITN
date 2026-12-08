export function getLocalizedSummary(item, language = "fr") {
  if (!item || typeof item !== "object") return "";

  const candidates = language === "ar"
    ? [item.resume_ar, item.resume_fr, item.resume]
    : [item.resume_fr, item.resume];

  for (const candidate of candidates) {
    if (typeof candidate === "string" && candidate.trim()) {
      return candidate.trim();
    }
  }

  return "";
}
