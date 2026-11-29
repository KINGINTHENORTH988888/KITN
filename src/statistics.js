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

// Curated first-line indicators for the public dashboard. The complete source
// catalogue remains available; this selector only identifies the small set
// that should be featured before users explore specialist series.
const CORE_STATISTIC_PATTERNS = [
  /\b(population|habitants|demograph)\b/i,
  /السكان/i,
  /\b(pib|produit interieur brut|gdp|gross domestic product)\b/i,
  /\b(croissance economique|croissance du pib|gdp growth)\b/i,
  /\b(chomage|taux de chomage|unemployment)\b/i,
  /\b(taux d.?emploi|emploi total|employment rate|total employment)\b/i,
  /\b(taux d.?activite|activite de la population|labor force participation)\b/i,
  /\b(inflation|indice des prix a la consommation|ipc|consumer price)\b/i,
  /\b(taux directeur|key policy rate|policy rate)\b/i,
  /\b(masse monetaire|monnaie m3|\bm3\b|money supply)\b/i,
  /\b(credit bancaire|credits bancaires|encours (total )?des credits|bank credit)\b/i,
  /\b(depots bancaires|depots aupres des banques|bank deposits)\b/i,
  /\b(reserves de change|avoirs officiels de reserve|foreign exchange reserves)\b/i,
  /\b(taux de change|cours du dirham|exchange rate)\b/i,
  /\b(balance courante|compte courant|balance des paiements|current account)\b/i,
  /\b(exportations|importations|commerce exterieur|foreign trade)\b/i,
  /\b(deficit budgetaire|solde budgetaire|dette publique|public debt|budget balance)\b/i,
  /\b(pauvrete|poverty|vulnerabilite)\b/i,
  /\b(indice de gini|coefficient de gini|gini index)\b/i,
  /\b(taux de scolarisation|scolarisation au primaire|school enrollment)\b/i,
  /\b(esperance de vie|life expectancy)\b/i,
  /\b(recettes touristiques|revenus du tourisme|tourism receipts)\b/i,
];

function normalizeCoreStatisticText(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[’']/g, " ")
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .toLocaleLowerCase("fr");
}

export function isCoreStatistic(indicator) {
  if (!indicator || typeof indicator !== "object") return false;
  const text = normalizeCoreStatisticText([
    indicator.indicator_code,
    indicator.label_fr,
    indicator.label_ar,
  ].filter(Boolean).join(" "));
  if (!text) return false;
  // Exclude granular breakdowns from the first-line view. They remain
  // searchable in the complete catalogue and are not deleted from source data.
  if (/\b(par region|par branche|par secteur|par categorie|par sexe|par age|par tranche d.?age|par milieu|par province|par prefecture|par niveau|ventilation|detaille|detailles|by region|by sector|by category|by sex|by age|by province|by branch)\b|حسب (الجهة|القطاع|الجنس|الفئة|العمر|الوسط|الإقليم|المستوى)/.test(text)) {
    return false;
  }
  return CORE_STATISTIC_PATTERNS.some((pattern) => pattern.test(text));
}

export function getCoreStatistics(indicators) {
  if (!Array.isArray(indicators)) return [];
  return indicators.filter(isCoreStatistic);
}
