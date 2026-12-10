import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import {
  DOSSIERS,
  findDossierByPath,
  findDossierById,
  getDossierMatches,
  getDossierIndicatorMatches,
  getDossierRegionalMatches,
  matchDossiersQuery
} from "../src/dossiers.js";
import { renderDossierPage } from "../src/dossier-view.js";

const searchIndex = JSON.parse(await readFile(new URL("../public/data/index/search-index.json", import.meta.url), "utf8"));

test("thematic dossiers have unique stable IDs and shareable paths", () => {
  assert.equal(DOSSIERS.length, 5);
  assert.equal(new Set(DOSSIERS.map((dossier) => dossier.id)).size, DOSSIERS.length);
  assert.equal(new Set(DOSSIERS.map((dossier) => dossier.path)).size, DOSSIERS.length);
  assert.equal(findDossierByPath("/dossiers"), "index");
  assert.equal(findDossierByPath("/dossiers/marche-du-travail"), "marche-du-travail");
  assert.equal(findDossierByPath("/dossiers/marche-du-travail/"), "marche-du-travail");
  assert.equal(findDossierByPath("/dossiers/inconnu"), null);
  assert.equal(findDossierById("finances-publiques").path, "/dossiers/finances-publiques");
});

test("work dossier connects real labour-market notices from the current public index", () => {
  const dossier = findDossierById("marche-du-travail");
  const matches = getDossierMatches(dossier, searchIndex.items);
  assert.ok(matches.length > 0);
  assert.ok(matches.some((item) => /marché du travail/i.test(item.titre_original || "")));
});

test("public-finance dossier connects actual budget and public-debt documents", () => {
  const dossier = findDossierById("finances-publiques");
  const matches = getDossierMatches(dossier, searchIndex.items);
  assert.ok(matches.some((item) => /loi de finances|finances publiques|dette publique/i.test(item.titre_original || "")));
});

test("dossier indicators are selected by explicit indicator code, not loose text matches", () => {
  const dossier = findDossierById("marche-du-travail");
  const indicators = [
    { indicator_code: "HCP_EMO_UNEMPLOYMENT" },
    { indicator_code: "HCP_EMO_YOUTH_UNEMPLOYMENT" },
    { indicator_code: "BAM_RANDOM_DEBT_FIELD", label_fr: "Taux de chômage" }
  ];
  assert.deepEqual(getDossierIndicatorMatches(dossier, indicators).map((item) => item.indicator_code), [
    "HCP_EMO_UNEMPLOYMENT",
    "HCP_EMO_YOUTH_UNEMPLOYMENT"
  ]);
});

test("regional dossier connections are restricted to declared HCP regional series", () => {
  const dossier = findDossierById("regionalisation-avancee");
  const series = [
    { indicator_code: "HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT" },
    { indicator_code: "HCP_EMO_REGIONAL_EMPLOYMENT_RATE" },
    { indicator_code: "HCP_UNRELATED_SERIES" }
  ];
  assert.deepEqual(getDossierRegionalMatches(dossier, series).map((item) => item.indicator_code), [
    "HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT",
    "HCP_EMO_REGIONAL_EMPLOYMENT_RATE"
  ]);
});

test("global search can return relevant thematic dossiers", () => {
  assert.ok(matchDossiersQuery("emploi").some((dossier) => dossier.id === "marche-du-travail"));
  assert.ok(matchDossiersQuery("régionalisation").some((dossier) => dossier.id === "regionalisation-avancee"));
  assert.ok(matchDossiersQuery("sécurité").some((dossier) => dossier.id === "securite-prevention"));
  assert.deepEqual(matchDossiersQuery(""), []);
});


test("security dossier excludes unrelated recruitment notices and source-only keyword matches", () => {
  const dossier = findDossierById("securite-prevention");
  const items = [
    { id: "security-study", titre_original: "Morocco's Security Strategy: Preventing Terrorism and Countering Extremism", type_document: "publication_scientifique" },
    { id: "security-job", titre_original: "Cyberdefense specialist", type_document: "concours" },
    { id: "false-source-hit", titre_original: "A general economic report", source_nom: "Public Security Research", type_document: "rapport" }
  ];
  assert.deepEqual(getDossierMatches(dossier, items).map((item) => item.id), ["security-study"]);
});

test("finance dossier includes the official Treasury revenue series", () => {
  const dossier = findDossierById("finances-publiques");
  assert.ok(dossier.indicatorCodes.includes("MEF_ORDINARY_REVENUES"));
});


test("dossier detail renderer composes statistics and original source records", () => {
  const ctx = {
    lang: "fr",
    activeDossierId: "marche-du-travail",
    dossiers: DOSSIERS,
    getCounts: () => ({ total: 2, statistics: 1, regional: 4 }),
    getMatches: () => [{
      id: "source-1",
      titre_original: "Situation du marché du travail au Maroc",
      date_publication: "2026-12-01",
      source_nom: "HCP",
      espace: "chiffres",
      type_document: "statistique"
    }],
    getIndicators: () => [{
      indicator_code: "HCP_EMO_UNEMPLOYMENT",
      label_fr: "Taux de chômage",
      unit_fr: "%",
      latest: { year: "T3/2026", value: 10.5 },
      source_name: "HCP"
    }],
    escapeHtml: (value) => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;"),
    getEditorialSummary: () => ({ text: "Notice officielle sur le marché du travail." }),
    getItemKey: (item) => item.id,
    resolveItemSpace: (item) => item.espace,
    getLocalizedStatisticField: (item, field) => item[field + "_ar"],
    formatStatisticValue: () => "10,5",
    statisticsLoading: false,
    regionalStatisticsLoading: false
  };
  const html = renderDossierPage(ctx);
  assert.match(html, /Marché du travail/);
  assert.match(html, /HCP_EMO_UNEMPLOYMENT/);
  assert.match(html, /Situation du marché du travail au Maroc/);
  assert.match(html, /\/publication\/source-1/);
  assert.match(html, /\/maroc-en-chiffres\/regions/);
});

test("dossier detail renderer provides Arabic content and a loading state", () => {
  const dossier = findDossierById("regionalisation-avancee");
  const ctx = {
    lang: "ar",
    activeDossierId: dossier.id,
    dossiers: DOSSIERS,
    getCounts: () => ({ total: 0, statistics: 0, regional: 0 }),
    getMatches: () => [],
    getIndicators: () => [],
    escapeHtml: (value) => String(value),
    getEditorialSummary: () => ({ text: "" }),
    getItemKey: (item) => item.id,
    resolveItemSpace: (item) => item.espace,
    getLocalizedStatisticField: () => "",
    formatStatisticValue: () => "",
    statisticsLoading: true,
    regionalStatisticsLoading: true
  };
  const html = renderDossierPage(ctx);
  assert.match(html, /الجهوية المتقدمة/);
  assert.match(html, /جارٍ تحميل المؤشرات/);
  assert.match(html, /جارٍ تحميل السلاسل الجهوية/);
});

test("dossier resource lists show every matched notice and identify records awaiting review", () => {
  const dossier = findDossierById("marche-du-travail");
  const items = Array.from({ length: 6 }, (_, index) => ({
    id: "source-" + index,
    titre_original: "Ressource marché du travail " + index,
    date_publication: "2026-12-0" + (index + 1),
    source_nom: "HCP",
    espace: "chiffres",
    type_document: "statistique",
    statut_validation: index === 4 ? "a_verifier" : index === 5 ? "archive" : "valide"
  }));
  const ctx = {
    lang: "fr",
    activeDossierId: dossier.id,
    dossiers: DOSSIERS,
    getCounts: () => ({ total: items.length, statistics: 0, regional: 0 }),
    getMatches: () => items,
    getIndicators: () => [],
    escapeHtml: (value) => String(value),
    getEditorialSummary: () => ({ text: "" }),
    getItemKey: (item) => item.id,
    resolveItemSpace: (item) => item.espace,
    getLocalizedStatisticField: () => "",
    formatStatisticValue: () => "",
    statisticsLoading: false,
    regionalStatisticsLoading: false
  };
  const html = renderDossierPage(ctx);
  for (const item of items) assert.ok(html.includes(item.titre_original));
  assert.equal((html.match(/class="dossier-resource-open"/g) || []).length, 6);
  assert.match(html, /À vérifier/);
  assert.match(html, /Archivé/);
  assert.match(html, /is-a_verifier/);
  assert.match(html, /is-archive/);
});
