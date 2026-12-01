import test from "node:test";
import assert from "node:assert/strict";
import { isFuturePublication } from "../src/public-visibility.js";

const today = "2026-11-30";

test("excludes explicitly anomalous and future-unverified records", () => {
  assert.equal(isFuturePublication({ date_publication: "2026-10-01", date_anomalie: true }, today), true);
  assert.equal(isFuturePublication({ date_publication: "2026-10-01", date_statut: "date_future_a_verifier" }, today), true);
});

test("compares future dates at day, month and year precision", () => {
  assert.equal(isFuturePublication({ date_publication: "2026-12-01" }, today), true);
  assert.equal(isFuturePublication({ date_publication: "2026-12" }, today), true);
  assert.equal(isFuturePublication({ date_publication: "2027" }, today), true);
  assert.equal(isFuturePublication({ date_publication: "2026-11-30" }, today), false);
  assert.equal(isFuturePublication({ date_publication: "2026-11" }, today), false);
  assert.equal(isFuturePublication({ date_publication: "2026" }, today), false);
});

test("keeps historical and undated records without inventing a date", () => {
  assert.equal(isFuturePublication({ date_publication: "2025-12-31" }, today), false);
  assert.equal(isFuturePublication({ date_publication: null }, today), false);
  assert.equal(isFuturePublication({ date_publication: "date inconnue" }, today), false);
});

test("invalid calendar values do not crash or become future dates", () => {
  assert.equal(isFuturePublication({ date_publication: "2026-13-45" }, today), false);
  assert.equal(isFuturePublication({ date_publication: "2026-02-30" }, today), false);
});

test("is safe as an Array.filter callback", () => {
  const records = [
    { id: "past", date_publication: "2025-01-01" },
    { id: "future", date_publication: "2027" }
  ];
  assert.deepEqual(records.filter((item) => !isFuturePublication(item, today)).map((item) => item.id), ["past"]);
});
