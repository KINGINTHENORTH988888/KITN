/**
 * Only strong matches from the official Emploi Public source are public.
 * Ambiguous and out-of-profile notices stay in the internal index.
 */
export function isPubliclyVisibleCompetition(item) {
  return item?.source_id === "emploi_public_maroc"
    && item?.concours?.matching?.status === "correspondance_forte";
}

export function getCompetitionDeadlineStatus(rawValue, referenceDate = new Date()) {
  const raw = String(rawValue || "").trim();
  if (!raw) return "unknown";

  let match = raw.match(/^(\d{4})-(\d{2})-(\d{2})(?:$|T)/);
  let year;
  let month;
  let day;

  if (match) {
    year = Number(match[1]);
    month = Number(match[2]);
    day = Number(match[3]);
  } else {
    match = raw.match(/^(\d{1,2})[\/. -](\d{1,2})[\/. -](\d{4})$/);
    if (!match) return "unknown";
    day = Number(match[1]);
    month = Number(match[2]);
    year = Number(match[3]);
  }

  const parsed = new Date(Date.UTC(year, month - 1, day));
  if (
    parsed.getUTCFullYear() !== year
    || parsed.getUTCMonth() !== month - 1
    || parsed.getUTCDate() !== day
  ) {
    return "unknown";
  }

  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Africa/Casablanca",
    year: "numeric",
    month: "2-digit",
    day: "2-digit"
  }).formatToParts(referenceDate);
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));
  const today = `${values.year}-${values.month}-${values.day}`;
  const deadline = `${String(year).padStart(4, "0")}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;

  return deadline >= today ? "open" : "expired";
}


/**
 * Summarize the public recruitment data contract without promoting unqualified
 * notices. A record without the nested extraction/matching payload is not a
 * negative match: it is an unavailable qualification result.
 */
export function getCompetitionPublicationState(items) {
  const officialNotices = Array.isArray(items)
    ? items.filter((item) => item?.source_id === "emploi_public_maroc" && item?.type_document === "concours")
    : [];
  const qualifiedNotices = officialNotices.filter(isPubliclyVisibleCompetition);
  const allowedStatuses = new Set(["correspondance_forte", "hors_profil", "a_verifier"]);
  const unclassifiedNotices = officialNotices.filter((item) =>
    !item?.concours || !item.concours.matching || !allowedStatuses.has(item.concours.matching.status)
  );
  const reviewNotices = officialNotices.filter((item) =>
    unclassifiedNotices.includes(item) || item?.concours?.matching?.status === "a_verifier"
  );
  return { officialNotices, qualifiedNotices, unclassifiedNotices, reviewNotices };
}


/**
 * Prepare official Emploi Public notices for safe public display.
 * Missing extraction/matching metadata becomes an explicit review state; it
 * must never be interpreted as a strong match or silently discarded.
 */
export function getCompetitionDisplayNotices(items) {
  const { officialNotices } = getCompetitionPublicationState(items);
  return officialNotices.map((item) => {
    const rawCompetition = item?.concours && typeof item.concours === "object"
      ? item.concours
      : {};
    const rawMatching = rawCompetition.matching && typeof rawCompetition.matching === "object"
      ? rawCompetition.matching
      : {};
    const matching = ["correspondance_forte", "hors_profil", "a_verifier"].includes(rawMatching.status)
      ? rawMatching
      : { ...rawMatching, status: "a_verifier" };
    return {
      ...item,
      concours: {
        ...rawCompetition,
        matching: {
          categories: [],
          reasons: [],
          ...matching
        },
        detail_url: rawCompetition.detail_url || item?.url_publication || "",
        document_url: rawCompetition.document_url || item?.pdf_direct || ""
      }
    };
  });
}
