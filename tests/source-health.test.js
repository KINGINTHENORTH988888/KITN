import test from "node:test";
import assert from "node:assert/strict";
import {
  getEffectiveSourceStatus,
  getSourceHealthFreshness,
  isSourceHealthStale,
  reconcileSourceHealth,
  SOURCE_HEALTH_STALE_AFTER_MS
} from "../src/source-health.js";

test("source health report is fresh at the 24-hour boundary", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  const updatedAt = new Date(now - SOURCE_HEALTH_STALE_AFTER_MS).toISOString();
  assert.equal(isSourceHealthStale(updatedAt, now), false);
});

test("source health report becomes stale after 24 hours", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  const updatedAt = new Date(now - SOURCE_HEALTH_STALE_AFTER_MS - 1).toISOString();
  assert.equal(isSourceHealthStale(updatedAt, now), true);
});

test("invalid and future source report timestamps are not marked stale", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  assert.equal(isSourceHealthStale("not-a-date", now), false);
  assert.equal(isSourceHealthStale(new Date(now + 60_000).toISOString(), now), false);
});

test("missing or invalid timestamps have unknown freshness", () => {
  assert.equal(getSourceHealthFreshness(undefined, Date.parse("2026-11-28T12:00:00Z")), "unknown");
  assert.equal(getSourceHealthFreshness("not-a-date", Date.parse("2026-11-28T12:00:00Z")), "unknown");
});

test("a timestamp too far in the future has unknown freshness", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  assert.equal(getSourceHealthFreshness(new Date(now + 6 * 60 * 1000).toISOString(), now), "unknown");
  assert.equal(getSourceHealthFreshness(new Date(now + 4 * 60 * 1000).toISOString(), now), "fresh");
});

test("configured active sources missing from the report remain visible as unverified", () => {
  const configured = [
    { id: "source_ok", name: "Source OK", enabled: true },
    { id: "source_missing", name: "Source absente", enabled: true },
    { id: "source_disabled", name: "Source inactive", enabled: false }
  ];
  const report = [{ source_id: "source_ok", source_name: "Source OK", status: "ok", fetched: 12, accepted: 8 }];
  const rows = reconcileSourceHealth(configured, report);

  assert.equal(rows.length, 2);
  assert.equal(rows[0].status, "ok");
  assert.equal(rows[0].reported, true);
  assert.equal(rows[1].source_id, "source_missing");
  assert.equal(rows[1].status, "unknown");
  assert.equal(rows[1].reported, false);
  assert.equal(rows[1].fetched, 0);
});

test("reported failures and warnings are preserved when reconciling", () => {
  const configured = [
    { id: "failed", name: "Source en erreur", enabled: true },
    { id: "partial", name: "Source partielle", enabled: true }
  ];
  const report = [
    { source_id: "failed", status: "error", error: "HTTP 429", fetched: 0, accepted: 0 },
    { source_id: "partial", status: "warning", message: "Données partielles", fetched: 4, accepted: 2 }
  ];
  const rows = reconcileSourceHealth(configured, report);

  assert.deepEqual(rows.map((row) => row.status), ["error", "warning"]);
  assert.equal(rows[0].error, "HTTP 429");
  assert.equal(rows[1].error, "Données partielles");
});

test("stale or unknown reports cannot present previously healthy sources as operational", () => {
  assert.equal(getEffectiveSourceStatus("ok", "stale"), "unknown");
  assert.equal(getEffectiveSourceStatus("ok", "unknown"), "unknown");
  assert.equal(getEffectiveSourceStatus("ok", "fresh"), "ok");
});

test("observed source failures and warnings remain visible even when the report is stale", () => {
  assert.equal(getEffectiveSourceStatus("error", "stale"), "error");
  assert.equal(getEffectiveSourceStatus("warning", "unknown"), "warning");
});


test("invalid, negative and non-finite source counters are normalized to zero", () => {
  const rows = reconcileSourceHealth(
    [{ id: "bad_counts", name: "Compteurs invalides", enabled: true }],
    [{ source_id: "bad_counts", status: "ok", fetched: "not-a-number", accepted: -4 }],
  );
  assert.equal(rows[0].fetched, 0);
  assert.equal(rows[0].accepted, 0);
});

test("boolean, empty and non-numeric source counters are never coerced into counts", () => {
  const rows = reconcileSourceHealth(
    [{ id: "bad_counts", name: "Compteurs invalides", enabled: true }],
    [{
      source_id: "bad_counts",
      status: "ok",
      fetched: true,
      accepted: "   ",
    }],
  );
  assert.equal(rows[0].fetched, 0);
  assert.equal(rows[0].accepted, 0);
});

test("fractional source counters are rejected because fetched and accepted values are counts", () => {
  const rows = reconcileSourceHealth(
    [{ id: "fractional", name: "Compteurs fractionnaires", enabled: true }],
    [{ source_id: "fractional", status: "ok", fetched: 2.5, accepted: "3.25" }],
  );
  assert.equal(rows[0].fetched, 0);
  assert.equal(rows[0].accepted, 0);
});

test("numeric source counters are normalized without losing valid values", () => {
  const rows = reconcileSourceHealth(
    [{ id: "valid_counts", name: "Compteurs valides", enabled: true }],
    [{ source_id: "valid_counts", status: "ok", fetched: "12", accepted: 8 }],
  );
  assert.equal(rows[0].fetched, 12);
  assert.equal(rows[0].accepted, 8);
});


test("invalid ISO calendar dates and malformed timestamp types have unknown freshness", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  assert.equal(getSourceHealthFreshness("2026-02-31T10:00:00Z", now), "unknown");
  assert.equal(getSourceHealthFreshness("2026-13-01T10:00:00Z", now), "unknown");
  assert.equal(getSourceHealthFreshness("2026-11-28T25:00:00Z", now), "unknown");
  assert.equal(getSourceHealthFreshness(1795867200, now), "unknown");
  assert.equal(getSourceHealthFreshness("2026-11-28T11:00:00+01:00", now), "fresh");
});

test("blank preferred identifiers fall back to valid secondary source IDs", () => {
  const rows = reconcileSourceHealth(
    [{ id: "   ", source_id: "source_fallback", name: "Source de repli", enabled: true }],
    [{ source_id: "  ", id: "source_fallback", status: "ok", fetched: 4, accepted: 3 }],
  );
  assert.equal(rows.length, 1);
  assert.equal(rows[0].source_id, "source_fallback");
  assert.equal(rows[0].status, "ok");
  assert.equal(rows[0].fetched, 4);
  assert.equal(rows[0].accepted, 3);
});


test("date-only and timezone-naive source report timestamps are unknown", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  assert.equal(getSourceHealthFreshness("2026-11-28", now), "unknown");
  assert.equal(getSourceHealthFreshness("2026-11-28T10:00:00", now), "unknown");
});

test("source report timestamps reject invalid timezone offsets", () => {
  const now = Date.parse("2026-11-28T12:00:00Z");
  assert.equal(getSourceHealthFreshness("2026-11-28T10:00:00+25:00", now), "unknown");
  assert.equal(getSourceHealthFreshness("2026-11-28T10:00:00+14:30", now), "unknown");
});


test("duplicate health report rows are marked ambiguous instead of silently using the last row", () => {
  const rows = reconcileSourceHealth(
    [{ id: "duplicated", name: "Source dupliquée", enabled: true }],
    [
      { source_id: "duplicated", status: "ok", fetched: 10, accepted: 8 },
      { source_id: "duplicated", status: "error", error: "HTTP 500", fetched: 2, accepted: 0 }
    ],
  );
  assert.equal(rows.length, 1);
  assert.equal(rows[0].status, "unknown");
  assert.equal(rows[0].stage, "rapport_ambigu");
  assert.equal(rows[0].reported, true);
  assert.equal(rows[0].duplicate_report_rows, 2);
  assert.equal(rows[0].fetched, 0);
  assert.match(rows[0].error, /même identifiant/);
});

test("malformed report rows do not create false duplicate identifiers", () => {
  const rows = reconcileSourceHealth(
    [{ id: "valid", name: "Source valide", enabled: true }],
    [null, [], "invalid", { source_id: "valid", status: "ok", fetched: 3, accepted: 2 }],
  );
  assert.equal(rows[0].status, "ok");
  assert.equal(rows[0].fetched, 3);
});
