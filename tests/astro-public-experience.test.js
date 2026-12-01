import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const read = (path) => readFile(new URL(path, import.meta.url), "utf8");

const [home, watch, research, regional, search, layout] = await Promise.all([
  read("../web/src/pages/index.astro"),
  read("../web/src/pages/veille.astro"),
  read("../web/src/pages/etudes-recherche.astro"),
  read("../web/src/pages/maroc-en-chiffres.astro"),
  read("../web/src/pages/recherche.astro"),
  read("../web/src/layouts/BaseLayout.astro")
]);

test("public homepage keeps content metrics and removes internal collection telemetry", () => {
  assert.match(home, /publicItems\.length/);
  assert.match(home, /Accédez directement aux cinq espaces de contenu/);
  for (const path of ["/veille", "/bibliotheque", "/etudes-recherche", "/maroc-en-chiffres", "/concours-opportunites"]) {
    assert.ok(home.includes(`href="${path}"`), `missing homepage route: ${path}`);
  }
  assert.doesNotMatch(home, /loadSourcesHealth|sourcesCount|operationalCount|updatedFormatted|statSources|statUpdated/);
});

test("public watch page does not expose internal source collection diagnostics", () => {
  assert.match(watch, /id="results-counter"/);
  assert.match(watch, /filters-panel/);
  assert.doesNotMatch(watch, /loadSourcesHealth|health-panel|source-health-title|health-source-list|totalFetched|operationalCount/);
});

test("research space explains the absence of Arabic records and localizes document types", () => {
  assert.match(research, /arabicCount === 0/);
  assert.match(research, /لا تتوفر حالياً سجلات موثقة باللغة العربية/);
  assert.match(research, /data-ar=\{DOC_TYPE_LABELS/);
  assert.match(research, /data-content-lang=\{item\.langue_originale\}/);
});

test("regional statistics dashboard reports only regional series and localizes quality metadata", () => {
  assert.match(regional, /item\.geography_level === 'region'/);
  assert.match(regional, /<strong>\{regionalSeries\.length\}<\/strong>/);
  assert.match(regional, /Significativité moyenne/);
  assert.match(regional, /دلالة إحصائية متوسطة/);
  assert.match(regional, /data-ar=\{item\.unit_ar \|\| item\.unit_fr\}/);
  assert.doesNotMatch(regional, /<strong>\{dataset\.series_count\}<\/strong>/);
});

test("global document search exposes safe, bilingual filters and verified public records", () => {
  assert.match(layout, /href="\/recherche"/);
  assert.match(search, /fetch\\('\/data\/index\/search-index\\.json'/);
  assert.match(search, /isPubliclyVisibleItem/);
  for (const id of ["global-query", "search-pole", "search-type", "search-language", "search-year", "search-sort"]) {
    assert.ok(search.includes(`id="${id}"`), `missing search control: ${id}`);
  }
  assert.match(search, /encodeURIComponent\(item\.id\)/);
  assert.match(search, /textContent = item\.titre_original/);
  assert.doesNotMatch(search, /innerHTML/);
});
