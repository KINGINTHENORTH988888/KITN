import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const [main, styles] = await Promise.all([
  readFile(new URL("../src/main.js", import.meta.url), "utf8"),
  readFile(new URL("../src/style.css", import.meta.url), "utf8")
]);

test("active Vite homepage provides global search across KITN with live filters", () => {
  for (const marker of [
    'id="home-search-form"',
    'id="search-input"',
    'id="home-search-results"',
    'id="results-grid"',
    'id="index-count"',
    'id="date-from-input"',
    'id="date-to-input"',
    'id="pole-select"',
    'id="type-select"',\n    'id="source-select',
    'id="lang-doc-select"',
    'id="sort-select"',
    'data-home-search-link'
  ]) {
    assert.ok(main.includes(marker), `missing active Vite search feature: ${marker}`);
  }
  assert.match(main, /homeSearchResults\.hidden = !searchQuery\.trim\(\)/);
  assert.match(main, /matchesSpace\(item, activeSpace\)/);
});

test("active Vite global search is responsive and hides empty results until queried", () => {
  assert.match(styles, /\.hero-search-form/);
  assert.match(styles, /\.home-search-results\[hidden\]/);
  assert.match(styles, /@media\(max-width:620px\)/);
});
