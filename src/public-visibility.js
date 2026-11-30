/**
 * Shared public visibility rule for indexed publications.
 * Dates are compared in the Morocco calendar, at the precision supplied
 * by the source (year, month, or day). Unknown dates remain visible but
 * should never be presented as verified dates.
 */
export function isFuturePublication(item, referenceDate) {
  if (item?.date_anomalie === true || item?.date_statut === "date_future_a_verifier") return true;

  const raw = String(item?.date_publication ?? "").trim();
  const match = raw.match(/^(\\d{4})(?:-(\\d{2})(?:-(\\d{2}))?)?/);
  if (!match) return false;

  const [, yearText, monthText, dayText] = match;
  const year = Number(yearText);
  const month = monthText ? Number(monthText) : 1;
  const day = dayText ? Number(dayText) : 1;
  const parsed = new Date(Date.UTC(year, month - 1, day));

  // Invalid or incomplete source values are not silently reinterpreted.
  if (
    !Number.isInteger(year) || year < 1 ||
    parsed.getUTCFullYear() !== year ||
    parsed.getUTCMonth() !== month - 1 ||
    parsed.getUTCDate() !== day
  ) return false;

  const today = typeof referenceDate === "string" && /^\\d{4}-\\d{2}-\\d{2}$/.test(referenceDate)
    ? referenceDate
    : new Intl.DateTimeFormat("en-CA", {
        timeZone: "Africa/Casablanca",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).format(new Date());

  const precision = dayText ? 10 : monthText ? 7 : 4;
  return raw.slice(0, precision) > today.slice(0, precision);
}
