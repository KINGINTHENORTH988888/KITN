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


test("flat public recruitment records are reported as unclassified, never as strong matches", async () => {
  const { getCompetitionPublicationState } = await import("../src/competition.js");
  const records = [
    { source_id: "emploi_public_maroc", type_document: "concours", titre_original: "Administrateur 2ème grade" },
    { source_id: "emploi_public_maroc", type_document: "concours", concours: { matching: { status: "correspondance_forte" } } },
    { source_id: "other_source", type_document: "concours" },
  ];
  const state = getCompetitionPublicationState(records);
  assert.equal(state.officialNotices.length, 2);
  assert.equal(state.qualifiedNotices.length, 1);
  assert.equal(state.unclassifiedNotices.length, 1);
  assert.equal(isPubliclyVisibleCompetition(records[0]), false);
});

test("missing competition qualification data is not counted as an out-of-profile result", async () => {
  const { getCompetitionPublicationState } = await import("../src/competition.js");
  const state = getCompetitionPublicationState([
    { source_id: "emploi_public_maroc", type_document: "concours" },
    { source_id: "emploi_public_maroc", type_document: "concours", concours: { matching: { status: "hors_profil" } } },
  ]);
  assert.equal(state.unclassifiedNotices.length, 1);
  assert.equal(state.qualifiedNotices.length, 0);
});


test("official recruitment notices with missing matching data remain visible as review items", async () => {
  const { getCompetitionDisplayNotices } = await import("../src/competition.js");
  const records = [
    {
      id: "notice-flat",
      source_id: "emploi_public_maroc",
      type_document: "concours",
      titre_original: "Administrateur 2ème grade - echelle 11",
      url_publication: "https://www.emploi-public.ma/fr/concours/details/example",
      pdf_direct: "https://www.emploi-public.ma/fr/concours/download/example"
    },
    {
      id: "notice-strong",
      source_id: "emploi_public_maroc",
      type_document: "concours",
      concours: { matching: { status: "correspondance_forte", categories: ["administrateur_echelle_11"] } }
    }
  ];
  const display = getCompetitionDisplayNotices(records);
  assert.equal(display.length, 2);
  assert.equal(display[0].concours.matching.status, "a_verifier");
  assert.deepEqual(display[0].concours.matching.categories, []);
  assert.match(display[0].concours.detail_url, /emploi-public\.ma/);
  assert.match(display[0].concours.document_url, /emploi-public\.ma/);
  assert.equal(display[1].concours.matching.status, "correspondance_forte");
});


test("unknown matching states are downgraded to review and counted transparently", async () => {
  const { getCompetitionPublicationState, getCompetitionDisplayNotices } = await import("../src/competition.js");
  const records = [
    { source_id: "emploi_public_maroc", type_document: "concours", concours: { matching: { status: "eligible" } } },
    { source_id: "emploi_public_maroc", type_document: "concours", concours: { matching: { status: "a_verifier" } } },
  ];
  const state = getCompetitionPublicationState(records);
  const display = getCompetitionDisplayNotices(records);
  assert.equal(state.unclassifiedNotices.length, 1);
  assert.equal(state.reviewNotices.length, 2);
  assert.equal(display[0].concours.matching.status, "a_verifier");
  assert.equal(state.qualifiedNotices.length, 0);
});


test("verified health-ministry administrator notice keeps official facts and review-only matching", async () => {
  const { readFile } = await import("node:fs/promises");
  const { fileURLToPath } = await import("node:url");
  const { dirname, resolve } = await import("node:path");
  const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
  const index = JSON.parse(await readFile(resolve(root, "data/index/search-index.json"), "utf8"));
  const notice = index.items.find((item) => item.id === "kitn_60847e783da0d52c");
  assert.ok(notice, "the official notice must remain in the published index");
  assert.equal(notice.concours.administration, "Ministère de la Santé et de la Protection sociale");
  assert.equal(notice.concours.posts, 100);
  assert.equal(notice.concours.deadline_date, "2026-12-31");
  assert.equal(notice.concours.exam_date, "17 janvier 2027");
  assert.equal(notice.concours.code, "C 44901/26");
  assert.equal(notice.concours.diploma_source, "pdf_officiel");
  assert.equal(notice.concours.matching.status, "a_verifier");
  assert.equal(notice.concours.matching.eligibility_certified, false);
  assert.ok(notice.concours.document_url.startsWith("https://www.emploi-public.ma/"));
});


test("agriculture administrator notice surfaces the exact marketing specialty without certifying eligibility", async () => {
  const { readFile } = await import("node:fs/promises");
  const { fileURLToPath } = await import("node:url");
  const { dirname, resolve } = await import("node:path");
  const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
  const index = JSON.parse(await readFile(resolve(root, "data/index/search-index.json"), "utf8"));
  const notice = index.items.find((item) => item.url_publication === "https://www.emploi-public.ma/fr/concours/details/a1c6e668-6fb2-470a-818c-6d6b8d5f574d");
  assert.ok(notice);
  assert.equal(notice.concours.posts, 38);
  assert.equal(notice.concours.deadline_date, "2026-12-15");
  assert.equal(notice.concours.code, "C 44904/26");
  assert.match(notice.concours.specialty, /Marketing stratégique/);
  assert.equal(notice.concours.matching.status, "a_verifier");
  assert.equal(notice.concours.matching.eligibility_certified, false);
  assert.ok(notice.concours.document_url.startsWith("https://www.emploi-public.ma/"));
});
