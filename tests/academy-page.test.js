import test from "node:test";
import assert from "node:assert/strict";
import { renderAcademyPage } from "../src/academy-page.js";

test("Academy renders the four manually curated learning areas in French", () => {
  const html = renderAcademyPage("fr");
  for (const label of ["Concours", "Cours & fiches", "QCM interactifs", "Examens blancs"]) {
    assert.ok(html.includes(label), label);
  }
  assert.ok(html.includes("alimenté progressivement"));
  assert.ok(html.includes("officiels"));
});

test("Academy renders a complete Arabic interface", () => {
  const html = renderAcademyPage("ar");
  assert.ok(html.includes("المباريات"));
  assert.ok(html.includes("الدروس والملخصات"));
  assert.ok(html.includes("اختبارات تفاعلية"));
  assert.ok(html.includes("امتحانات تجريبية"));
});

test("Academy no longer hardcodes DGSN or IRAT preparation tracks", () => {
  const html = renderAcademyPage("fr") + renderAcademyPage("ar");
  assert.doesNotMatch(html, /DGSN|IRAT/);
});
