import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const page = (name) => readFileSync(new URL(`../web/src/pages/${name}.astro`, import.meta.url), "utf8");

test("Astro inline pages validate collected publication URLs before creating external links", () => {
  for (const name of ["veille", "favoris", "fiche"]) {
    const source = page(name);
    assert.match(source, /function safeExternalUrl\(value\)/, name);
    assert.match(source, /!\['http:', 'https:'\]\.includes\(url\.protocol\)/, name);
    assert.match(source, /url\.username \|\| url\.password/, name);
    assert.doesNotMatch(source, /href="\$\{escapeHtml\(item\.(?:url_publication|pdf_direct)\)\}"/, name);
  }
});

test("Veille PDF filters count only links that pass the HTTP(S) allowlist", () => {
  const source = page("veille");
  assert.match(source, /access === 'pdf' && !safeExternalUrl\(item\.pdf_direct\)/);
  assert.match(source, /access === 'verified_or_pdf' && !safeExternalUrl\(item\.pdf_direct\)/);
});

test("All external publication and PDF anchors use validated URL variables", () => {
  const watch = page("veille");
  const favorites = page("favoris");
  const fiche = page("fiche");
  assert.match(watch, /sourceUrl\s*\? `<a href="\$\{escapeHtml\(sourceUrl\)\}"/);
  assert.match(watch, /pdfUrl\s*\? `<a href="\$\{escapeHtml\(pdfUrl\)\}"/);
  assert.match(favorites, /sourceUrl\s*\? `<a href="\$\{escapeHtml\(sourceUrl\)\}"/);
  assert.match(fiche, /sourceUrl\s*\? `<a href="\$\{escapeHtml\(sourceUrl\)\}"/);
  assert.match(fiche, /pdfUrl\s*\? `<a href="\$\{escapeHtml\(pdfUrl\)\}"/);
});
