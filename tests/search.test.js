import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const mainSource = await readFile(new URL("../src/main.js", import.meta.url), "utf8");
import { matchesSearchQuery, normalizeSearchText } from "../src/search.js";

test("French searches ignore accents and punctuation", () => {
  assert.equal(normalizeSearchText("chômage"), normalizeSearchText("chomage"));
  assert.equal(normalizeSearchText("Économie — finances publiques"), "economie finances publiques");
});

test("Arabic searches ignore optional diacritics without losing Arabic letters", () => {
  assert.equal(normalizeSearchText("الْمَغْرِب"), normalizeSearchText("المغرب"));
  assert.equal(normalizeSearchText("البطالة"), "البطالة");
});

test("search normalization collapses whitespace and is case-insensitive", () => {
  assert.equal(normalizeSearchText("  MAROC   EN   CHIFFRES "), "maroc en chiffres");
  assert.equal(normalizeSearchText("Fès"), "fes");
});

test("document search matches accented and unaccented French text", () => {
  const title = "Évolution du chômage et de l'emploi au Maroc";
  assert.equal(matchesSearchQuery(title, "chomage"), true);
  assert.equal(matchesSearchQuery(title, "emploi"), true);
  assert.equal(matchesSearchQuery(title, "inflation"), false);
});

test("document search matches Arabic text with or without diacritics", () => {
  assert.equal(matchesSearchQuery("مؤشرات الْبَطَالَة في المغرب", "البطالة"), true);
});

test("empty search queries match all text", () => {
  assert.equal(matchesSearchQuery("N'importe quel document", "   "), true);
});

test("multi-word searches match regardless of word order", () => {
  const title = "Évolution du chômage et de l'emploi au Maroc";
  assert.equal(matchesSearchQuery(title, "Maroc chomage"), true);
  assert.equal(matchesSearchQuery(title, "emploi évolution"), true);
  assert.equal(matchesSearchQuery(title, "Maroc inflation"), false);
});

test("Arabic search ignores tatweel in words", () => {
  assert.equal(normalizeSearchText("الـمـغـرب"), "المغرب");
  assert.equal(matchesSearchQuery("الـمـغـرب", "المغرب"), true);
});

test("search normalization preserves numeric zero and boolean false", () => {
  assert.equal(normalizeSearchText(0), "0");
  assert.equal(normalizeSearchText(false), "false");
  assert.equal(matchesSearchQuery("0", "0"), true);
});


test("search result windows cap displayed items without undercounting total matches", async () => {
  const { getSearchResultWindow } = await import("../src/search.js");
  const matches = Array.from({ length: 17 }, (_, index) => index + 1);
  const window = getSearchResultWindow(matches, 12);
  assert.equal(window.items.length, 12);
  assert.equal(window.total, 17);
  assert.deepEqual(window.items, matches.slice(0, 12));
});

test("search result windows safely handle invalid inputs and limits", async () => {
  const { getSearchResultWindow } = await import("../src/search.js");
  assert.deepEqual(getSearchResultWindow(null), { items: [], total: 0 });
  assert.deepEqual(getSearchResultWindow([1, 2], 0), { items: [1, 2], total: 2 });
});


test("transversal search is rendered on the homepage with a live results target", () => {
  const start = mainSource.indexOf("function renderGlobalSearchOverview()");
  const end = mainSource.indexOf("\nfunction renderWatchDashboard()", start);
  assert.ok(start >= 0 && end > start, "global search renderer must exist");
  const overview = mainSource.slice(start, end);
  assert.ok(overview.includes('id="search-input"'));
  assert.ok(overview.includes('id="index-count"'));
  assert.ok(overview.includes('id="results-grid"'));
  assert.ok(mainSource.includes('\${renderSectionSafely("global-search", renderGlobalSearchOverview)}'));
  assert.equal(mainSource.includes('activeSpace === "all" ? renderSectionSafely("global-search"'), false);
});

test("homepage transversal search waits for a query and loads statistical data on demand", () => {
  const start = mainSource.indexOf("function renderResults()");
  const end = mainSource.indexOf("\nfunction ", start + 1);
  const renderer = mainSource.slice(start, end);
  assert.ok(renderer.includes('activeSpace === "all" && !searchQuery.trim()'));
  assert.ok(mainSource.includes('activeSpace === "all" && searchQuery.trim() && !statisticsLoaded && !statisticsLoading'));
});
