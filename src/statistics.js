const ECONOMY_POLE = "economie_finances_publiques";
const SOCIETY_POLE = "societe_developpement_humain";

const HCP_SOCIAL_AR = {
  HCP_SOCIAL_POPULATION: {
    label: "السكان القانونيون",
    description: "عدد السكان القانونيين للمغرب، استنادًا إلى الإحصاءات العامة للسكان والسكنى.",
    unit: "ألف نسمة",
  },
  HCP_SOCIAL_URBANIZATION: {
    label: "معدل التمدّن",
    description: "نسبة السكان المقيمين في الوسط الحضري وفقًا لإحصاءات المندوبية السامية للتخطيط.",
    unit: "%",
  },
  HCP_SOCIAL_FERTILITY: {
    label: "مؤشر الخصوبة الإجمالي",
    description: "متوسط عدد الأطفال لكل امرأة وفقًا لإحصاءات المندوبية السامية للتخطيط.",
    unit: "طفل لكل امرأة",
  },
  HCP_SOCIAL_UNEMPLOYMENT: {
    label: "معدل البطالة الوطني",
    description: "معدل البطالة الوطني المستند إلى البحث الوطني حول التشغيل الصادر عن المندوبية السامية للتخطيط.",
    unit: "%",
  },
  HCP_EMO_UNEMPLOYMENT: {
    label: "معدل البطالة الصارمة (بحث اليد العاملة EMO 2026)",
    description: "حصة اليد العاملة في حالة بطالة صارمة وفق بحث اليد العاملة (EMO) الصادر عن المندوبية السامية للتخطيط.",
    unit: "%",
  },
  HCP_EMO_UNDERUTILIZATION: {
    label: "المعدل المركب لعدم كفاية استخدام اليد العاملة (EMO)",
    description: "قياس موسّع لحاجيات العمل غير الملبّاة وفق بحث اليد العاملة (EMO).",
    unit: "%",
  },
  HCP_EMO_LABOUR_FORCE: {
    label: "اليد العاملة (EMO)",
    description: "عدد أفراد اليد العاملة بالمغرب، بالملايين.",
    unit: "ملايين",
  },
  HCP_EMO_EMPLOYMENT: {
    label: "المشتغلون مقابل دخل (EMO)",
    description: "عدد المشتغلين مقابل دخل، بالملايين.",
    unit: "ملايين",
  },
  HCP_EMO_YOUTH_UNEMPLOYMENT: {
    label: "معدل البطالة الصارمة لدى الشباب (15-24 سنة، EMO)",
    description: "معدل البطالة الصارمة لدى الشباب البالغين 15 إلى 24 سنة وفق بحث اليد العاملة (EMO).",
    unit: "%",
  },
  HCP_EMO_WOMEN_UNEMPLOYMENT: {
    label: "معدل البطالة الصارمة لدى النساء (EMO)",
    description: "معدل البطالة الصارمة لدى النساء وفق بحث اليد العاملة (EMO).",
    unit: "%",
  },
  HCP_EMO_YOUTH_UNDERUTILIZATION: {
    label: "عدم كفاية استخدام اليد العاملة لدى الشباب (15-24 سنة، EMO)",
    description: "المعدل المركب لعدم كفاية استخدام اليد العاملة لدى الشباب من 15 إلى 24 سنة.",
    unit: "%",
  },
  HCP_EMO_WOMEN_UNDERUTILIZATION: {
    label: "عدم كفاية استخدام اليد العاملة لدى النساء (EMO)",
    description: "المعدل المركب لعدم كفاية استخدام اليد العاملة لدى النساء.",
    unit: "%",
  },
  HCP_SOCIAL_PRIMARY_NET_SCHOOLING: {
    label: "معدل التمدرس الصافي بالتعليم الابتدائي",
    description: "معدل التمدرس الصافي بالتعليم الابتدائي على المستوى الوطني، وفقًا لبيانات وزارة التربية الوطنية.",
    unit: "%",
  },
  HCP_SOCIAL_UPPER_SECONDARY_GROSS_SCHOOLING: {
    label: "معدل التمدرس الإجمالي بالتعليم الثانوي التأهيلي",
    description: "معدل التمدرس الإجمالي بالتعليم الثانوي التأهيلي على المستوى الوطني، وفقًا لبيانات وزارة التربية الوطنية.",
    unit: "%",
  },
  HCP_SOCIAL_UNDER5_MORTALITY: {
    label: "معدل وفيات الأطفال دون سن الخامسة",
    description: "عدد وفيات الأطفال دون سن الخامسة لكل ألف ولادة حية.",
    unit: "وفاة لكل 1,000 ولادة حية",
  },
  HCP_SOCIAL_GINI: {
    label: "معامل جيني للنفقات",
    description: "معامل جيني لقياس التفاوت في نفقات الأسر.",
    unit: "مؤشر (من 0 إلى 1)",
  },
};

export function getLocalizedStatisticField(indicator, field, language = "fr") {
  if (!indicator || !["label", "description", "unit"].includes(field)) return "";
  const french = indicator[`${field}_fr`] || "";
  const localized = indicator[`${field}_ar`] || "";
  if (language !== "ar") return french || localized;
  if (localized && localized !== french) return localized;
  return HCP_SOCIAL_AR[indicator.indicator_code]?.[field] || localized || french;
}

export function getStatisticsCategory(indicator) {
  const pole = String(indicator?.pole || indicator?.category_code || "").trim();
  if (pole === ECONOMY_POLE || pole === SOCIETY_POLE) return pole;

  const legacyCategory = String(indicator?.category || "").trim();
  if (legacyCategory === ECONOMY_POLE || legacyCategory === SOCIETY_POLE) return legacyCategory;

  return "";
}

function utcDate(year, month = 1, day = 1) {
  const date = new Date(Date.UTC(year, month - 1, day));
  if (Number.isNaN(date.getTime())) return null;
  if (date.getUTCFullYear() !== year || date.getUTCMonth() + 1 !== month || date.getUTCDate() !== day) return null;
  return date;
}

function anchorAsDate(anchor) {
  if (anchor instanceof Date && !Number.isNaN(anchor.getTime())) {
    return new Date(Date.UTC(anchor.getUTCFullYear(), anchor.getUTCMonth(), anchor.getUTCDate()));
  }
  const raw = String(anchor || "").trim();
  const match = raw.match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (match) return utcDate(Number(match[1]), Number(match[2]), Number(match[3]));
  return new Date();
}

export function parseStatisticsPeriod(value, anchor = null) {
  const raw = String(value ?? "").trim();
  if (!raw) return null;

  let match = raw.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (match) return utcDate(Number(match[1]), Number(match[2]), Number(match[3]));

  match = raw.match(/^(\d{4})-(\d{2})$/);
  if (match) return utcDate(Number(match[1]), Number(match[2]), 1);

  match = raw.match(/^(\d{4})-T([1-4])$/i)
    || raw.match(/^T([1-4])[-/](\d{4})$/i);
  if (match) {
    const year = Number(match[1].length === 4 ? match[1] : match[2]);
    const quarter = Number(match[1].length === 4 ? match[2] : match[1]);
    return utcDate(year, (quarter - 1) * 3 + 1, 1);
  }

  match = raw.match(/^(\d{4})-S([12])$/i)
    || raw.match(/^S([12])[-/](\d{4})$/i);
  if (match) {
    const year = Number(match[1].length === 4 ? match[1] : match[2]);
    const semester = Number(match[1].length === 4 ? match[2] : match[1]);
    return utcDate(year, semester === 1 ? 1 : 7, 1);
  }

  match = raw.match(/^(\d{4})$/);
  if (match) return utcDate(Number(match[1]), 1, 1);

  const normalized = raw.toLocaleLowerCase("fr").replace(/[’']/g, "’");
  const base = anchorAsDate(anchor);
  if (!base) return null;
  if (["aujourd’hui", "aujourd'hui", "aujourdhui", "today"].includes(normalized)) return base;
  if (["veille", "hier", "yesterday"].includes(normalized)) {
    base.setUTCDate(base.getUTCDate() - 1);
    return base;
  }

  return null;
}

export function filterStatisticsHistory(history, range, referenceDate = null) {
  if (!Array.isArray(history)) return [];

  // An explicitly malformed calendar anchor must not turn the cutoff into
  // the Unix epoch (new Date(null)); fall back to the current UTC calendar day.
  const anchor = anchorAsDate(referenceDate) || anchorAsDate(null);
  const years = Number(range);
  const useCalendarWindow = range !== "all" && [5, 10].includes(years);
  const cutoff = new Date(anchor);
  if (useCalendarWindow) cutoff.setUTCFullYear(cutoff.getUTCFullYear() - years);

  const datedPoints = history.map((point) => ({
    point,
    date: parseStatisticsPeriod(point?.year, anchor),
  }));
  const hasParseablePeriods = datedPoints.some((entry) => entry.date);

  // Keep legacy labels when no period can be interpreted. When dates are
  // available, never expose a future observation as the latest published value.
  if (!hasParseablePeriods) return history;

  return datedPoints
    .filter((entry) => {
      if (!entry.date) return !useCalendarWindow;
      if (entry.date > anchor) return false;
      return !useCalendarWindow || entry.date >= cutoff;
    })
    .sort((a, b) => {
      if (!a.date && !b.date) return 0;
      if (!a.date) return 1;
      if (!b.date) return -1;
      return a.date.getTime() - b.date.getTime();
    })
    .map((entry) => entry.point);
}


export function isFiniteStatisticValue(value) {
  if (typeof value === "number") return Number.isFinite(value);
  if (typeof value !== "string" || !value.trim()) return false;
  return Number.isFinite(Number(value));
}


export function normalizeStatisticFormatting(indicator = {}) {
  const rawDivisor = Number(indicator.scale_divisor);
  const divisor = Number.isFinite(rawDivisor) && rawDivisor > 0 ? rawDivisor : 1;
  const rawPrecision = indicator.precision;
  const precision = Number.isInteger(rawPrecision) && rawPrecision >= 0 && rawPrecision <= 6
    ? rawPrecision
    : 1;
  return { divisor, precision };
}

export function countValidStatisticObservations(indicators) {
  if (!Array.isArray(indicators)) return 0;
  return indicators.reduce((total, indicator) => {
    const history = Array.isArray(indicator?.history) ? indicator.history : [];
    return total + history.filter((point) => isFiniteStatisticValue(point?.value)).length;
  }, 0);
}

export function getStatisticsCategoryNavigationState(currentCategory, nextCategory, currentPage = 1) {
  const category = String(nextCategory || "all");
  const page = currentCategory === category
    ? Math.max(1, Number.isFinite(Number(currentPage)) ? Math.floor(Number(currentPage)) : 1)
    : 1;
  return { category, page };
}

// A deliberately small allowlist of national headline indicators.
// BAM CKAN identifiers include dataset and table names; keep reviewed legacy aliases
// during snapshot transitions, but expose at most one series for each headline KPI.
// Never use broad keyword matching: detailed BAM component rows are not headline KPIs.
const CORE_STATISTIC_CODE_GROUPS = [
  ["NY.GDP.MKTP.CD"], // GDP, current prices
  ["NY.GDP.MKTP.KD.ZG"], // Real GDP growth
  ["FP.CPI.TOTL.ZG"], // Inflation
  ["HCP_SOCIAL_POPULATION"], // Official census population
  ["HCP_SOCIAL_UNEMPLOYMENT", "HCP_EMO_UNEMPLOYMENT"], // National unemployment (ENE/social series or EMO 2026)
  ["HCP_SOCIAL_GINI"], // Household expenditure inequality
  ["MEF_ORDINARY_REVENUES"], // Ordinary Treasury revenue
  ["MEF_TOTAL_CENTRAL_GOV_DEBT"], // Central government debt
  ["MEF_EXPORTS_FOB"], // Goods exports
  ["MEF_IMPORTS_CIF"], // Goods imports
  [
    "BAM_CKAN_AGR_GATS_DE_MONNAIE_AGREGATSDEMONNAIE_SECTION_L24_M3",
    "BAM_CKAN_AGR_GATS_DE_MONNAIE_M3",
  ], // Broad money M3
  [
    "BAM_CKAN_VENTILATION_DU_CR_DIT_BANCAIRE_PAR_SECTEUR_INSTITUTIONNEL_VENTILATIONCR_DITBANCAIRESECT_SECTION_L4_CR_DIT_BANCAIRE",
    "BAM_CKAN_VENTILATION_DU_CR_DIT_BANCAIRE_PAR_SECTEUR_INSTITUTIONNEL_CR_DIT_BANCAIRE",
  ], // Total bank credit
  [
    "BAM_CKAN_CONTREPARTIES_DE_M3_CONTREPARTIES_DE_M3_SECTION_L14_AVOIRS_OFFICIELS_DE_R_SERVE",
    "BAM_CKAN_CONTREPARTIES_DE_M3_AVOIRS_OFFICIELS_DE_R_SERVE",
  ], // Official reserves
];
const CORE_STATISTIC_CODES = new Set(CORE_STATISTIC_CODE_GROUPS.flat());

export function isCoreStatistic(indicator) {
  if (!indicator || typeof indicator !== "object") return false;
  const code = String(indicator.indicator_code || indicator.id || "").trim();
  return CORE_STATISTIC_CODES.has(code);
}

export function getCoreStatistics(indicators) {
  if (!Array.isArray(indicators)) return [];
  return CORE_STATISTIC_CODE_GROUPS.flatMap((codes) => {
    const match = indicators.find((indicator) => {
      if (!indicator || typeof indicator !== "object") return false;
      const code = String(indicator.indicator_code || indicator.id || "").trim();
      return codes.includes(code);
    });
    return match ? [match] : [];
  });
}


export function getStatisticFreshnessNote(indicator, language = "fr") {
  if (indicator?.collection_status !== "carried_forward" || indicator?.last_successful_collection_at) return "";
  return language === "ar"
    ? "تم الاحتفاظ بآخر قيمة متاحة؛ لم تُحدّث السلسلة في آخر عملية جمع."
    : "Dernière valeur connue conservée : la série n’a pas été actualisée lors de la dernière collecte.";
}

export function getStatisticMethodologyNote(indicator, language = "fr") {
  if (!indicator || typeof indicator !== "object") return "";
  const explicit = language === "ar"
    ? indicator.methodology_note_ar
    : indicator.methodology_note_fr;
  if (typeof explicit === "string" && explicit.trim()) return explicit.trim();
  if (!indicator.methodology_break) return "";
  return language === "ar"
    ? "انقطاع منهجي: تخضع هذه السلسلة لمنهجية أو مصدر مختلف؛ لا تُقارن مباشرة بالسلاسل السابقة دون مواءمة."
    : "Rupture méthodologique : cette série suit une méthodologie ou une source distincte ; ne pas raccorder directement aux séries antérieures sans harmonisation.";
}

export function getStatisticComparisonLabel(indicator, language = "fr") {
  const explicit = language === "ar"
    ? indicator?.comparison_label_ar
    : indicator?.comparison_label_fr;
  if (typeof explicit === "string" && explicit.trim()) return explicit.trim();
  // The preceding observation may be several years or quarters earlier.
  // Never imply an annual/quarterly cadence unless the source declares it.
  return language === "ar"
    ? "مقارنة بالملاحظة السابقة"
    : "par rapport à l’observation précédente";
}
```[cite: 4, 15, 16]

### Comment tester ça proprement sur GitHub
1. Crée une nouvelle branche sur GitHub (par exemple `fix/emo-2026-statistics-display`), ouvre **`src/statistics.js`**, clique sur l'icône crayon (**Edit this file**), remplace tout le contenu par le bloc ci-dessus et valide le commit sur cette branche (ne pousse pas directement sur `main`).
2. Ouvre une **Pull Request** vers `main` pour que les tests unitaires (`npm run test:frontend` et `python -m unittest`) tournent automatiquement.

Si tu veux brancher `getStatisticMethodologyNote` sur l'affichage des cartes/détails d'indicateurs (par exemple dans `src/` ou `web/`), dis-moi quel fichier affiche un indicateur statistique et je te montrerai où l'appeler.
