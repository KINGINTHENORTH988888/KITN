import test from "node:test";
import assert from "node:assert/strict";
import { isPubliclyVisibleItem } from "../web/src/lib/public-visibility.js";

const today = "2026-11-30";

test("public content hides explicitly anomalous and future-unverified dates", () => {
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-10-12", date_anomalie: true }, today), false);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-10-12", date_statut: "date_future_a_verifier" }, today), false);
});

test("public content hides future dates at day, month and year precision", () => {
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-12-01" }, today), false);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-12" }, today), false);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2027" }, today), false);
});

test("public content keeps current and historical observations", () => {
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-11-30" }, today), true);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-11" }, today), true);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026" }, today), true);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2025-12-31" }, today), true);
  assert.equal(isPubliclyVisibleItem({ date_publication: null }, today), true);
});

test("public content handles invalid date strings without crashing", () => {
  assert.equal(isPubliclyVisibleItem({ date_publication: "date inconnue" }, today), true);
  assert.equal(isPubliclyVisibleItem({ date_publication: "2026-13-45" }, today), true);
});

test("visibility predicate is safe when used directly with Array.filter", () => {
  const items = [
    { id: "past", date_publication: "2025-01-01" },
    { id: "future", date_publication: "2027-01-01" }
  ];
  assert.deepEqual(items.filter(isPubliclyVisibleItem).map((item) => item.id), ["past"]);
});
