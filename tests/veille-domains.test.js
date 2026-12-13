import test from "node:test";
import assert from "node:assert/strict";
import {
  VEILLE_DOMAINS_7,
  canonicalVeilleDomain,
  getVeilleDomainId,
  getVeilleDomainIds,
  getVeilleSummary,
  isVeilleItem,
} from "../src/veille/domains.js";
import { computeVeilleStats, filterAndSortVeilleItems } from "../src/veille/veilleModule.js";

test("Veille taxonomy contains exactly the seven required strategic domains", () => {
  assert.deepEqual(VEILLE_DOMAINS_7.map((domain) => domain.id), [
    "institutions_gouvernance",
    "economie_finances_publiques",
    "administration_territoriale",
    "emploi_travail",
    "interieur_securite",
    "relations_internationales_diplomatie",
    "societe_developpement_humain",
  ]);
});

test("only records explicitly assigned to the Veille space are included", () => {
  assert.equal(isVeilleItem({ espace: "veille", type_document: "article_presse" }), true);
  assert.equal(isVeilleItem({ espace: "science", type_document: "article_presse" }), false);
  assert.equal(isVeilleItem({ espace: "bibliotheque", type_document: "rapport" }), false);
  assert.equal(isVeilleItem({ type_document: "article_presse" }), false);
});

test("legacy poles map to the seven-domain taxonomy without rewriting source data", () => {
  assert.equal(canonicalVeilleDomain("economie_finances"), "economie_finances_publiques");
  assert.equal(canonicalVeilleDomain("relations_internationales_geopolitique"), "relations_internationales_diplomatie");
  assert.equal(canonicalVeilleDomain("securite_affaires_interieures"), "interieur_securite");
  assert.equal(canonicalVeilleDomain("societe"), "societe_developpement_humain");
  assert.equal(canonicalVeilleDomain("recherche_scientifique"), null);
  assert.equal(getVeilleDomainId({ pole: "recherche_scientifique", poles_secondaires: ["institutions_gouvernance"] }), "institutions_gouvernance");
  assert.deepEqual(getVeilleDomainIds({ pole: "societe", poles_secondaires: ["institutions_gouvernance"] }), ["societe_developpement_humain", "institutions_gouvernance"]);
});


test("relevance sorting prefers recalculated score while preserving the legacy score", () => {
  const records = [
    { id: "legacy-inflated", espace: "veille", score_pertinence: 95, score_pertinence_calculee: 10, priorite_veille: "faible" },
    { id: "current-high", espace: "veille", score_pertinence: 50, score_pertinence_calculee: 80, priorite_veille: "elevee" },
  ];
  assert.deepEqual(
    filterAndSortVeilleItems(records, { sortBy: "relevance" }).map((item) => item.id),
    ["current-high", "legacy-inflated"],
  );
});

test("French UI never presents an unverified translation as a French summary", () => {
  const item = { langue_originale: "ar", resume: "ملخص أصلي", resume_fr: "Résumé traduit", resume_traduction_statut: "a_verifier" };
  assert.equal(getVeilleSummary(item, "fr"), "");
  assert.equal(getVeilleSummary(item, "ar"), "ملخص أصلي");
  assert.equal(getVeilleSummary({ ...item, resume_traduction_statut: "verifiee" }, "fr"), "Résumé traduit");
});

test("summary fallback follows the original publication language", () => {
  assert.equal(getVeilleSummary({ langue_originale: "fr", resume: "Résumé original" }, "fr"), "Résumé original");
  assert.equal(getVeilleSummary({ langue_originale: "en", resume: "Original English summary" }, "fr"), "");
  assert.equal(getVeilleSummary({ langue_originale: "en", resume_ar: "ملخص عربي" }, "ar"), "");
  assert.equal(getVeilleSummary({ langue_originale: "ar", resume_ar: "ملخص أصلي" }, "ar"), "ملخص أصلي");
});

test("Veille filters accept secondary domains and never import other spaces", () => {
  const records = [
    { id: "a", espace: "veille", pole: "societe", poles_secondaires: ["institutions_gouvernance"], langue_originale: "ar" },
    { id: "b", espace: "science", type_document: "article_presse", pole: "institutions_gouvernance" },
  ];
  assert.deepEqual(filterAndSortVeilleItems(records, { domain: "institutions_gouvernance" }).map((item) => item.id), ["a"]);
  assert.equal(computeVeilleStats(records).collectedCount, 1);
  assert.equal(computeVeilleStats(records).domainCounts.institutions_gouvernance, 1);
  assert.equal(computeVeilleStats(records).domainCounts.societe_developpement_humain, 1);
});
