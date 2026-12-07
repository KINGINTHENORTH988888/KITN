import test from "node:test";
import assert from "node:assert/strict";
import { getHomeFeaturedItems, getEditorialSummary } from "../src/home-discovery.js";

const item = (id, space, date, extra = {}) => ({ id, space, date_publication: date, titre_original: id, ...extra });

test("selects the most recent readable item from each available KITN space", () => {
  const items = [
    item("v1", "veille", "2026-11-20", { resume: "Résumé" }),
    item("s1", "science", "2026-11-18", { resume: "Résumé" }),
    item("v2", "veille", "2026-11-25", { resume: "Résumé" }),
    item("c1", "chiffres", "2026-11-24", { resume: "Résumé" }),
    item("b1", "bibliotheque", "2026-11-22", { resume: "Résumé" }),
    item("a1", "academy", "2026-11-21", { resume: "Résumé" })
  ];
  const result = getHomeFeaturedItems(items, { getSpace: (x) => x.space, getKey: (x) => x.id });
  assert.deepEqual(result.map((x) => x.id), ["v2", "c1", "b1", "a1", "s1"]);
});

test("prefers a readable notice over a newer empty record in the same space", () => {
  const items = [
    item("new-empty", "science", "2026-11-25"),
    item("older-readable", "science", "2026-11-20", { resume: "Résumé disponible" })
  ];
  const result = getHomeFeaturedItems(items, { getSpace: (x) => x.space, getKey: (x) => x.id, limit: 1 });
  assert.deepEqual(result.map((x) => x.id), ["older-readable"]);
});

test("excludes future, archived, unverified and untitled notices from the homepage", () => {
  const items = [
    item("future", "veille", "2027-01-01", { date_anomalie: true }),
    item("archived", "science", "2026-11-20", { statut_validation: "archive" }),
    item("review", "bibliotheque", "2026-11-20", { statut_validation: "a_verifier" }),
    { id: "untitled", space: "chiffres", date_publication: "2026-11-20" },
    item("valid", "veille", "2026-11-19", { resume: "Résumé" })
  ];
  const result = getHomeFeaturedItems(items, { getSpace: (x) => x.space, getKey: (x) => x.id });
  assert.deepEqual(result.map((x) => x.id), ["valid"]);
});

test("fills remaining homepage slots without repeating an item or space", () => {
  const items = [
    item("v1", "veille", "2026-11-25"),
    item("v2", "veille", "2026-11-24"),
    item("s1", "science", "2026-11-23")
  ];
  const result = getHomeFeaturedItems(items, { getSpace: (x) => x.space, getKey: (x) => x.id, limit: 3 });
  assert.deepEqual(result.map((x) => x.id), ["v1", "s1", "v2"]);
});

test("uses a French abstract only when an approved translation exists", () => {
  assert.deepEqual(getEditorialSummary({ langue_originale: "en", resume: "Original abstract" }), {
    text: "Original abstract", status: "original-en"
  });
  assert.deepEqual(getEditorialSummary({ langue_originale: "en", resume: "Original", resume_fr: "Résumé français" }), {
    text: "Résumé français", status: "translated"
  });
});

test("does not display a French summary as an Arabic translation", () => {
  assert.deepEqual(getEditorialSummary({
    langue_originale: "en",
    resume: "Original English abstract",
    resume_fr: "Résumé français"
  }, "ar"), { text: "Original English abstract", status: "original-en" });
  assert.deepEqual(getEditorialSummary({
    langue_originale: "en",
    resume: "Original English abstract",
    resume_fr: "Résumé français",
    resume_ar: "ملخص عربي"
  }, "ar"), { text: "ملخص عربي", status: "translated" });
});

test("returns an explicit missing-summary state instead of fabricated prose", () => {
  assert.deepEqual(getEditorialSummary({ langue_originale: "en", resume: "" }), { text: "", status: "missing" });
});

test("handles empty input and invalid limits safely", () => {
  assert.deepEqual(getHomeFeaturedItems(null), []);
  assert.deepEqual(getHomeFeaturedItems([item("x", "veille", "2026-11-25")], { limit: 0 }), []);
});
