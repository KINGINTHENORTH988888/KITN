import { safeExternalUrl } from "./url-safety.js";

const TRACKING_QUERY_KEYS = new Set([
  "fbclid", "gclid", "dclid", "msclkid", "mc_cid", "mc_eid", "igshid"
]);

function normalizeDoi(value) {
  const doi = String(value || "").trim()
    .replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, "")
    .replace(/^doi:\s*/i, "");
  return /^10\.\d{4,9}\/\S+$/i.test(doi) ? doi.toLowerCase() : "";
}

function canonicalPublicationUrl(value) {
  const safeUrl = safeExternalUrl(value);
  if (!safeUrl) return "";

  const url = new URL(safeUrl);
  // Preserve case-sensitive paths and meaningful query parameters.
  url.hash = "";
  for (const key of [...url.searchParams.keys()]) {
    if (/^utm_/i.test(key) || TRACKING_QUERY_KEYS.has(key.toLowerCase())) {
      url.searchParams.delete(key);
    }
  }
  url.searchParams.sort();
  return url.toString();
}

export function getLibraryQualitySummary(items, isFutureDate = () => false) {
  const documents = Array.isArray(items) ? items.filter((item) => item && !isFutureDate(item)) : [];
  const isHttpUrl = (value) => Boolean(safeExternalUrl(value));
  const documentIdentity = (item) => {
    const doi = normalizeDoi(item.doi) || normalizeDoi(item.url_publication);
    if (doi) return "doi:" + doi;
    const url = canonicalPublicationUrl(item.url_publication);
    return url ? "url:" + url : "";
  };

  const seenIdentities = new Set();
  let duplicateRecords = 0;
  for (const item of documents) {
    const identity = documentIdentity(item);
    if (!identity) continue;
    if (seenIdentities.has(identity)) duplicateRecords += 1;
    else seenIdentities.add(identity);
  }

  return {
    total: documents.length,
    needsReview: documents.filter((item) =>
      item.statut_validation !== "valide" || item.date_anomalie === true ||
      item.date_statut === "date_future_a_verifier"
    ).length,
    missingDate: documents.filter((item) => !String(item.date_publication || "").trim()).length,
    missingTitle: documents.filter((item) => !String(item.titre_original || "").trim()).length,
    missingSource: documents.filter((item) =>
      ![item.source_id, item.source_nom, item.source_name].some((value) =>
        (typeof value === "string" || (typeof value === "number" && Number.isFinite(value)))
        && String(value).trim().length > 0
      )
    ).length,
    duplicateRecords,
    withSourceLink: documents.filter((item) =>
      isHttpUrl(item.url_publication) || Boolean(normalizeDoi(item.doi))
    ).length,
    withPdf: documents.filter((item) => isHttpUrl(item.pdf_direct)).length,
    withAbstract: documents.filter((item) => String(item.resume || "").trim()).length
  };
}
