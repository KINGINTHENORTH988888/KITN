import test from "node:test";
import assert from "node:assert/strict";
import { getLocalizedSummary } from "../src/localized-summary.js";

test("French interface prefers the French summary over the source-language abstract", () => {
  assert.equal(
    getLocalizedSummary({ resume_fr: "Résumé français", resume: "Original abstract" }, "fr"),
    "Résumé français"
  );
});

test("French interface falls back to the original abstract when no French summary exists", () => {
  assert.equal(
    getLocalizedSummary({ resume_fr: "  ", resume: "Original abstract" }, "fr"),
    "Original abstract"
  );
});

test("Arabic interface prefers an Arabic summary and falls back safely", () => {
  assert.equal(
    getLocalizedSummary({ resume_ar: "ملخص عربي", resume_fr: "Résumé français", resume: "Original" }, "ar"),
    "ملخص عربي"
  );
  assert.equal(
    getLocalizedSummary({ resume_fr: "Résumé français", resume: "Original" }, "ar"),
    "Résumé français"
  );
  assert.equal(
    getLocalizedSummary({ resume: "Original" }, "ar"),
    "Original"
  );
});

test("missing or invalid summaries return an empty string", () => {
  assert.equal(getLocalizedSummary(null, "fr"), "");
  assert.equal(getLocalizedSummary({ resume_fr: " ", resume: "" }, "fr"), "");
});
