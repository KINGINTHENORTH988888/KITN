import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import {
  filterStatisticsHistory,
  isFiniteStatisticValue,
  normalizeStatisticFormatting,
  countValidStatisticObservations,
  getStatisticsCategory,
  getStatisticsCategoryNavigationState,
  getLocalizedStatisticField,
  parseStatisticsPeriod,
  getCoreStatistics,
  isCoreStatistic,
  getStatisticComparisonLabel,
  getStatisticFreshnessNote,
} from "../src/statistics.js";

test("category filtering uses the stable pole before a descriptive category label", () => {
  assert.equal(
    getStatisticsCategory({ pole: "economie_finances_publiques", category: "Monétaire et financier" }),
    "economie_finances_publiques",
  );
  assert.equal(
    getStatisticsCategory({ pole: "societe_developpement_humain", category: "Emploi" }),
    "societe_developpement_humain",
  );
  assert.equal(getStatisticsCategory({ category: "Monétaire et financier" }), "");
});

test("Arabic HCP social labels fall back to reviewed translations when source fields are still French", () => {
  const indicator = {
    indicator_code: "HCP_SOCIAL_UNEMPLOYMENT",
    label_fr: "Taux de chômage — national",
    label_ar: "Taux de chômage — national",
    description_fr: "Taux de chômage national issu du HCP.",
    description_ar: "Taux de chômage national issu du HCP.",
    unit_fr: "%",
    unit_ar: "%",
  };
  assert.equal(getLocalizedStatisticField(indicator, "label", "fr"), "Taux de chômage — national");
  assert.equal(getLocalizedStatisticField(indicator, "label", "ar"), "معدل البطالة الوطني");
  assert.equal(
    getLocalizedStatisticField(indicator, "description", "ar"),
    "معدل البطالة الوطني المستند إلى البحث الوطني حول التشغيل الصادر عن المندوبية السامية للتخطيط.",
  );
  assert.equal(getLocalizedStatisticField(indicator, "unit", "ar"), "%");
});

test("Arabic statistics keep a valid source translation instead of replacing it", () => {
  const indicator = {
    indicator_code: "OTHER_INDICATOR",
    label_fr: "Population",
    label_ar: "السكان",
  };
  assert.equal(getLocalizedStatisticField(indicator, "label", "ar"), "السكان");
});

test("statistical periods support annual, monthly, quarterly and daily formats", () => {
  assert.equal(parseStatisticsPeriod("2024")?.toISOString(), "2024-01-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("2024-09")?.toISOString(), "2024-09-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("2026-T3")?.toISOString(), "2026-07-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("T3/2026")?.toISOString(), "2026-07-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("2026-11-27")?.toISOString(), "2026-11-27T00:00:00.000Z");
});

test("statistical periods support first and second semesters in both pipeline formats", () => {
  assert.equal(parseStatisticsPeriod("2025-S1")?.toISOString(), "2025-01-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("2025-S2")?.toISOString(), "2025-07-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("S1/2025")?.toISOString(), "2025-01-01T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("S2-2025")?.toISOString(), "2025-07-01T00:00:00.000Z");
});

test("today and yesterday labels are anchored to the generated statistics date", () => {
  assert.equal(parseStatisticsPeriod("Aujourd'hui", "2026-11-27T04:00:00Z")?.toISOString(), "2026-11-27T00:00:00.000Z");
  assert.equal(parseStatisticsPeriod("Veille", "2026-11-27T04:00:00Z")?.toISOString(), "2026-11-26T00:00:00.000Z");
});

test("relative statistical periods safely reject an invalid explicit calendar anchor", () => {
  assert.equal(parseStatisticsPeriod("Aujourd'hui", "2026-02-31T04:00:00Z"), null);
  assert.equal(parseStatisticsPeriod("Hier", "2026-13-01T04:00:00Z"), null);
});

test("five-year range filters by calendar period, not by number of observations", () => {
  const history = [
    { year: "2021-11-26", value: 1 },
    { year: "2021-11-27", value: 2 },
    { year: "2022-11-27", value: 3 },
    { year: "2026-11-27", value: 4 },
  ];
  assert.deepEqual(
    filterStatisticsHistory(history, "5", "2026-11-27T04:00:00Z"),
    history.slice(1),
  );
});

test("daily series retain five calendar years rather than only five daily observations", () => {
  const history = Array.from({ length: 2600 }, (_, index) => {
    const date = new Date(Date.UTC(2020, 0, 1 + index));
    return { year: date.toISOString().slice(0, 10), value: index };
  });
  const filtered = filterStatisticsHistory(history, "5", "2026-11-27T04:00:00Z");
  assert.ok(filtered.length > 1800);
  assert.ok(filtered.length < 1900);
  assert.equal(filtered.at(-1).year, "2026-11-27");
});

test("legacy histories with no parseable periods remain visible", () => {
  const history = [{ year: "Période inconnue", value: 1 }];
  assert.deepEqual(filterStatisticsHistory(history, "5", "2026-11-27"), history);
});

test("all-history view excludes future observations but preserves unknown legacy labels", () => {
  const history = [
    { year: "2024", value: 1 },
    { year: "2026-11-27", value: 2 },
    { year: "2027-01", value: 3 },
    { year: "Période non normalisée", value: 4 },
  ];
  assert.deepEqual(
    filterStatisticsHistory(history, "all", "2026-11-27T04:00:00Z"),
    [history[0], history[1], history[3]],
  );
});

test("five-year view excludes future observations even when they are last in the source array", () => {
  const history = [
    { year: "2022", value: 10 },
    { year: "2026", value: 20 },
    { year: "2027", value: 30 },
  ];
  assert.deepEqual(
    filterStatisticsHistory(history, "5", "2026-11-27T04:00:00Z"),
    history.slice(0, 2),
  );
});


test("statistic values reject blanks, nulls and booleans instead of coercing them to zero", () => {
  for (const value of ["", "   ", null, undefined, true, false, NaN, Infinity]) {
    assert.equal(isFiniteStatisticValue(value), false, String(value));
  }
  assert.equal(isFiniteStatisticValue(0), true);
  assert.equal(isFiniteStatisticValue("0"), true);
  assert.equal(isFiniteStatisticValue("-2.5"), true);
});


test("statistic formatting safely normalizes malformed divisors and precision", () => {
  assert.deepEqual(normalizeStatisticFormatting({ scale_divisor: 1000, precision: 2 }), { divisor: 1000, precision: 2 });
  assert.deepEqual(normalizeStatisticFormatting({ scale_divisor: 0, precision: -1 }), { divisor: 1, precision: 1 });
  assert.deepEqual(normalizeStatisticFormatting({ scale_divisor: "NaN", precision: 99 }), { divisor: 1, precision: 1 });
  assert.deepEqual(normalizeStatisticFormatting({ scale_divisor: -5, precision: 0 }), { divisor: 1, precision: 0 });
});

test("statistics overview counts only valid numeric observations", () => {
  const indicators = [
    { history: [{ value: 1 }, { value: "" }, { value: null }, { value: "2.5" }] },
    { history: [{ value: false }, { value: 0 }] },
    { history: "invalid" },
  ];
  assert.equal(countValidStatisticObservations(indicators), 3);
  assert.equal(countValidStatisticObservations(null), 0);
});


test("sorts parseable statistical observations chronologically before charting", () => {
  const history = [
    { year: "2026-11-27", value: 3 },
    { year: "2024", value: 1 },
    { year: "2026-T2", value: 2 },
    { year: "2026-11-28", value: 4 },
  ];
  assert.deepEqual(
    filterStatisticsHistory(history, "all", "2026-11-28T12:00:00Z"),
    [history[1], history[2], history[0], history[3]],
  );
});


test("statistics category navigation resets pagination only when the category changes", () => {
  assert.deepEqual(
    getStatisticsCategoryNavigationState("economie_finances_publiques", "societe_developpement_humain", 4),
    { category: "societe_developpement_humain", page: 1 },
  );
  assert.deepEqual(
    getStatisticsCategoryNavigationState("societe_developpement_humain", "societe_developpement_humain", 3),
    { category: "societe_developpement_humain", page: 3 },
  );
});

test("statistics category navigation normalizes invalid pages and empty categories", () => {
  assert.deepEqual(getStatisticsCategoryNavigationState("all", "", 0), { category: "all", page: 1 });
  assert.deepEqual(getStatisticsCategoryNavigationState("all", "new-category", Number.NaN), { category: "new-category", page: 1 });
});


test("core statistics use a verified allowlist and exclude BAM component rows", () => {
  const indicators = [
    { indicator_code: "NY.GDP.MKTP.CD", label_fr: "PIB nominal" },
    { indicator_code: "NY.GDP.MKTP.KD.ZG", label_fr: "Croissance du PIB" },
    { indicator_code: "FP.CPI.TOTL.ZG", label_fr: "Inflation" },
    { indicator_code: "HCP_SOCIAL_POPULATION", label_fr: "Population légale" },
    { indicator_code: "HCP_SOCIAL_UNEMPLOYMENT", label_fr: "Taux de chômage national" },
    { indicator_code: "HCP_SOCIAL_GINI", label_fr: "Indice de Gini" },
    { indicator_code: "MEF_ORDINARY_REVENUES", label_fr: "Recettes ordinaires du Trésor" },
    { indicator_code: "MEF_TOTAL_CENTRAL_GOV_DEBT", label_fr: "Dette de l'administration centrale" },
    { indicator_code: "MEF_EXPORTS_FOB", label_fr: "Exportations de biens" },
    { indicator_code: "MEF_IMPORTS_CIF", label_fr: "Importations de biens" },
    { indicator_code: "BAM_CKAN_AGR_GATS_DE_MONNAIE_AGREGATSDEMONNAIE_SECTION_L24_M3", label_fr: "M3*" },
    { indicator_code: "BAM_CKAN_VENTILATION_DU_CR_DIT_BANCAIRE_PAR_SECTEUR_INSTITUTIONNEL_VENTILATIONCR_DITBANCAIRESECT_SECTION_L4_CR_DIT_BANCAIRE", label_fr: "Crédit bancaire" },
    { indicator_code: "BAM_CKAN_CONTREPARTIES_DE_M3_CONTREPARTIES_DE_M3_SECTION_L14_AVOIRS_OFFICIELS_DE_R_SERVE", label_fr: "Avoirs officiels de réserve" },
    { indicator_code: "BAM_CKAN_CONTREPARTIES_DE_M3_CR_ANCES_DE_BAM", label_fr: "Créances de BAM" },
    { indicator_code: "BAM_CKAN_AGR_GATS_DE_MONNAIE_D_P_TS_VUE_AUPR_S_DES_BANQUES", label_fr: "Dépôts à vue auprès des banques" },
    { indicator_code: "BAM_CKAN_VENTILATION_DU_CR_DIT_BANCAIRE_PAR_OBJET_CONOMIQUE_CR_DIT_BANCAIRE", label_fr: "Crédit bancaire" },
    { indicator_code: "BAM_CKAN_AGR_GATS_DE_MONNAIE_M3", label_fr: "M3 historique" },
    { indicator_code: "BAM_CKAN_VENTILATION_DU_CR_DIT_BANCAIRE_PAR_SECTEUR_INSTITUTIONNEL_CR_DIT_BANCAIRE", label_fr: "Crédit bancaire historique" },
    { indicator_code: "BAM_CKAN_CONTREPARTIES_DE_M3_AVOIRS_OFFICIELS_DE_R_SERVE", label_fr: "Réserves historiques" },
    { indicator_code: "NOT_IN_ALLOWLIST", label_fr: "Taux directeur" },
  ];
  assert.deepEqual(
    getCoreStatistics(indicators).map((item) => item.indicator_code),
    indicators.slice(0, 13).map((item) => item.indicator_code),
  );
  assert.equal(isCoreStatistic({ id: "MEF_TOTAL_CENTRAL_GOV_DEBT" }), true);
  assert.equal(isCoreStatistic({ indicator_code: "BAM_CKAN_AGR_GATS_DE_MONNAIE_M3" }), true);
  assert.equal(getCoreStatistics(indicators).length, 13, "legacy BAM aliases must not create duplicate headline KPIs");
  assert.equal(isCoreStatistic(null), false);
  assert.deepEqual(getCoreStatistics(null), []);
});

test("the verified core allowlist resolves to 13 real indicators in the national snapshot", () => {
  const snapshot = JSON.parse(readFileSync(new URL("../data/statistics.json", import.meta.url), "utf8"));
  const core = getCoreStatistics(snapshot.indicators);
  assert.equal(core.length, 13);
  assert.equal(new Set(core.map((item) => item.indicator_code)).size, 13);
  for (const indicator of core) {
    assert.ok(indicator.source_name, `missing source for ${indicator.indicator_code}`);
    assert.ok(indicator.latest && Number.isFinite(Number(indicator.latest.value)), `missing numeric latest value for ${indicator.indicator_code}`);
    assert.ok(Array.isArray(indicator.history) && indicator.history.length > 0, `missing history for ${indicator.indicator_code}`);
  }
});

test("matching a familiar label alone cannot promote an unreviewed series", () => {
  assert.equal(isCoreStatistic({ label_fr: "Taux directeur" }), false);
  assert.equal(isCoreStatistic({ label_fr: "Population totale" }), false);
  assert.equal(isCoreStatistic({ indicator_code: "BAM_CKAN_CONTREPARTIES_DE_M3_CR_ANCES_DE_BAM", label_fr: "Créances de BAM" }), false);
});


test("carried-forward statistical values are disclosed when no successful collection timestamp is available", () => {
  assert.equal(
    getStatisticFreshnessNote({ collection_status: "carried_forward" }, "fr"),
    "Dernière valeur connue conservée : la série n’a pas été actualisée lors de la dernière collecte.",
  );
  assert.equal(
    getStatisticFreshnessNote({ collection_status: "carried_forward" }, "ar"),
    "تم الاحتفاظ بآخر قيمة متاحة؛ لم تُحدّث السلسلة في آخر عملية جمع.",
  );
  assert.equal(getStatisticFreshnessNote({ collection_status: "collected" }, "fr"), "");
  assert.equal(
    getStatisticFreshnessNote({ collection_status: "carried_forward", last_successful_collection_at: "2026-12-08T22:00:00Z" }, "fr"),
    "",
  );
});
test("comparison labels never invent an annual or quarterly cadence", () => {
  assert.equal(
    getStatisticComparisonLabel({ history: [{ year: "2014" }, { year: "2022" }] }),
    "par rapport à l’observation précédente",
  );
  assert.equal(
    getStatisticComparisonLabel({ history: [{ year: "2023" }, { year: "2024" }] }, "ar"),
    "مقارنة بالملاحظة السابقة",
  );
  assert.equal(
    getStatisticComparisonLabel({ comparison_label_fr: "par rapport au trimestre précédent" }),
    "par rapport au trimestre précédent",
  );
  assert.equal(
    getStatisticComparisonLabel({ comparison_label_ar: "مقارنة بالفترة السابقة" }, "ar"),
    "مقارنة بالفترة السابقة",
  );
});
