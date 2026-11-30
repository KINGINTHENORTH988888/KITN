import test from "node:test";
import assert from "node:assert/strict";

import { getCompetitionDeadlineStatus, isPubliclyVisibleCompetition } from "../src/competition.js";

const referenceDate = new Date("2026-11-29T12:00:00.000Z");

test("ISO deadline is open on the final day in Morocco", () => {
  assert.equal(getCompetitionDeadlineStatus("2026-11-29", referenceDate), "open");
});

test("ISO deadline from a previous day is expired", () => {
  assert.equal(getCompetitionDeadlineStatus("2026-11-28", referenceDate), "expired");
});

test("French day-month-year deadline is parsed", () => {
  assert.equal(getCompetitionDeadlineStatus("30/11/2026", referenceDate), "open");
});

test("impossible calendar dates are unknown", () => {
  assert.equal(getCompetitionDeadlineStatus("31/02/2026", referenceDate), "unknown");
  assert.equal(getCompetitionDeadlineStatus("2026-13-01", referenceDate), "unknown");
});

test("missing and unsupported deadline formats are unknown", () => {
  assert.equal(getCompetitionDeadlineStatus("", referenceDate), "unknown");
  assert.equal(getCompetitionDeadlineStatus("fin décembre 2026", referenceDate), "unknown");
});

test("reference date uses the Morocco calendar day rather than UTC day", () => {
  const nearMidnightUtc = new Date("2026-11-29T23:30:00.000Z");
  assert.equal(getCompetitionDeadlineStatus("2026-11-30", nearMidnightUtc), "open");
  assert.equal(getCompetitionDeadlineStatus("2026-11-29", nearMidnightUtc), "expired");
});

test("only strong matches from the official Emploi Public source are publicly visible", () => {
  assert.equal(isPubliclyVisibleCompetition({
    source_id: "emploi_public_maroc",
    concours: { matching: { status: "correspondance_forte" } },
  }), true);
});

test("ambiguous, out-of-profile and non-official recruitment notices stay private", () => {
  assert.equal(isPubliclyVisibleCompetition({
    source_id: "emploi_public_maroc",
    concours: { matching: { status: "a_verifier" } },
  }), false);
  assert.equal(isPubliclyVisibleCompetition({
    source_id: "emploi_public_maroc",
    concours: { matching: { status: "hors_profil" } },
  }), false);
  assert.equal(isPubliclyVisibleCompetition({
    source_id: "other_source",
    concours: { matching: { status: "correspondance_forte" } },
  }), false);
  assert.equal(isPubliclyVisibleCompetition(null), false);
});
