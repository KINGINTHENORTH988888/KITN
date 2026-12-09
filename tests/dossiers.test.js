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
