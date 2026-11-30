/**
 * Hide records whose publication date is explicitly anomalous or lies in the
 * future. Shared by every public Astro content surface.
 */
export function isPubliclyVisibleItem(item, referenceDate) {
  if (item?.date_anomalie || item?.date_statut === "date_future_a_verifier") return false;

  const rawDate = String(item?.date_publication || "").trim();
  const match = rawDate.match(/^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?/);
  if (!match) return true;

  const [, year, month, day] = match;
  const numericYear = Number(year);
  const numericMonth = month ? Number(month) : 1;
  const numericDay = day ? Number(day) : 1;
  const parsed = new Date(Date.UTC(numericYear, numericMonth - 1, numericDay));
  if (
    !Number.isInteger(numericYear)
    || numericYear < 1
    || parsed.getUTCFullYear() !== numericYear
    || parsed.getUTCMonth() !== numericMonth - 1
    || parsed.getUTCDate() !== numericDay
  ) return true;

  const today = (typeof referenceDate === 'string' ? referenceDate : null) || new Intl.DateTimeFormat("en-CA", {
    timeZone: "Africa/Casablanca",
    year: "numeric",
    month: "2-digit",
    day: "2-digit"
  }).format(new Date());

  const precision = day ? 10 : month ? 7 : 4;
  return rawDate.slice(0, precision) <= today.slice(0, precision);
}
