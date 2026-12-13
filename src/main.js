import "./style.css";
import { filterStatisticsHistory, getLocalizedStatisticField, getStatisticsCategory, getStatisticsCategoryNavigationState, isFiniteStatisticValue, normalizeStatisticFormatting, countValidStatisticObservations, getCoreStatistics, getStatisticComparisonLabel, getStatisticFreshnessNote } from "./statistics.js";
import { buildRegionalStatisticsModel, filterRegionalStatisticOptions } from "./regional-statistics.js";
import { safeExternalUrl } from "./url-safety.js";
import { matchesSearchQuery, normalizeSearchText, getSearchResultWindow } from "./search.js";
import { getLocalizedSummary } from "./localized-summary.js";
import { getHomeFeaturedItems, getEditorialSummary } from "./home-discovery.js";
import { getPageSlice } from "./pagination.js";
import { getLibraryQualitySummary } from "./library-quality.js";
import { findRelatedKnowledgeItems } from "./knowledge-connections.js";
import { buildStatisticsNavigationUrl, getSpaceNavigationTarget, getStatisticsNavigationState, getThemePoleFilterState } from "./navigation.js";
import { getFavoriteStorageKey, hasFavorite, normalizeFavoriteEntries, removeFavorite } from "./favorites.js";
import { DOSSIERS, findDossierByPath, findDossierById, getDossierMatches, getDossierIndicatorMatches, getDossierRegionalMatches, matchDossiersQuery } from "./dossiers.js";
import { renderDossierPage as renderDossierView } from "./dossier-view.js";

const FAVORITES_KEY = "kitn_favorites_v1";
const LEGACY_FAVORITES_KEY = "kitn_favorites";
const MANUAL_ITEMS_KEY = "kitn_manual_items_v1";

function getDynamicReferenceDate() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Africa/Casablanca",
    year: "numeric",
    month: "2-digit",
    day: "2-digit"
  }).formatToParts(new Date());
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));
  return `${values.year}-${values.month}-${values.day}`;
}

const REFERENCE_DATE = getDynamicReferenceDate();

const SPACES = {
  fr: [
    { id: "all", label: "Accueil" },
    { id: "veille", label: "Actualité & veille" },
    { id: "science", label: "Études & recherche" },
    { id: "chiffres", label: "Maroc en chiffres" },
    { id: "bibliotheque", label: "Bibliothèque" },
    { id: "academy", label: "KITN Academy" }
  ],
  ar: [
    { id: "all", label: "الرئيسية" },
    { id: "veille", label: "الأخبار والرصد" },
    { id: "science", label: "الدراسات والبحث" },
    { id: "chiffres", label: "المغرب بالأرقام" },
    { id: "bibliotheque", label: "المكتبة الوثائقية" },
    { id: "academy", label: "أكاديمية KITN" }
  ]
};

const SPACE_DESCRIPTIONS = {
  fr: {
    chiffres: "Explorer les indicateurs nationaux, suivre leur évolution et comparer les régions à partir de données documentées.",
    veille: "Suivre les actualités et les institutions, repérer les évolutions importantes et contrôler la fraîcheur des sources.",
    science: "Retrouver des publications, consulter leurs résumés et DOI, puis explorer les travaux par thème et discipline.",
    bibliotheque: "Consulter rapports, études et documents de référence avec des repères sur leur date, leur source et leur qualité.",
    academy: "Retrouver les ressources pédagogiques, fiches de révision et supports de préparation proposés par KITN Academy.",
  },
  ar: {
    chiffres: "استكشاف المؤشرات الوطنية وتتبع تطورها ومقارنة الجهات انطلاقاً من بيانات موثقة.",
    veille: "متابعة الأخبار والمؤسسات ورصد التحولات المهمة والتحقق من حداثة المصادر.",
    science: "البحث عن المنشورات العلمية وقراءة ملخصاتها ومعرفات DOI واستكشاف الدراسات حسب الموضوع والتخصص.",
    bibliotheque: "الاطلاع على التقارير والدراسات والوثائق المرجعية مع معلومات عن التاريخ والمصدر والجودة.",
    academy: "اكتشاف الموارد التعليمية وملخصات المراجعة ومواد الاستعداد التي تقدمها أكاديمية KITN.",
  }
};
const THEMES = {
  fr: [
    {
      num: "01",
      symbol: "⌘",
      poles: ["institutions_gouvernance"],
      title: "Institutions & gouvernance",
      desc: "Politiques publiques, institutions, administration et réformes.",
      detail: "Analyse des politiques publiques, de l'action administrative, de la décentralisation et de la gouvernance institutionnelle au Maroc.",
      tags: ["Politiques publiques", "Gouvernance", "Administration", "Réformes"]
    },
    {
      num: "02",
      symbol: "◎",
      poles: ["economie_finances_publiques", "societe_developpement_humain"],
      title: "Économie & société",
      desc: "Indicateurs, emploi, développement humain et mutations sociales.",
      detail: "Lecture des dynamiques économiques, chaînes de valeur, finances publiques, développement humain et mutations sociales.",
      tags: ["Économie", "Finances publiques", "Société & développement humain", "Mutations sociales"]
    },
    {
      num: "03",
      symbol: "⊕",
      poles: ["securite_affaires_interieures", "relations_internationales_diplomatie"],
      title: "Sécurité, territoires & géopolitique",
      desc: "Sécurité publique, prévention, territoires, ressources et enjeux stratégiques.",
      detail: "Suivi des affaires intérieures, de la sécurité publique, des dynamiques territoriales et du positionnement stratégique du Maroc.",
      tags: ["Sécurité & affaires intérieures", "Territoires", "Géopolitique", "Ressources"]
    },
    {
      num: "04",
      symbol: "✧",
      poles: ["recherche_scientifique"],
      title: "Recherche & études",
      desc: "Publications académiques, jeux de données et analyses de fond.",
      detail: "Indexation des travaux scientifiques, études sectorielles et données de référence sur le Maroc.",
      tags: ["Publications", "Données", "Études", "Veille"]
    }
  ],
  ar: [
    {
      num: "01",
      symbol: "⌘",
      poles: ["institutions_gouvernance"],
      title: "المؤسسات والحكامة",
      desc: "السياسات العمومية، المؤسسات، الإدارة والإصلاحات.",
      detail: "تحليل السياسات العمومية والعمل الإداري واللامركزية والحكامة المؤسساتية في المغرب.",
      tags: ["السياسات العمومية", "الحكامة", "الإدارة", "الإصلاحات"]
    },
    {
      num: "02",
      symbol: "◎",
      poles: ["economie_finances_publiques", "societe_developpement_humain"],
      title: "الاقتصاد والمجتمع",
      desc: "المؤشرات، الشغل، التنمية البشرية والتحولات الاجتماعية.",
      detail: "قراءة الديناميات الاقتصادية وسلاسل القيمة والمالية العمومية والتنمية البشرية والتحولات الاجتماعية.",
      tags: ["الاقتصاد", "المالية العمومية", "المجتمع والتنمية البشرية", "التحولات الاجتماعية"]
    },
    {
      num: "03",
      symbol: "⊕",
      poles: ["securite_affaires_interieures", "relations_internationales_diplomatie"],
      title: "الأمن والمجالات والجيوسياسة",
      desc: "الأمن العمومي، الوقاية، المجالات الترابية والموارد والقضايا الاستراتيجية.",
      detail: "تتبع الشؤون الداخلية والأمن العمومي والديناميات الترابية والموقع الاستراتيجي للمغرب.",
      tags: ["الأمن والشؤون الداخلية", "المجالات الترابية", "الجيوسياسة", "الموارد"]
    },
    {
      num: "04",
      symbol: "✧",
      poles: ["recherche_scientifique"],
      title: "البحث والدراسات",
      desc: "منشورات أكاديمية، قواعد بيانات وتحليلات معمقة.",
      detail: "فهرسة الأعمال العلمية والدراسات القطاعية والبيانات المرجعية حول المغرب.",
      tags: ["منشورات", "بيانات", "دراسات", "رصد"]
    }
  ]
};

const POLE_LABELS = {
  fr: {
    institutions_gouvernance: "Institutions & gouvernance",
    economie_finances_publiques: "Économie & finances publiques",
    administration_territoriale: "Administration territoriale & développement régional",
    emploi_travail: "Emploi & travail",
    societe_developpement_humain: "Société & développement humain",
    relations_internationales_diplomatie: "Relations internationales & diplomatie",
    relations_internationales_geopolitique: "Relations internationales & géopolitique",
    securite_affaires_interieures: "Sécurité & affaires intérieures",
    recherche_scientifique: "Recherche scientifique"
  },
  ar: {
    institutions_gouvernance: "المؤسسات والحكامة",
    economie_finances_publiques: "الاقتصاد والمالية العمومية",
    administration_territoriale: "الإدارة الترابية والتنمية الجهوية",
    emploi_travail: "الشغل والعمل",
    societe_developpement_humain: "المجتمع والتنمية البشرية",
    relations_internationales_diplomatie: "العلاقات الدولية والدبلوماسية",
    relations_internationales_geopolitique: "العلاقات الدولية والجيوسياسة",
    securite_affaires_interieures: "الأمن والشؤون الداخلية",
    recherche_scientifique: "البحث العلمي"
  }
};

const DOC_TYPES = {
  fr: {
    article_presse: "Article de presse",
    publication_scientifique: "Publication scientifique",
    statistique: "Donnée statistique",
    rapport: "Rapport",
    rapport_institutionnel: "Rapport institutionnel",
    page_institutionnelle: "Page institutionnelle",
    document_juridique: "Document juridique",
    ressource_pedagogique: "Ressource pédagogique"
  },
  ar: {
    article_presse: "مقال صحفي",
    publication_scientifique: "منشور علمي",
    statistique: "معطى إحصائي",
    rapport: "تقرير",
    rapport_institutionnel: "تقرير مؤسساتي",
    page_institutionnelle: "صفحة مؤسساتية",
    document_juridique: "وثيقة قانونية",
    ressource_pedagogique: "مورد تعليمي"
  }
};

const LANG_LABELS = {
  fr: { fr: "Français", ar: "Arabe", en: "Anglais" },
  ar: { fr: "الفرنسية", ar: "العربية", en: "الإنجليزية" }
};

const PRINCIPLES = {
  fr: [
    { num: "01", title: "Vérifier avant de conclure", text: "Croiser les sources académiques, institutionnelles et statistiques avant de retenir un fait." },
    { num: "02", title: "Structurer plutôt qu'empiler", text: "Classer chaque notice par espace, pôle, type de document et date pour retrouver l'essentiel vite." },
    { num: "03", title: "Relier l'analyse au terrain", text: "Lire les transformations du Maroc à travers leurs effets concrets sur l'économie et la société." }
  ],
  ar: [
    { num: "01", title: "التحقق قبل الاستنتاج", text: "مقاطعة المصادر الأكاديمية والمؤسساتية والإحصائية قبل اعتماد أي معطى." },
    { num: "02", title: "الهيكلة بدل التكديس", text: "تصنيف كل مادة حسب الفضاء والقطب ونوع الوثيقة والتاريخ للوصول السريع إلى الجوهر." },
    { num: "03", title: "ربط التحليل بالواقع", text: "قراءة تحولات المغرب عبر آثارها الملموسة على الاقتصاد والمجتمع." }
  ]
};

const COPY = {
  fr: {
    langBtn: "العربية",
    menuBtn: "Menu",
    navThemes: "Thématiques",
    navMethod: "Méthode",
    navResearch: "Espaces & Index",
    backPortalBtn: "← Retour au portail",
    eyebrow: "Observatoire indépendant de veille stratégique, recherche et données sur le Maroc",
    heroTitle: "Comprendre le Maroc. <span>Anticiper</span> ses transformations.",
    heroIntro: "De l'information à la maîtrise : un outil structuré pour la veille stratégique, les publications scientifiques, les indicateurs du Maroc et la bibliothèque documentaire.",
    heroPrimary: "Accéder aux espaces ↗",
    heroSecondary: "Découvrir la méthode →",
    heroNote: "DE L'INFORMATION À LA MAÎTRISE · MAROC",
    card1Top: "01 / MAROC",
    card1Map: "MA",
    card2Top: "KITN / 2026",
    card2Cap: "<strong>Information</strong> → Maîtrise",
    chip: "✦ De l'information à la maîtrise",
    hubTitle: "Accès direct par espace",
    hubSub: "Chaque rubrique dispose de son périmètre, de ses repères et de son filtrage dédié.",
    openSpaceBtn: "Ouvrir l'espace →",
    statTotal: "Notices visibles",
    statScience: "Études & recherche",
    statStats: "Chiffres & données",
    statLibrary: "Bibliothèque & rapports",
    statWatch: "Actualité & veille",
    indexLoading: "Chargement…",
    indexUnavailable: "Données indisponibles",
    themesEyebrow: "Les grands enjeux",
    themesTitle: "Explorer par thématique",
    themesSub: "Des sujets essentiels, organisés pour aller au-delà de l'actualité et comprendre les dynamiques de fond.",
    openPole: "Filtrer les notices de ce pôle →",
    activePoleBanner: "Filtre actif sur le pôle :",
    allPoles: "Tous les pôles",
    allPolesSelect: "Tous les pôles (6)",
    methodEyebrow: "Notre approche",
    methodTitle: "La connaissance commence par une bonne question.",
    methodText: "KITN privilégie la clarté, la vérification, le respect des droits d'auteur et la mise en perspective.",
    researchEyebrow: "Espaces dédiés & Index documentaire",
    researchTitle: "Navigation par espace & notices",
    searchPlaceholder: "Rechercher par titre, auteur, institution, mot-clé, pôle ou résumé...",
    dateFromLabel: "Du",
    dateToLabel: "Au",
    allTypes: "Tous les types",
    allDocLangs: "Toutes langues",
    sortNewest: "Date : plus récent",
    sortOldest: "Date : plus ancien",
    sortScore: "Pertinence : score décroissant",
    resetFilters: "Réinitialiser",
    exportJson: "Exporter JSON",
    savedOnly: "Favoris uniquement",
    saveBtn: "Enregistrer",
    savedBtn: "Enregistré",
    futureOnly: "Dates futures à vérifier uniquement",
    futureBadge: "Date future (à vérifier)",
    unverifiedBadge: "À vérifier",
    archivedBadge: "Archivé",
    noAbstract: "Résumé non fourni par la source.",
    detailsBtn: "Fiche détaillée",
    noResults: "Aucune notice ne correspond à votre recherche ou à cet espace.",
    sourceLink: "Consulter la source ↗",
    pdfLink: "PDF / Texte intégral ↗",
    closeBtn: "Fermer",
    labelAuthor: "Auteurs",
    labelVenue: "Revue / Institution",
    labelKeywords: "Mots-clés",
    labelDate: "Date de publication",
    labelCollected: "Collecté le",
    labelUpdated: "Mis à jour le",
    labelPole: "Pôle",
    labelSpace: "Espace",
    labelStatus: "Statut éditorial",
    labelType: "Type de document",
    labelDocLang: "Langue",
    labelDoi: "DOI",
    labelAnalysis: "Analyse stratégique",
    labelAbstract: "Résumé",
    statusValid: "Vérifié / Publié",
    statusReview: "À vérifier",
    statusArchived: "Archivé",
    validateBtn: "Valider",
    archiveBtn: "Archiver",
    deleteBtn: "Supprimer",
    manualTitle: "Espace d'administration & contributions (synchronisable avec data/manual_contributions.json)",
    manualSub: "Ajoutez, validez, archivez ou supprimez des contenus, puis exportez/importez le JSON pour le synchroniser dans data/manual_contributions.json via Git.",
    manualLabelTitle: "Titre *",
    manualLabelType: "Type",
    manualLabelSpace: "Espace cible",
    manualLabelPole: "Pôle principal",
    manualLabelDate: "Date (YYYY-MM-DD)",
    manualLabelVenue: "Revue / Institution",
    manualLabelKeywords: "Mots-clés (séparés par virgule)",
    manualLabelUrl: "Lien source (URL)",
    manualLabelPdf: "Lien PDF / Texte intégral (URL)",
    manualLabelResume: "Résumé / Note",
    manualLabelAnalysis: "Analyse stratégique (optionnel)",
    manualAddBtn: "Publier dans la base locale",
    manualExportBtn: "Exporter contributions JSON",
    manualImportBtn: "Importer JSON",
    manualClearBtn: "Vider contributions locales",
    manualAddedMsg: "Contribution enregistrée localement et intégrée dans l'index.",
    manualImportedMsg: "Contributions JSON importées avec succès.",
    manualInvalidJsonMsg: "Fichier JSON invalide : attendu { \"items\": [...] } ou [...].",
    manualStorageErrorMsg: "Enregistrement impossible : le stockage du navigateur est indisponible ou saturé.",
    footerCopy: "© 2026 KITN — De l'information à la maîtrise."
  },
  ar: {
    langBtn: "Français",
    menuBtn: "القائمة",
    navThemes: "المحاور",
    navMethod: "المنهجية",
    navResearch: "الفضاءات والفهرس",
    backPortalBtn: "العودة إلى البوابة →",
    eyebrow: "مرصد مستقل للرصد الاستراتيجي والبحث والبيانات حول المغرب",
    heroTitle: "فهم المغرب. <span>واستشراف</span> تحولاته.",
    heroIntro: "من المعلومة إلى التمكن: أداة مهيكلة للرصد الاستراتيجي والمنشورات العلمية والمؤشرات المغربية والمكتبة الوثائقية.",
    heroPrimary: "الولوج إلى الفضاءات ↗",
    heroSecondary: "اكتشف المنهجية ←",
    heroNote: "من المعلومة إلى التمكن · المغرب",
    card1Top: "01 / المغرب",
    card1Map: "MA",
    card2Top: "KITN / 2026",
    card2Cap: "<strong>المعلومة</strong> ← التمكن",
    chip: "✦ من المعلومة إلى التمكن",
    hubTitle: "وصول مباشر حسب الفضاء",
    hubSub: "لكل فضاء اختصاصه ومعالمه وآليات التصفية الخاصة به.",
    openSpaceBtn: "فتح الفضاء ←",
    statTotal: "المواد المتاحة",
    statScience: "الدراسات والبحث",
    statStats: "الأرقام والبيانات",
    statLibrary: "المكتبة والتقارير",
    statWatch: "الأخبار والرصد",
    indexLoading: "جارٍ تحميل البيانات…",
    indexUnavailable: "البيانات غير متاحة",
    themesEyebrow: "القضايا الكبرى",
    themesTitle: "الاستكشاف حسب المحور",
    themesSub: "مواضيع أساسية منظمة لتجاوز الأخبار اليومية وفهم الديناميات العميقة.",
    openPole: "تصفية المواد حسب هذا القطب ←",
    activePoleBanner: "تصفية نشطة حسب القطب:",
    allPoles: "كل الأقطاب",
    allPolesSelect: "كل الأقطاب (6)",
    methodEyebrow: "مقاربتنا",
    methodTitle: "المعرفة تبدأ بسؤال جيد.",
    methodText: "تُقدّم KITN الوضوح والتحقق واحترام حقوق النشر والربط السياقي.",
    researchEyebrow: "الفضاءات المتخصصة والفهرس الوثائقي",
    researchTitle: "التنقل حسب الفضاء والمواد",
    searchPlaceholder: "ابحث بالعنوان أو المؤلف أو المؤسسة أو الكلمات المفتاحية أو القطب...",
    dateFromLabel: "من",
    dateToLabel: "إلى",
    allTypes: "كل الأنواع",
    allDocLangs: "كل اللغات",
    sortNewest: "التاريخ: الأحدث",
    sortOldest: "التاريخ: الأقدم",
    sortScore: "الملاءمة: الأعلى أولاً",
    resetFilters: "إعادة الضبط",
    exportJson: "تصدير JSON",
    savedOnly: "المحفوظات فقط",
    saveBtn: "حفظ",
    savedBtn: "محفوظ",
    futureOnly: "التواريخ المستقبلية للمراجعة فقط",
    futureBadge: "تاريخ مستقبلي (للمراجعة)",
    unverifiedBadge: "للمراجعة",
    archivedBadge: "مؤرشف",
    noAbstract: "الملخص غير متوفر في المصدر.",
    detailsBtn: "بطاقة تفصيلية",
    noResults: "لا توجد مواد مطابقة لبحثك أو لهذا الفضاء.",
    sourceLink: "عرض المصدر ↗",
    pdfLink: "ملف PDF / النص الكامل ↗",
    closeBtn: "إغلاق",
    labelAuthor: "المؤلفون",
    labelVenue: "المجلة / المؤسسة",
    labelKeywords: "الكلمات المفتاحية",
    labelDate: "تاريخ النشر",
    labelCollected: "تاريخ الجمع",
    labelUpdated: "تاريخ التحديث",
    labelPole: "القطب",
    labelSpace: "الفضاء",
    labelStatus: "الحالة التحريرية",
    labelType: "نوع الوثيقة",
    labelDocLang: "اللغة",
    labelScore: "النتيجة",
    labelDoi: "المعرّف DOI",
    labelAnalysis: "تحليل استراتيجي",
    labelAbstract: "الملخص",
    statusValid: "متحقق منه / منشور",
    statusReview: "للمراجعة",
    statusArchived: "مؤرشف",
    validateBtn: "اعتماد",
    archiveBtn: "أرشفة",
    deleteBtn: "حذف",
    manualTitle: "فضاء الإدارة والمساهمات (متزامن مع data/manual_contributions.json)",
    manualSub: "أضف أو اعتمد أو أرشف أو احذف المحتويات ثم صدّر أو استورد JSON لمزامنته مع data/manual_contributions.json عبر Git.",
    manualLabelTitle: "العنوان *",
    manualLabelType: "النوع",
    manualLabelSpace: "الفضاء المستهدف",
    manualLabelPole: "القطب الرئيسي",
    manualLabelDate: "التاريخ (YYYY-MM-DD)",
    manualLabelVenue: "المجلة / المؤسسة",
    manualLabelKeywords: "الكلمات المفتاحية (مفصولة بفاصلة)",
    manualLabelUrl: "رابط المصدر (URL)",
    manualLabelPdf: "رابط PDF / النص الكامل (URL)",
    manualLabelResume: "الملخص / ملاحظة",
    manualLabelAnalysis: "تحليل استراتيجي (اختياري)",
    manualAddBtn: "نشر في القاعدة المحلية",
    manualExportBtn: "تصدير المساهمات JSON",
    manualImportBtn: "استيراد JSON",
    manualClearBtn: "مسح المساهمات المحلية",
    manualAddedMsg: "تم تسجيل المساهمة محلياً وإدراجها في الفهرس.",
    manualImportedMsg: "تم استيراد المساهمات JSON بنجاح.",
    manualInvalidJsonMsg: "ملف JSON غير صالح: المتوقع { \"items\": [...] } أو [...].",
    manualStorageErrorMsg: "تعذر الحفظ: تخزين المتصفح غير متاح أو ممتلئ.",
    footerCopy: "© 2026 KITN — من المعلومة إلى التمكن."
  }
};

function loadJsonStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    const parsed = raw ? JSON.parse(raw) : fallback;
    return Array.isArray(parsed) ? parsed : fallback;
  } catch {
    return fallback;
  }
}

function saveJsonStorage(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

function normalizeTitleKey(title) {
  return String(title || "")
    .toLowerCase()
    .replaceAll(/[^\p{L}\p{N}\s]+/gu, " ")
    .replaceAll(/\s+/g, " ")
    .trim();
}

function normalizeUrlKey(url) {
  if (!url) return "";
  try {
    const u = new URL(String(url).trim());
    return `${u.hostname.toLowerCase()}${u.pathname.replace(/\/+$/, "").toLowerCase()}`;
  } catch {
    return String(url).trim().toLowerCase();
  }
}

function getDedupeKeys(item) {
  const keys = [];
  if (item.id) keys.push(`id:${String(item.id).trim().toLowerCase()}`);
  if (item.doi) {
    const d = String(item.doi)
      .trim()
      .toLowerCase()
      .replace(/^https?:\/\/(dx\.)?doi\.org\//, "");
    if (d) keys.push(`doi:${d}`);
  }
  const normUrl = normalizeUrlKey(item.url_publication);
  if (normUrl) keys.push(`url:${normUrl}`);
  const normTitle = normalizeTitleKey(item.titre_original);
  const datePrefix = String(item.date_publication || "").slice(0, 10);
  if (normTitle) keys.push(`title:${normTitle}|${datePrefix}`);
  return keys;
}

function getItemKey(item) {
  return getDedupeKeys(item)[0] || String(item.titre_original || "");
}

function resolveItemSpace(item) {
  const t = String(item?.type_document || "").toLowerCase();
  const p = String(item?.pole || "").toLowerCase();
  if (t === "ressource_pedagogique") return "academy";
  if (item?.espace) return String(item.espace);
  if (t === "publication_scientifique" || p === "recherche_scientifique") return "science";
  if (t === "statistique") return "chiffres";
  if (["rapport", "rapport_institutionnel", "document_juridique"].includes(t)) return "bibliotheque";
  return "veille";
}

function getInitialLanguage() {
  const requestedLanguage = new URLSearchParams(window.location.search).get("lang");
  try {
    if (requestedLanguage === "ar") {
      localStorage.setItem("kitn_language", "ar");
      return "ar";
    }
    if (requestedLanguage === "fr") {
      localStorage.removeItem("kitn_language");
      return "fr";
    }
    return localStorage.getItem("kitn_language") === "ar" ? "ar" : "fr";
  } catch {
    return requestedLanguage === "ar" ? "ar" : "fr";
  }
}

let lang = getInitialLanguage();
let activeSpace = "all";
let mobileMenuOpen = false;
let mobileOpenSubmenu = "";
let selectedThemeIndex = 0;
let selectedPolesFilter = null;
let activePoleLabel = "";
let selectedSinglePoleFilter = "";
let selectedTypeFilter = "";
let selectedValidationStatusFilter = "";
let selectedDocLangFilter = "";
let dateFromFilter = "";
let dateToFilter = "";
let sortOrder = "newest";
let selectedPrincipleIndex = 0;
let searchQuery = "";
let scienceAuthorFilter = "";
let scienceDisciplineFilter = "";
let scienceYearFilter = "";
let futureDatesOnly = false;
let favoritesOnly = false;
let resultsPage = 1;
let lastResultsFilterKey = "";
const RESULTS_PAGE_SIZE = 24;
const legacyFavorites = loadJsonStorage(LEGACY_FAVORITES_KEY, []);
let favorites = normalizeFavoriteEntries(
  loadJsonStorage(FAVORITES_KEY, []),
  legacyFavorites
);
if (legacyFavorites.length && saveJsonStorage(FAVORITES_KEY, favorites)) {
  try { localStorage.removeItem(LEGACY_FAVORITES_KEY); } catch { /* The canonical copy is already safe. */ }
}
let manualItems = loadJsonStorage(MANUAL_ITEMS_KEY, []);
let statusOverrides = {};
let activeModalItem = null;
let modalReturnFocus = null;
let activeArticleId = null;
let activeDossierId = null;
let remoteItems = [];
let indexItems = [];
let indexLoading = true;
let indexLoadFailed = false;
let statisticsData = null;
let regionalStatisticsData = null;
let statisticsLoading = false;
let statisticsLoaded = false;
let statisticsLoadFailed = false;
let regionalStatisticsLoading = false;
let regionalStatisticsLoaded = false;
let regionalStatisticsLoadFailed = false;
let regionalIndicatorCode = "HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT";
let regionalPriorityMode = "core";
let regionalResidenceScope = "all";
let statisticsCategory = "all";
let statisticsPriorityMode = "core";
let statisticsSearch = "";
let statisticsRange = "all";
let statisticsView = "national";
let statisticsPage = 1;
const STATISTICS_PAGE_SIZE = 24;

function escapeHtml(str = "") {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function isSafeHttpUrl(url) {
  return Boolean(safeExternalUrl(url));
}

function getDoiUrl(doi) {
  const value = String(doi || "").trim().replace(/^https?:\/\/(dx\.)?doi\.org\//i, "");
  if (!/^10\.\d{4,9}\/\S+$/i.test(value)) return "";
  return "https://doi.org/" + value.split("/").map(encodeURIComponent).join("/");
}

function isFutureDate(item) {
  if (item && item.date_anomalie === true) return true;
  if (item && item.date_statut === "date_future_a_verifier") return true;
  const clean = String(item?.date_publication || "").slice(0, 10);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(clean)) return false;
  return clean > REFERENCE_DATE;
}

function matchesDateRange(item) {
  if (!dateFromFilter && !dateToFilter) return true;
  const rawDate = String(item?.date_publication || "").trim();
  if (!rawDate) return false;
  const comparable = rawDate.slice(0, 10);
  if (dateFromFilter && comparable < dateFromFilter) return false;
  if (dateToFilter && comparable > dateToFilter) return false;
  return true;
}

function formatPole(poleCode) {
  if (!poleCode) return "";
  return POLE_LABELS[lang]?.[poleCode] || poleCode;
}

function formatDocType(type) {
  if (!type) return "";
  return DOC_TYPES[lang]?.[type] || type;
}


function formatDocLang(code) {
  if (!code) return "";
  return LANG_LABELS[lang]?.[code] || code.toUpperCase();
}

function getEffectiveStatus(item) {
  const k = getItemKey(item);
  if (statusOverrides[k]) return statusOverrides[k];
  return item.statut_validation || "valide";
}

function setItemStatus(item, nextStatus) {
  const k = getItemKey(item);
  if (!k) return;
  if (item.origine === "manuel" || String(item.id || "").startsWith("kitn_manual_")) {
    const nextManualItems = manualItems.map((m) => (getItemKey(m) === k ? { ...m, statut_validation: nextStatus } : m));
    if (!saveJsonStorage(MANUAL_ITEMS_KEY, nextManualItems)) return;
    manualItems = nextManualItems;
  }
  statusOverrides[k] = nextStatus;
  rebuildCombinedIndex();
  renderResults();
  if (activeModalItem && getItemKey(activeModalItem) === k) {
    activeModalItem = { ...activeModalItem, statut_validation: nextStatus };
    renderModal();
  }
}

function deleteManualItem(item) {
  const k = getItemKey(item);
  const nextManualItems = manualItems.filter((m) => getItemKey(m) !== k);
  if (!saveJsonStorage(MANUAL_ITEMS_KEY, nextManualItems)) return;
  manualItems = nextManualItems;
  rebuildCombinedIndex();
  renderResults();
  if (activeModalItem && getItemKey(activeModalItem) === k) {
    activeModalItem = null;
    renderModal();
  }
}

function rebuildCombinedIndex() {
  const seen = new Set();
  const merged = [];
  for (const item of [...manualItems, ...remoteItems]) {
    if (item?.source_id === "emploi_public_maroc" || item?.type_document === "concours" || item?.concours) continue;
    const keys = getDedupeKeys(item);
    if (!keys.length || keys.some((k) => seen.has(k))) continue;
    keys.forEach((k) => seen.add(k));
    const st = statusOverrides[keys[0]] || item.statut_validation || "valide";
    merged.push({ ...item, statut_validation: st });
  }
  indexItems = merged;
}

function matchesSpace(item, space) {
  if (!space || space === "all") return true;
  if (space === "contribuer") return item.origine === "manuel" || String(item.id || "").startsWith("kitn_manual_");
  const itemSpace = resolveItemSpace(item);
  return itemSpace === space;
}

function toggleFavorite(item) {
  const key = getFavoriteStorageKey(item?.id) || getItemKey(item);
  if (!key) return;
  const isSaved = hasFavorite(favorites, item?.id) || favorites.includes(key);
  const nextFavorites = isSaved
    ? (item?.id ? removeFavorite(favorites, item.id) : favorites.filter((entry) => entry !== key))
    : [...favorites, key];
  if (!saveJsonStorage(FAVORITES_KEY, nextFavorites)) return;
  favorites = nextFavorites;
  renderResults();
}

function resetAllFilters() {
  activeSpace = "all";
  selectedPolesFilter = null;
  activePoleLabel = "";
  selectedSinglePoleFilter = "";
  selectedTypeFilter = "";
  selectedValidationStatusFilter = "";
  selectedDocLangFilter = "";
  dateFromFilter = "";
  dateToFilter = "";
  sortOrder = "newest";
  searchQuery = "";
  scienceAuthorFilter = "";
  scienceDisciplineFilter = "";
  scienceYearFilter = "";
  futureDatesOnly = false;
  favoritesOnly = false;
  render();
}

function getFilteredItems() {
  const q = searchQuery.trim();
  const authorQuery = scienceAuthorFilter.trim();
  const disciplineQuery = scienceDisciplineFilter.trim();
  const list = indexItems.filter((item) => {
    if (selectedValidationStatusFilter !== "archive" && !matchesSpace(item, activeSpace)) return false;
    if (selectedValidationStatusFilter && item.statut_validation !== selectedValidationStatusFilter) return false;
    if (activeSpace === "science") {
      const authorsForFilter = Array.isArray(item.auteurs) ? item.auteurs.join(" ") : "";
      const disciplineText = [
        ...(Array.isArray(item.mots_cles) ? item.mots_cles : []),
        item.pole || "",
        item.revue_ou_institution || "",
        item.titre_original || "",
        item.resume_fr || "",
        item.resume || ""
      ].join(" ");
      if (authorQuery && !matchesSearchQuery(authorsForFilter, authorQuery)) return false;
      if (disciplineQuery && !matchesSearchQuery(disciplineText, disciplineQuery)) return false;
      if (scienceYearFilter && String(item.date_publication || "").slice(0, 4) !== scienceYearFilter) return false;
    }
    const matchesThemePoles = !selectedPolesFilter || selectedPolesFilter.includes(item.pole);
    if (!matchesThemePoles) return false;
    if (selectedSinglePoleFilter && item.pole !== selectedSinglePoleFilter) return false;
    if (selectedTypeFilter && item.type_document !== selectedTypeFilter) return false;
    if (selectedDocLangFilter && item.langue_originale !== selectedDocLangFilter) return false;
    if (!matchesDateRange(item)) return false;
    if (futureDatesOnly) {
      if (!isFutureDate(item)) return false;
    } else if (isFutureDate(item)) {
      return false;
    }
    if (favoritesOnly && !hasFavorite(favorites, item?.id) && !favorites.includes(getItemKey(item))) return false;
    if (!q) return true;

    const searchable = [
      item.titre_original || "",
      ...(Array.isArray(item.auteurs) ? item.auteurs : []),
      item.revue_ou_institution || "",
      item.source_nom || "",
      item.doi || "",
      ...(Array.isArray(item.mots_cles) ? item.mots_cles : []),
      item.pole || "",
      formatPole(item.pole),
      item.type_document || "",
      formatDocType(item.type_document),
      item.resume_fr || "",
      item.resume || "",
      item.analyse_strategique || ""
    ].join(" ");
    return matchesSearchQuery(searchable, q);
  });

  return list.sort((a, b) => {
    if (sortOrder === "score") {
      return (Number(b.score_pertinence) || 0) - (Number(a.score_pertinence) || 0);
    }
    const da = String(a.date_publication || "");
    const db = String(b.date_publication || "");
    return sortOrder === "oldest" ? da.localeCompare(db) : db.localeCompare(da);
  });
}

function exportJsonPayload(items, filename) {
  const payload = {
    exported_at: new Date().toISOString(),
    total: items.length,
    items
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}


function formatStatisticValue(indicator, value) {
  if (!isFiniteStatisticValue(value)) return "—";
  const { divisor, precision } = normalizeStatisticFormatting(indicator);
  const scaled = Number(value) / divisor;
  return new Intl.NumberFormat(lang === "ar" ? "ar-MA" : "fr-MA", {
    minimumFractionDigits: precision,
    maximumFractionDigits: precision
  }).format(scaled);
}

function renderStatisticsDashboard() {
  const allIndicators = Array.isArray(statisticsData?.indicators) ? statisticsData.indicators : [];
  const coreIndicators = getCoreStatistics(allIndicators);
  const normalizedSearch = normalizeSearchText(statisticsSearch);
  // A search should always cover the full catalogue, even while the default
  // screen remains curated to the core indicators.
  const effectivePriorityMode = normalizedSearch ? "all" : statisticsPriorityMode;
  const displayedIndicators = effectivePriorityMode === "core" ? coreIndicators : allIndicators;
  const isAr = lang === "ar";
  const categoryLabels = {
    economie_finances_publiques: isAr ? "الاقتصاد والمالية العمومية" : "Économie & finances publiques",
    societe_developpement_humain: isAr ? "المجتمع والتنمية البشرية" : "Société & développement humain"
  };
  const totalObservations = countValidStatisticObservations(allIndicators);
  const sourceCount = new Set(allIndicators.map((item) => item.source_name).filter(Boolean)).size;
  const overview = `
    <div class="stats-overview" aria-label="${isAr ? "ملخص البيانات" : "Aperçu des données"}">
      <article class="stats-overview-card"><span>${isAr ? "مؤشرات متاحة" : "Indicateurs disponibles"}</span><strong>${allIndicators.length.toLocaleString(isAr ? "ar-MA" : "fr-MA")}</strong></article>
      <article class="stats-overview-card"><span>${isAr ? "ملاحظات تاريخية" : "Observations historiques"}</span><strong>${totalObservations.toLocaleString(isAr ? "ar-MA" : "fr-MA")}</strong></article>
      <article class="stats-overview-card"><span>${isAr ? "مصادر مسماة" : "Sources identifiées"}</span><strong>${sourceCount.toLocaleString(isAr ? "ar-MA" : "fr-MA")}</strong></article>
    </div>`;
  const heading = isAr ? "المؤشرات الاقتصادية والاجتماعية للمغرب" : "Indicateurs économiques et sociaux du Maroc";
  const intro = isAr
    ? "المؤشرات الأساسية أولاً، مع إمكانية استكشاف الكتالوج الكامل."
    : "Les indicateurs essentiels d’abord, avec accès au catalogue complet.";
  const viewTabs = `
    <div class="stats-view-tabs" role="tablist" aria-label="${isAr ? "نوع البيانات الإحصائية" : "Vue des données statistiques"}">
      <button type="button" class="stats-view-tab ${statisticsView === "national" ? "is-active" : ""}" data-stat-view="national" aria-pressed="${statisticsView === "national"}">${isAr ? "المؤشرات الوطنية" : "Indicateurs nationaux"}</button>
      <button type="button" class="stats-view-tab ${statisticsView === "regional" ? "is-active" : ""}" data-stat-view="regional" aria-pressed="${statisticsView === "regional"}">${isAr ? "المقارنة الجهوية" : "Comparaison régionale"}</button>
    </div>`;
  if (statisticsView === "regional") {
    return `${viewTabs}${renderRegionalStatisticsDashboard()}`;
  }
  const empty = isAr ? "ستظهر البيانات الإحصائية بعد عملية الجمع القادمة." : "Les données statistiques seront disponibles après la prochaine collecte.";
  const priorityControls = `
    <div class="stats-filter-group" role="group" aria-label="${isAr ? "مستوى المؤشرات" : "Niveau de détail"}">
      <button type="button" class="stats-filter-btn ${effectivePriorityMode === "core" ? "is-active" : ""}" data-stat-priority="core" aria-pressed="${effectivePriorityMode === "core"}">${isAr ? "المؤشرات الأساسية" : "Indicateurs essentiels"}</button>
      <button type="button" class="stats-filter-btn ${effectivePriorityMode === "all" ? "is-active" : ""}" data-stat-priority="all" aria-pressed="${effectivePriorityMode === "all"}">${isAr ? "كل المؤشرات" : "Tout le catalogue"}</button>
    </div>`;
  const filteredIndicators = displayedIndicators.filter((indicator) => {
    const category = getStatisticsCategory(indicator);
    if (statisticsCategory === "unclassified" ? Boolean(category) : statisticsCategory !== "all" && category !== statisticsCategory) return false;
    if (!normalizedSearch) return true;
    const searchable = normalizeSearchText([indicator.label_fr, indicator.label_ar, getLocalizedStatisticField(indicator, "label", "ar"), indicator.description_fr, indicator.description_ar, getLocalizedStatisticField(indicator, "description", "ar"), indicator.source_name, indicator.unit_fr, indicator.unit_ar, getLocalizedStatisticField(indicator, "unit", "ar"), indicator.indicator_code].filter(Boolean).join(" "));
    return searchable.includes(normalizedSearch);
  });
  const categoryControls = [
    { id: "all", label: isAr ? "جميع المؤشرات" : "Tous les indicateurs" },
    { id: "economie_finances_publiques", label: categoryLabels.economie_finances_publiques },
    { id: "societe_developpement_humain", label: categoryLabels.societe_developpement_humain },
    { id: "unclassified", label: isAr ? "غير مصنفة" : "À classer" }
  ];
  const rangeControls = [
    { id: "5", label: isAr ? "5 سنوات" : "5 ans" },
    { id: "10", label: isAr ? "10 سنوات" : "10 ans" },
    { id: "all", label: isAr ? "كامل السلسلة" : "Toute la série" }
  ];
  const controls = `
    <div class="stats-controls">
      <label class="stats-search-wrap"><span>${isAr ? "البحث في المؤشرات" : "Rechercher un indicateur"}</span><input type="search" data-stat-search value="${escapeHtml(statisticsSearch)}" placeholder="${isAr ? "مثلاً: البطالة، السكان، التضخم..." : "Ex. : chômage, population, inflation…"}" autocomplete="off"></label>
      ${priorityControls}
      <div class="stats-filter-group" role="group" aria-label="${isAr ? "تصنيف المؤشرات" : "Filtrer les indicateurs"}">
        ${categoryControls.map((item) => `<button type="button" class="stats-filter-btn ${statisticsCategory === item.id ? "is-active" : ""}" data-stat-category="${item.id}" aria-pressed="${statisticsCategory === item.id}">${escapeHtml(item.label)}</button>`).join("")}
      </div>
      <div class="stats-filter-group stats-range-group" role="group" aria-label="${isAr ? "الفترة الزمنية" : "Période historique"}">
        ${rangeControls.map((item) => `<button type="button" class="stats-filter-btn ${statisticsRange === item.id ? "is-active" : ""}" data-stat-range="${item.id}" aria-pressed="${statisticsRange === item.id}">${escapeHtml(item.label)}</button>`).join("")}
      </div>
    </div>`;
  if (!allIndicators.length) {
    const emptyState = statisticsLoading
      ? (isAr ? "جارٍ تحميل المؤشرات والبيانات التاريخية..." : "Chargement des indicateurs et des séries historiques…")
      : statisticsLoadFailed
        ? (isAr ? "تعذر تحميل ملف المؤشرات. تحقق من الاتصال ثم أعد المحاولة." : "Le fichier des indicateurs n’a pas pu être chargé. Vérifiez la connexion puis réessayez.")
        : empty;
    const retry = statisticsLoadFailed
      ? `<button type="button" class="stats-filter-btn" data-stat-retry>${isAr ? "إعادة المحاولة" : "Réessayer"}</button>`
      : "";
    return `${viewTabs}<section class="stats-dashboard"><div class="stats-heading"><div><span class="mini-label">${isAr ? "بيانات رسمية" : "DONNÉES OFFICIELLES"}</span><h3>${heading}</h3><p>${intro}</p></div></div><p class="empty-results">${emptyState}</p>${retry}</section>`;
  }
  if (!filteredIndicators.length && statisticsPriorityMode === "core" && !normalizedSearch && statisticsCategory === "all") {
    const noCoreMessage = isAr
      ? "لم يتم التعرف تلقائياً على مؤشرات أساسية في هذه النسخة. يمكنك استكشاف الكتالوج الكامل."
      : "Aucun indicateur essentiel n’a été reconnu automatiquement dans ce jeu de données. Vous pouvez consulter le catalogue complet."; 
    return `${viewTabs}<section class="stats-dashboard"><div class="stats-heading"><div><span class="mini-label">${isAr ? "بيانات رسمية" : "DONNÉES OFFICIELLES"}</span><h3>${heading}</h3><p>${intro}</p></div></div><div class="stats-controls">${priorityControls}</div><p class="empty-results">${noCoreMessage}</p></section>`;
  }
  const statisticsPageCount = Math.ceil(filteredIndicators.length / STATISTICS_PAGE_SIZE);
  statisticsPage = statisticsPageCount
    ? Math.min(Math.max(1, statisticsPage), statisticsPageCount)
    : 1;
  const pageStart = filteredIndicators.length ? (statisticsPage - 1) * STATISTICS_PAGE_SIZE + 1 : 0;
  const pageEnd = Math.min(statisticsPage * STATISTICS_PAGE_SIZE, filteredIndicators.length);
  const visibleIndicators = filteredIndicators.slice(pageStart - 1, pageEnd);
  const cards = visibleIndicators.map((indicator) => {
    const allHistory = Array.isArray(indicator.history) ? indicator.history : [];
    const referenceDate = statisticsData?.generated_at;
    const validHistory = filterStatisticsHistory(allHistory, "all", referenceDate);
    const numericHistory = validHistory.filter((point) => isFiniteStatisticValue(point?.value));
    const history = filterStatisticsHistory(validHistory, statisticsRange, referenceDate);
    const numericRangeHistory = history.filter((point) => isFiniteStatisticValue(point?.value));
    const validLatest = filterStatisticsHistory(indicator.latest ? [indicator.latest] : [], "all", referenceDate)
      .find((point) => isFiniteStatisticValue(point?.value)) || null;
    const validPrevious = filterStatisticsHistory(indicator.previous ? [indicator.previous] : [], "all", referenceDate)
      .find((point) => isFiniteStatisticValue(point?.value)) || null;
    const latest = numericHistory.at(-1) || validLatest;
    const previous = numericHistory.length > 1 ? numericHistory.at(-2) : validPrevious;
    const latestNumeric = Number(latest?.value);
    const previousNumeric = Number(previous?.value);
    const hasComparableValues = Boolean(
      latest && previous && isFiniteStatisticValue(latest.value) && isFiniteStatisticValue(previous.value)
    );
    const delta = hasComparableValues
      ? (indicator.change_mode === "absolute"
          ? latestNumeric - previousNumeric
          : (previousNumeric !== 0
              ? ((latestNumeric - previousNumeric) / Math.abs(previousNumeric)) * 100
              : null))
      : null;
    const numericValues = numericRangeHistory.map((point) => Number(point.value));
    const min = numericValues.length ? Math.min(...numericValues) : 0;
    const max = numericValues.length ? Math.max(...numericValues) : 1;
    const range = max - min || Math.max(Math.abs(max) * 0.08, 1);
    const coords = numericRangeHistory.map((point, index) => {
      const x = numericRangeHistory.length <= 1 ? 50 : 6 + (index / (numericRangeHistory.length - 1)) * 88;
      const y = 49 - ((Number(point.value) - min) / range) * 38;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(" ");
    const lastPoint = coords ? coords.split(" ").at(-1).split(",") : ["50","49"];
    const label = isAr ? getLocalizedStatisticField(indicator, "label", "ar") : indicator.label_fr;
    const description = isAr ? getLocalizedStatisticField(indicator, "description", "ar") : indicator.description_fr;
    const methodologyNote = isAr
      ? (indicator.methodology_note_ar || indicator.methodology_note_fr)
      : indicator.methodology_note_fr;
    const unit = isAr ? getLocalizedStatisticField(indicator, "unit", "ar") : indicator.unit_fr;
    const deltaPrecision = Number.isInteger(indicator.precision) ? indicator.precision : 1;
    const formattedDelta = delta === null ? "" : new Intl.NumberFormat(isAr ? "ar-MA" : "fr-MA", {maximumFractionDigits:deltaPrecision}).format(delta);
    const comparisonLabel = getStatisticComparisonLabel(indicator, isAr ? "ar" : "fr");
    const changeUnit = indicator.change_mode === "absolute" ? (indicator.change_unit || "") : "%";
    const changeText = delta === null ? (isAr ? "لا توجد مقارنة سابقة" : "Pas de comparaison précédente")
      : `${delta > 0 ? "+" : ""}${formattedDelta}${changeUnit ? ` ${changeUnit}` : ""} ${comparisonLabel}`;
    const sourceUrl = isSafeHttpUrl(indicator.source_url) ? indicator.source_url : "";
    const sourceLabel = indicator.source_name || (isAr ? "مصدر مؤسساتي غير محدد" : "Source institutionnelle non précisée");
    const collectionDate = indicator.last_successful_collection_at
      ? String(indicator.last_successful_collection_at).slice(0, 10)
      : "";
    const collectionLabel = collectionDate
      ? (isAr
          ? (indicator.collection_status === "carried_forward" ? "آخر جمع معروف" : "تاريخ الجمع")
          : (indicator.collection_status === "carried_forward" ? "dernière collecte connue" : "collectée le"))
      : "";
    const freshnessNote = getStatisticFreshnessNote(indicator, isAr ? "ar" : "fr");
    const historyRows = history.map((point) => `
      <tr><th scope="row">${escapeHtml(String(point.year))}</th><td>${escapeHtml(formatStatisticValue(indicator, point.value))} ${escapeHtml(unit || "")}</td></tr>
    `).join("");
    const chartTitle = isAr ? "التطور التاريخي للمؤشر" : "Évolution historique de l'indicateur";
    return `
      <article class="stat-card">
        <div class="stat-card-top"><span>${escapeHtml(label)}</span><span class="stat-year">${isAr ? "الفترة المرجعية" : "Période de référence"} : ${escapeHtml(String(latest?.year || "—"))}</span></div>
        <div class="stat-value">${escapeHtml(latest ? formatStatisticValue(indicator, latest.value) : "—")}<small>${escapeHtml(unit || "")}</small></div>
        <p class="stat-description">${escapeHtml(description || "")}</p>
        ${methodologyNote ? `<p class="stat-methodology-note">${escapeHtml(methodologyNote)}</p>` : ""}
        <div class="stat-trend"><span>${escapeHtml(changeText)}</span></div>
        <svg class="stat-sparkline" viewBox="0 0 100 64" role="img" aria-label="${escapeHtml(chartTitle)}">
          <line x1="5" y1="11" x2="95" y2="11" class="stat-chart-grid"></line>
          <line x1="5" y1="30" x2="95" y2="30" class="stat-chart-grid"></line>
          <line x1="5" y1="49" x2="95" y2="49" class="stat-chart-grid"></line>
          ${coords ? `<polyline points="${coords}" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"></polyline><circle cx="${lastPoint[0]}" cy="${lastPoint[1]}" r="3" fill="currentColor"></circle>` : ""}
        </svg>
        <div class="stat-chart-years"><span>${history.length ? escapeHtml(String(history[0].year)) : "—"}</span><span>${history.length ? escapeHtml(String(history[history.length - 1].year)) : "—"}</span></div>
        <details class="stat-history">
          <summary>${isAr ? "عرض البيانات التاريخية" : "Voir les valeurs historiques"}</summary>
          <div class="stat-history-table-wrap"><table class="stat-history-table"><tbody>${historyRows}</tbody></table></div>
        </details>
        <div class="stat-card-foot"><span>${escapeHtml(sourceLabel)}${indicator.last_updated ? ` · ${isAr ? "آخر تحديث معلن من المصدر" : "mise à jour déclarée par la source"} ${escapeHtml(indicator.last_updated)}` : ""}${collectionDate ? ` · ${collectionLabel} ${escapeHtml(collectionDate)}` : freshnessNote ? ` · ${escapeHtml(freshnessNote)}` : ""}</span>${sourceUrl ? `<a href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">${isAr ? "السلسلة الأصلية" : "Série originale"} ↗</a>` : ""}</div>
      </article>`;
  }).join("");
  const updateDate = statisticsData.generated_at ? String(statisticsData.generated_at).slice(0,10) : "";
  const emptyFiltered = isAr ? "لا توجد مؤشرات في هذا التصنيف." : "Aucun indicateur dans cette catégorie.";
  const statisticsPagination = statisticsPageCount > 1
    ? `<nav class="stats-pagination" aria-label="${isAr ? "التنقل بين المؤشرات" : "Pagination des indicateurs"}">
        <button type="button" class="stats-filter-btn" data-stat-page="${statisticsPage - 1}" ${statisticsPage <= 1 ? "disabled" : ""}>${isAr ? "السابق" : "Précédent"}</button>
        <span aria-live="polite">${isAr ? "صفحة" : "Page"} <strong>${statisticsPage}</strong> / ${statisticsPageCount}</span>
        <button type="button" class="stats-filter-btn" data-stat-page="${statisticsPage + 1}" ${statisticsPage >= statisticsPageCount ? "disabled" : ""}>${isAr ? "التالي" : "Suivant"}</button>
      </nav>`
    : "";
  return `
    ${viewTabs}
    <section class="stats-dashboard">
      ${overview}
      <div class="stats-heading"><div><span class="mini-label">${isAr ? "بيانات رسمية" : "DONNÉES OFFICIELLES"}</span><h3>${heading}</h3><p>${intro}</p></div><span class="stats-updated">${isAr ? "تاريخ إنشاء ملف البيانات" : "Fichier statistique généré le"} : ${escapeHtml(updateDate)}</span></div>
      ${controls}
      <div class="stats-results-meta">${isAr ? "المؤشرات المعروضة" : "Indicateurs affichés"} : <strong>${pageStart.toLocaleString(isAr ? "ar-MA" : "fr-MA")}–${pageEnd.toLocaleString(isAr ? "ar-MA" : "fr-MA")}</strong> / ${filteredIndicators.length.toLocaleString(isAr ? "ar-MA" : "fr-MA")} (${allIndicators.length.toLocaleString(isAr ? "ar-MA" : "fr-MA")} ${isAr ? "إجمالاً" : "au total"})</div>
      <div class="stats-grid">${cards || `<p class="empty-results">${emptyFiltered}</p>`}</div>
      ${statisticsPagination}
      <p class="stats-source-note">${isAr ? "تاريخ إنشاء الملف لا يعني بالضرورة أن كل مؤشر قد حُيّن. الفترات المعروضة هي الفترات الفعلية للقيم المتاحة." : "La date de génération du fichier ne correspond pas nécessairement à la date de la dernière observation. Les périodes affichées correspondent aux valeurs réellement disponibles."}</p>
    </section>`;
}

function renderRegionalStatisticsDashboard() {
  const isAr = lang === "ar";
  const catalogueModel = buildRegionalStatisticsModel(regionalStatisticsData, "", regionalResidenceScope);
  const visibleRegionalOptions = filterRegionalStatisticOptions(catalogueModel.indicatorOptions, regionalPriorityMode);
  const selectedRegionalCode = visibleRegionalOptions.some((item) => item.code === regionalIndicatorCode)
    ? regionalIndicatorCode
    : visibleRegionalOptions[0]?.code || "";
  const model = buildRegionalStatisticsModel(
    regionalStatisticsData,
    selectedRegionalCode,
    regionalResidenceScope
  );
  const title = isAr ? "المقارنة الإحصائية بين الجهات" : "Comparaison statistique entre les régions";
  const intro = isAr
    ? "استكشف المؤشرات الاجتماعية والاقتصادية حسب الجهة والفترة، مع التمييز بين الوسط الحضري والقروي عند توفر البيانات."
    : "Explorez les indicateurs sociaux et économiques par région et par période, avec distinction urbain/rural lorsque les données le permettent.";
  if (!model.available) {
    const emptyState = regionalStatisticsLoading
      ? (isAr ? "جارٍ تحميل السلاسل الجهوية والمقارنات..." : "Chargement des séries régionales et des comparaisons…")
      : regionalStatisticsLoadFailed
        ? (isAr ? "تعذر تحميل ملف البيانات الجهوية. تحقق من الاتصال ثم أعد المحاولة." : "Le fichier des données régionales n’a pas pu être chargé. Vérifiez la connexion puis réessayez.")
        : (isAr ? "لا توجد سلسلة جهوية متاحة في الملف المنشور." : "Aucune série régionale disponible dans le fichier publié.");
    const retry = regionalStatisticsLoadFailed
      ? `<button type="button" class="stats-filter-btn" data-regional-stat-retry>${isAr ? "إعادة المحاولة" : "Réessayer"}</button>`
      : "";
    return `<section class="regional-stats-dashboard">
      <div class="stats-heading"><div><span class="mini-label">${isAr ? "بيانات جهوية" : "DONNÉES TERRITORIALES"}</span><h3>${title}</h3><p>${intro}</p></div></div>
      <p class="regional-empty">${emptyState}</p>${retry}
    </section>`;
  }

  regionalIndicatorCode = model.activeIndicatorCode;
  regionalResidenceScope = model.activeScope;
  const priorityControls = `
    <div class="stats-filter-group" role="group" aria-label="${isAr ? "مستوى المؤشرات الجهوية" : "Niveau des indicateurs régionaux"}">
      <button type="button" class="stats-filter-btn ${regionalPriorityMode === "core" ? "is-active" : ""}" data-regional-priority="core" aria-pressed="${regionalPriorityMode === "core"}">${isAr ? "المؤشرات الأساسية" : "Indicateurs essentiels"}</button>
      <button type="button" class="stats-filter-btn ${regionalPriorityMode === "all" ? "is-active" : ""}" data-regional-priority="all" aria-pressed="${regionalPriorityMode === "all"}">${isAr ? "كل المؤشرات" : "Tout le catalogue"}</button>
    </div>`;
  const indicatorOptions = visibleRegionalOptions.map((item) =>
    `<option value="${escapeHtml(item.code)}" ${item.code === model.activeIndicatorCode ? "selected" : ""}>${escapeHtml(isAr ? item.labelAr : item.labelFr)}</option>`
  ).join("");
  const scopeLabels = {
    all: isAr ? "المجموع" : "Ensemble",
    urban: isAr ? "حضري" : "Urbain",
    rural: isAr ? "قروي" : "Rural"
  };
  const scopeButtons = model.availableScopes.map((scope) =>
    `<button type="button" class="stats-filter-btn ${scope === model.activeScope ? "is-active" : ""}" data-regional-scope="${scope}" aria-pressed="${scope === model.activeScope}">${scopeLabels[scope] || scope}</button>`
  ).join("");
  const latestPeriodIndex = model.latestPeriodIndex;
  const latestRanking = model.rows
    .filter((row) => row.geographyCode !== "MAR")
    .map((row) => ({ ...row, latestPoint: latestPeriodIndex >= 0 ? row.points[latestPeriodIndex] : null }))
    .filter((row) => row.latestPoint && isFiniteStatisticValue(row.latestPoint.value))
    .sort((a, b) => Number(b.latestPoint.value) - Number(a.latestPoint.value));
  const rankingMax = Math.max(0, ...latestRanking.map((row) => Number(row.latestPoint.value)));
  const rankingMarkup = latestRanking.length
    ? '<div class="regional-ranking" aria-label="' + (isAr ? "ترتيب الجهات حسب آخر قيمة متاحة" : "Classement régional pour la dernière période") + '">' +
      '<div class="regional-ranking-heading"><h4>' + (isAr ? "ترتيب الجهات" : "Classement des régions") + '</h4><span>' + escapeHtml(model.latestPeriod) + '</span></div>' +
      '<ol>' + latestRanking.map((row) => {
        const value = Number(row.latestPoint.value);
        const width = rankingMax > 0 ? Math.max(2, value / rankingMax * 100) : 0;
        const formatted = new Intl.NumberFormat(isAr ? "ar-MA" : "fr-MA", { maximumFractionDigits: 1 }).format(value);
        return '<li><span class="regional-ranking-name">' + escapeHtml(isAr ? row.nameAr : row.nameFr) + '</span><span class="regional-ranking-track"><span style="width:' + width.toFixed(2) + '%"></span></span><strong>' + escapeHtml(formatted) + '</strong></li>';
      }).join("") + '</ol></div>'
    : "";
  const rows = model.rows.map((row) => {
    const cells = row.points.map((point) => {
      if (!point) return "<td>—</td>";
      if (!isFiniteStatisticValue(point.value)) {
        const missing = point.quality_flag === "insufficient_significance" ? "ps"
          : point.quality_flag === "not_available" ? "."
          : point.quality_flag === "unrecognized" ? "?"
          : "—";
        const label = point.quality_flag === "insufficient_significance"
          ? (isAr ? "غير دال إحصائياً بما يكفي" : "Insuffisamment significatif")
          : point.quality_flag === "not_available"
            ? (isAr ? "غير متاح" : "Non disponible")
            : (isAr ? "قيد التحقق" : "À vérifier");
        return `<td><span class="regional-quality" title="${label}">${missing}</span></td>`;
      }
      const value = new Intl.NumberFormat(isAr ? "ar-MA" : "fr-MA", { maximumFractionDigits: 1 }).format(Number(point.value));
      const marker = point.quality_flag === "medium_significance"
        ? `<sup class="regional-quality" title="${isAr ? "دلالة إحصائية متوسطة" : "Significativité moyenne"}">ms</sup>`
        : point.quality_flag === "estimated"
          ? `<sup class="regional-quality" title="${isAr ? "قيمة مقدّرة" : "Valeur estimée"}">*</sup>`
          : "";
      return `<td>${escapeHtml(value)}${marker}</td>`;
    }).join("");
    return `<tr><th scope="row">${escapeHtml(isAr ? row.nameAr : row.nameFr)}</th>${cells}</tr>`;
  }).join("");
  const sourceUrl = isSafeHttpUrl(model.sourceUrl) ? model.sourceUrl : "";
  const regionalUnit = isAr ? model.unitAr : model.unitFr;
  const updateDate = model.lastSuccessfulCollectionAt
    ? String(model.lastSuccessfulCollectionAt).slice(0, 10)
    : (model.generatedAt ? String(model.generatedAt).slice(0, 10) : "");
  const collectionLabel = model.collectionStatus === "carried_forward"
    ? (isAr ? "بيانات محفوظة منذ آخر جمع ناجح" : "Données conservées depuis la dernière collecte réussie")
    : model.collectionStatus === "manual_verified"
      ? (isAr ? "بيانات موثقة من المصدر" : "Données vérifiées dans la source")
      : model.collectionStatus === "partial"
        ? (isAr ? "تحديث جزئي للسلاسل" : "Mise à jour partielle des séries")
        : (isAr ? "آخر جمع ناجح" : "Dernière collecte réussie");
  const methodologyNote = isAr ? model.methodologyNoteAr : model.methodologyNoteFr;
  const methodologyText = methodologyNote || (isAr
    ? "تنبيه منهجي: لا ينبغي وصل نتائج EMO 2026 مباشرة بالسلاسل القديمة للبحث الوطني حول التشغيل."
    : "Précaution méthodologique : les résultats EMO 2026 ne doivent pas être raccordés directement aux anciennes séries ENE.");
  return `<section class="regional-stats-dashboard">
    <div class="stats-heading"><div><span class="mini-label">${isAr ? "بيانات جهوية" : "DONNÉES TERRITORIALES"}</span><h3>${title}</h3><p>${intro}</p></div><span class="stats-updated">${escapeHtml(collectionLabel)} : ${escapeHtml(updateDate || "—")}</span></div>
    <div class="regional-controls">
      ${priorityControls}
      <label><span>${isAr ? "المؤشر" : "Indicateur"}</span><select data-regional-indicator aria-label="${isAr ? "اختيار المؤشر" : "Choisir un indicateur"}">${indicatorOptions}</select></label>
      <div class="stats-filter-group" role="group" aria-label="${isAr ? "مجال الإقامة" : "Milieu de résidence"}">${scopeButtons}</div>
    </div>
    <div class="regional-coverage" aria-live="polite">
      <div><span>${isAr ? "الجهات المغطاة" : "Régions couvertes"}</span><strong>${model.regionalCount}/12</strong></div>
      <div><span>${isAr ? "قيم الفترة الأخيرة" : "Valeurs disponibles"}</span><strong>${model.latestAvailableCount}/${model.regionalCount}</strong></div>
      <div><span>${isAr ? "قيم غير متاحة" : "Valeurs manquantes"}</span><strong>${model.latestMissingCount}</strong></div>
      <p>${isAr ? "الفترة الأخيرة" : "Dernière période"} : <strong>${escapeHtml(model.latestPeriod || "—")}</strong></p>
    </div>
    ${rankingMarkup}
    <div class="regional-table-wrap"><table class="regional-table">
      <thead><tr><th scope="col">${isAr ? "الجهة" : "Région"}</th>${model.periods.map((period) => `<th scope="col">${escapeHtml(period)}${regionalUnit ? ` (${escapeHtml(regionalUnit)})` : ""}</th>`).join("")}</tr></thead>
      <tbody>${rows || `<tr><td colspan="${model.periods.length + 1}">${isAr ? "لا توجد بيانات متاحة." : "Aucune observation disponible."}</td></tr>`}</tbody>
    </table></div>
    <p class="regional-legend">${isAr
      ? "ms: دلالة إحصائية متوسطة · *: قيمة مقدّرة · ps: غير دال إحصائياً بما يكفي · .: غير متاح."
      : "ms : significativité moyenne · * : valeur estimée · ps : résultat insuffisamment significatif · . : valeur non disponible."}</p>
    <p class="regional-methodology-note">${escapeHtml(methodologyText)}</p>
    <div class="stat-card-foot"><span>${escapeHtml(isAr ? model.sourceNameAr : model.sourceName)} · ${model.rows.length} ${isAr ? (model.rows.some((row) => row.geographyCode === "MAR") ? "جهة ومجموع وطني" : "جهة") : "lignes géographiques"}</span>${sourceUrl ? `<a href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">${isAr ? "المصدر الأصلي" : "Document HCP original"}${model.sourcePage ? (isAr ? " · الصفحة " : " · p. ") + model.sourcePage : ""} ↗</a>` : ""}</div>
  </section>`;
}


function renderGlobalSearchOverview() {
  const isAr = lang === "ar";
  const spaces = [
    {id:"chiffres",label:isAr ? "المغرب بالأرقام" : "Maroc en chiffres"},
    {id:"veille",label:isAr ? "الرصد" : "Veille"},
    {id:"science",label:isAr ? "الدراسات والبحث" : "Études & recherche"},
    {id:"bibliotheque",label:isAr ? "المكتبة" : "Bibliothèque"},
    {id:"academy",label:isAr ? "أكاديمية KITN" : "KITN Academy"},
  ];
  const visible = indexItems.filter((item) => !isFutureDate(item));
  const countLabel = (count) => indexLoading
    ? COPY[lang].indexLoading
    : indexLoadFailed
      ? COPY[lang].indexUnavailable
      : count.toLocaleString(isAr ? "ar-MA" : "fr-MA");
  const cards = spaces.map((space) => {
    const count = visible.filter((item) => matchesSpace(item,space.id)).length;
    return '<button type="button" class="global-search-space" data-space-id="' + space.id + '"><strong>' + escapeHtml(countLabel(count)) + '</strong><span>' + escapeHtml(space.label) + '</span></button>';
  }).join("");
  return `<section class="global-search-overview">
    <div class="global-search-copy">
      <span class="mini-label">${isAr ? "بحث موحد" : "EXPLORATION TRANSVERSALE"}</span>
      <h3>${isAr ? "ابحث عبر جميع مجالات KITN" : "Une recherche à travers tout KITN"}</h3>
      <p>${isAr ? "ابحث في العناوين والملخصات والمؤلفين والمؤسسات والكلمات المفتاحية والمراجع، ثم انتقل إلى الفضاء المناسب." : "Interrogez les titres, résumés, auteurs, institutions, mots-clés, références et indicateurs statistiques depuis un seul champ."}</p>
    </div>
    <div class="global-search-spaces">${cards}</div>
    <label class="global-search-input">
      <span>${isAr ? "البحث في جميع محتويات KITN" : "Rechercher dans toutes les ressources KITN"}</span>
      <input type="search" id="search-input" placeholder="${escapeHtml(COPY[lang].searchPlaceholder)}" value="${escapeHtml(searchQuery)}" autocomplete="off" />
    </label>
    <div class="global-search-results">
      <span class="count-badge" id="index-count">${escapeHtml(countLabel(visible.length))} ${isAr ? "مادة مفهرسة" : "notices indexées"}</span>
      <div id="results-grid" class="results-grid"></div>
    </div>
    <p class="global-search-note">${isAr ? "تُعرض النتائج بعد إدخال كلمات البحث. الأعداد حسب الفضاء تخص المواد المفهرسة المتاحة حالياً." : "Les résultats apparaissent après la saisie d'une requête. Les volumes par espace correspondent aux notices actuellement indexées et disponibles."}</p>
  </section>`;
}
function renderWatchDashboard() {
  const isAr = lang === "ar";
  const watchItems = indexItems.filter((item) => matchesSpace(item, "veille") && !isFutureDate(item));
  const reviewedItems = watchItems.filter((item) => getEffectiveStatus(item) === "valide");
  const reviewItems = watchItems.filter((item) => getEffectiveStatus(item) === "a_verifier");
  const poleCards = [
    { id: "institutions_gouvernance", title: isAr ? "المؤسسات والحكامة" : "Institutions & gouvernance", desc: isAr ? "الإصلاحات والسياسات العمومية والعمل المؤسساتي." : "Réformes, politiques publiques et action institutionnelle." },
    { id: "economie_finances_publiques", title: isAr ? "الاقتصاد والمالية العمومية" : "Économie & finances publiques", desc: isAr ? "الميزانية والاقتصاد والأسواق والمالية العمومية." : "Budget, conjoncture, marchés et finances publiques." },
    { id: "societe_developpement_humain", title: isAr ? "المجتمع والتنمية البشرية" : "Société & développement humain", desc: isAr ? "التشغيل والتعليم والصحة والتحولات الاجتماعية." : "Emploi, éducation, santé et mutations sociales." },
    { id: "securite_affaires_interieures", title: isAr ? "الأمن والشؤون الداخلية" : "Sécurité & affaires intérieures", desc: isAr ? "الأمن والوقاية والشؤون الترابية." : "Sécurité, prévention et affaires territoriales." },
    { id: "relations_internationales_geopolitique", title: isAr ? "العلاقات الدولية والجيوسياسة" : "Relations internationales & géopolitique", desc: isAr ? "العلاقات الخارجية والتوازنات الإقليمية." : "Relations extérieures et équilibres régionaux." }
  ];
  const cards = poleCards.map((pole) => {
    const count = watchItems.filter((item) => item.pole === pole.id || (Array.isArray(item.poles_secondaires) && item.poles_secondaires.includes(pole.id))).length;
    return '<button type="button" class="watch-topic-card" data-pole-shortcut="' + pole.id + '">' +
      '<span class="watch-topic-count">' + count.toLocaleString(isAr ? "ar-MA" : "fr-MA") + '</span>' +
      '<strong>' + escapeHtml(pole.title) + '</strong><span>' + escapeHtml(pole.desc) + '</span>' +
      '<span class="watch-topic-link">' + (isAr ? "استكشف الملفات" : "Explorer les notices") + ' ↗</span></button>';
  }).join("");
  const types = new Map();
  watchItems.forEach((item) => {
    const key = item.type_document || "non_classe";
    types.set(key, (types.get(key) || 0) + 1);
  });
  const topTypes = [...types.entries()].sort((a, b) => b[1] - a[1]).slice(0, 4);
  const typeLabels = topTypes.map(([type, count]) => '<span class="watch-type-chip">' + escapeHtml(formatDocType(type) || (isAr ? "غير مصنف" : "Non classé")) + ' <strong>' + count + '</strong></span>').join("");
  return '<section class="watch-dashboard">' +
    '<div class="watch-intro"><div><span class="mini-label">' + (isAr ? "رصد متعدد المجالات" : "VEILLE MULTITHÉMATIQUE") + '</span>' +
    '<h3>' + (isAr ? "متابعة المستجدات وفهمها" : "Suivre les évolutions, comprendre les enjeux") + '</h3>' +
    '<p>' + (isAr ? "استكشف المحتوى المفهرس حسب المجالات. كل بطاقة تفتح المحتويات المطابقة ويمكنك مواصلة التصفية والبحث." : "Parcourez les notices indexées par grand domaine. Chaque rubrique ouvre les contenus correspondants, avec les filtres et la recherche documentaire.") + '</p></div>' +
    '<div class="watch-total"><strong>' + watchItems.length.toLocaleString(isAr ? "ar-MA" : "fr-MA") + '</strong><span>' + (isAr ? "مادة مفهرسة" : "notices indexées") + '</span></div></div>' +
    '<div class="watch-quality-row"><span>' + (isAr ? "تم التحقق" : "Validées") + ' <strong>' + reviewedItems.length + '</strong></span><span>' + (isAr ? "تحتاج إلى المراجعة" : "À vérifier") + ' <strong>' + reviewItems.length + '</strong></span><span>' + (isAr ? "أنواع الوثائق الأكثر حضوراً" : "Types documentaires les plus présents") + '</span>' + typeLabels + '</div>' +
    '<div class="watch-topic-grid">' + cards + '</div>' +
    '<p class="watch-footnote">' + (isAr ? "الأعداد تمثل المواد المفهرسة المتاحة حالياً في KITN، وليست قياساً شاملاً لكل الأخبار المنشورة." : "Les volumes correspondent aux notices actuellement indexées dans KITN ; ils ne représentent pas un recensement exhaustif de toute l’actualité.") + '</p>' +
    '</section>';
}

function renderScienceDirectory(directory) {
  const isAr = lang === "ar";
  const items = indexItems.filter((item) => matchesSpace(item, "science") && !isFutureDate(item));
  if (directory === "authors") {
    const authors = new Map();
    items.forEach((item) => {
      (Array.isArray(item.auteurs) ? item.auteurs : []).forEach((rawName) => {
        const name = String(rawName || "").trim();
        if (!name) return;
        const key = name.toLocaleLowerCase();
        const entry = authors.get(key) || { name, count: 0 };
        entry.count += 1;
        authors.set(key, entry);
      });
    });
    const sorted = [...authors.values()].sort((a, b) => b.count - a.count || a.name.localeCompare(b.name)).slice(0, 30);
    return '<section class="science-directory"><div class="science-directory-heading"><span class="mini-label">' +
      (isAr ? "دليل الباحثين والمؤلفين" : "RÉPERTOIRE DES AUTEURS") + '</span><h2>' +
      (isAr ? "الباحثون في فهرس KITN" : "Auteurs et chercheurs indexés") + '</h2><p>' +
      (isAr ? "أسماء مستخرجة من منشورات البحث المفهرسة. اختر اسماً لتصفية المنشورات المرتبطة به." : "Noms extraits des publications scientifiques indexées. Sélectionnez un auteur pour afficher ses travaux dans KITN.") +
      '</p></div><div class="science-directory-grid">' + sorted.map((author) =>
        '<button type="button" data-author-filter="' + escapeHtml(author.name) + '"><strong>' + escapeHtml(author.name) + '</strong><span>' +
        author.count.toLocaleString(isAr ? "ar-MA" : "fr-MA") + ' ' + (isAr ? "منشور" : "publication(s)") + ' ↗</span></button>'
      ).join("") + '</div><p class="science-directory-note">' +
      (isAr ? "يعرض هذا الدليل أول 30 اسماً حسب عدد المنشورات المتاحة، وليس سجلاً كاملاً لكل الباحثين." : "Ce répertoire présente les 30 auteurs les plus représentés dans l’index actuel ; il ne constitue pas un annuaire exhaustif de la recherche marocaine.") +
      '</p></section>';
  }
  const disciplines = new Map();
  items.forEach((item) => {
    const pole = item.pole || "non_classe";
    disciplines.set(pole, (disciplines.get(pole) || 0) + 1);
  });
  const sorted = [...disciplines.entries()].sort((a, b) => b[1] - a[1]);
  return '<section class="science-directory"><div class="science-directory-heading"><span class="mini-label">' +
    (isAr ? "البحث حسب المجال" : "EXPLORER PAR DOMAINE") + '</span><h2>' +
    (isAr ? "مجالات البحث المفهرسة" : "Les domaines de recherche") + '</h2><p>' +
    (isAr ? "توزيع المنشورات حسب محاور التصنيف الحالية. اختر محوراً لتصفية قائمة الأبحاث." : "Répartition des publications selon les pôles de classification actuels. Choisissez un domaine pour filtrer les travaux.") +
    '</p></div><div class="science-directory-grid">' + sorted.map(([pole, count]) =>
      '<button type="button" data-discipline-filter="' + escapeHtml(pole) + '"><strong>' + escapeHtml(formatPole(pole)) + '</strong><span>' +
      count.toLocaleString(isAr ? "ar-MA" : "fr-MA") + ' ' + (isAr ? "منشور" : "publication(s)") + ' ↗</span></button>'
    ).join("") + '</div></section>';
}

function renderAcademyDirectory() {
  const isAr = lang === "ar";
  const resources = indexItems
    .filter((item) => matchesSpace(item, "academy") && !isFutureDate(item))
    .sort((a, b) => String(b.date_publication || "").localeCompare(String(a.date_publication || "")));
  const withAbstract = resources.filter((item) => String(item.resume_fr || item.resume || "").trim()).length;
  const types = new Map();
  resources.forEach((item) => {
    const type = item.type_document || "ressource_pedagogique";
    types.set(type, (types.get(type) || 0) + 1);
  });
  const typeMarkup = [...types.entries()]
    .sort((a, b) => b[1] - a[1])
    .map(([type, count]) => '<span class="library-type-chip">' + escapeHtml(formatDocType(type) || (isAr ? "مورد تعليمي" : "Ressource pédagogique")) + '<strong>' + count + '</strong></span>')
    .join("");
  const recentMarkup = resources.slice(0, 6).map((item) =>
    '<button type="button" class="library-recent-item" data-open-home-item="' + escapeHtml(getItemKey(item)) + '">' +
    '<span>' + escapeHtml(item.date_publication || (isAr ? "التاريخ غير محدد" : "Date non renseignée")) + ' · ' + escapeHtml(item.source_nom || "") + '</span>' +
    '<strong>' + escapeHtml(item.titre_original || (isAr ? "مورد تعليمي" : "Ressource pédagogique")) + '</strong>' +
    '<small>' + escapeHtml(String(item.resume_fr || item.resume || "").slice(0, 190)) + '</small></button>'
  ).join("");
  return '<section class="academy-directory">' +
    '<div class="academy-card"><div><span class="mini-label">' + (isAr ? "التعلم والاستعداد" : "APPRENDRE · RÉVISER · PROGRESSER") + '</span>' +
    '<h2>' + (isAr ? "المعرفة المنظمة لخدمة أهدافك" : "Des ressources pour apprendre et se préparer") + '</h2>' +
    '<p>' + (isAr ? "فضاء تعليمي مستقل يجمع الموارد التربوية والملخصات والوثائق المفيدة للمراجعة والاستعداد للمباريات. تُعرض المواد المتاحة في الفهرس دون اختلاق محتوى غير موجود." : "Un espace pédagogique indépendant qui rassemble les ressources éducatives, supports de révision et documents utiles à la préparation. Seuls les contenus réellement présents dans l’index sont affichés.") + '</p></div>' +
    '<div class="academy-metrics"><div><strong>' + resources.length.toLocaleString(isAr ? "ar-MA" : "fr-MA") + '</strong><span>' + (isAr ? "مورد متاح" : "ressources disponibles") + '</span></div>' +
    '<div><strong>' + withAbstract.toLocaleString(isAr ? "ar-MA" : "fr-MA") + '</strong><span>' + (isAr ? "ملخص متاح" : "résumés disponibles") + '</span></div></div></div>' +
    (typeMarkup ? '<div class="academy-learning-block"><h3>' + (isAr ? "حسب نوع المورد" : "Explorer par type de ressource") + '</h3><div class="theme-tags">' + typeMarkup + '</div></div>' : "") +
    '<div class="library-recent-list"><div class="section-head"><h3>' + (isAr ? "الموارد المتاحة" : "Ressources disponibles") + '</h3><p>' + (isAr ? "المحتويات المستخرجة من الفهرس الوثائقي الحالي." : "Contenus issus de l’index documentaire actuel.") + '</p></div>' +
    (recentMarkup || '<p class="empty-results">' + (isAr ? "لا توجد موارد تعليمية منشورة حالياً." : "Aucune ressource pédagogique publiée pour le moment.") + '</p>') +
    '</div></section>';
}

function renderLibraryDirectory() {
  const isAr = lang === "ar";
  const sourceDefinitions = [
    {name:"Cour des comptes",desc:isAr ? "تقارير الرقابة وتقييم السياسات العمومية والمالية." : "Rapports de contrôle, audits et évaluations des politiques publiques.",url:"https://www.courdescomptes.ma/publications/",id:"cour_des_comptes_maroc"},
    {name:"CESE",desc:isAr ? "آراء ودراسات وتقارير اقتصادية واجتماعية وبيئية." : "Avis, études et rapports économiques, sociaux et environnementaux.",url:"https://www.cese.ma/",id:"cese_maroc"},
    {name:"IRES",desc:isAr ? "دراسات استراتيجية وتقارير موضوعاتية واستشرافية." : "Études stratégiques, rapports thématiques et prospectifs.",url:"https://www.ires.ma/fr/publications",id:"ires_maroc"},
    {name:"HCP",desc:isAr ? "دراسات وتقارير ومنشورات إحصائية رسمية." : "Études, rapports et publications statistiques officielles.",url:"https://www.hcp.ma/",id:"hcp_maroc"},
    {name:isAr ? "مساهمة KITN" : "Contribution KITN",desc:isAr ? "وثائق ومساهمات أضيفت يدوياً إلى الفهرس." : "Documents et contributions ajoutés manuellement à l’index.",url:"",id:"manual_studio"}
  ];
  const docs = indexItems.filter((item) => matchesSpace(item, "bibliotheque") && !isFutureDate(item));
  const sourceCount = new Set(docs.map((item) => item.source_id).filter(Boolean)).size;
  const libraryQuality = getLibraryQualitySummary(docs);
  const withPdf = libraryQuality.withPdf;
  const withAbstract = libraryQuality.withAbstract;
  const countFor = (id) => docs.filter((item) => item.source_id === id).length;
  const latest = [...docs].sort((a,b) => String(b.date_publication || "").localeCompare(String(a.date_publication || ""))).slice(0,4);
  const typeCounts = new Map();
  docs.forEach((item) => {
    const type = item.type_document || "non_classe";
    typeCounts.set(type,(typeCounts.get(type)||0)+1);
  });
  const typeChips = [...typeCounts.entries()].sort((a,b)=>b[1]-a[1]).map(([type,count]) =>
    '<span class="library-type-chip">' + escapeHtml(formatDocType(type) || type) + '<strong>' + count + '</strong></span>'
  ).join("");
  const sourceCards = sourceDefinitions.map((item) => {
    const count = countFor(item.id);
    return '<article class="library-source-card"><div class="library-source-meta"><span>' + escapeHtml(item.name) + '</span><span>' + count + ' ' + (isAr ? "مفهرس" : "indexé(s)") + '</span></div><p>' + escapeHtml(item.desc) + '</p>' + (item.url ? '<a href="' + escapeHtml(item.url) + '" target="_blank" rel="noopener noreferrer">' + (isAr ? "فتح المصدر الرسمي" : "Ouvrir le portail officiel") + ' ↗</a>' : '<span class="library-internal-source">' + (isAr ? "مصدر داخلي" : "Source interne KITN") + '</span>') + '</article>';
  }).join("");
  const recentMarkup = latest.length ? latest.map((item) =>
    '<button type="button" class="library-recent-item" data-open-home-item="' + escapeHtml(getItemKey(item)) + '">' +
    '<span>' + escapeHtml(item.date_publication || "—") + ' · ' + escapeHtml(formatDocType(item.type_document) || "") + '</span>' +
    '<strong>' + escapeHtml(item.titre_original || (isAr ? "وثيقة" : "Document sans titre")) + '</strong>' +
    '<small>' + escapeHtml(item.source_nom || "") + '</small></button>'
  ).join("") : '<p class="empty-results">' + (isAr ? "لا توجد وثائق متاحة حالياً." : "Aucun document disponible pour le moment.") + '</p>';
  return '<section class="library-directory">' +
    '<div class="library-overview"><div><span class="mini-label">' + (isAr ? "مركز الوثائق" : "CENTRE DOCUMENTAIRE") + '</span><h3>' + (isAr ? "المعرفة والتقارير والمراجع" : "Connaissances, rapports et références") + '</h3><p>' + (isAr ? "استكشف الوثائق المفهرسة والمصادر المؤسسية الأصلية. الأرقام تعكس المحتوى المتاح حالياً في KITN." : "Explorez les documents indexés et les portails institutionnels d’origine. Les chiffres décrivent uniquement le contenu actuellement disponible dans KITN.") + '</p></div></div>' +
    '<div class="library-metrics"><div><strong>' + libraryQuality.total + '</strong><span>' + (isAr ? "وثيقة مفهرسة" : "documents indexés") + '</span></div><div><strong>' + sourceCount + '</strong><span>' + (isAr ? "مصادر ممثلة" : "sources représentées") + '</span></div><div><strong>' + withPdf + '</strong><span>' + (isAr ? "روابط PDF مباشرة" : "liens PDF directs") + '</span></div><div><strong>' + withAbstract + '</strong><span>' + (isAr ? "ملخص متاح" : "résumés disponibles") + '</span></div><div><strong>' + libraryQuality.needsReview + '</strong><span>' + (isAr ? "وثائق تحتاج إلى التحقق" : "documents à vérifier") + '</span></div><div><strong>' + libraryQuality.missingTitle + '</strong><span>' + (isAr ? "وثائق دون عنوان" : "titres manquants") + '</span></div><div><strong>' + libraryQuality.missingSource + '</strong><span>' + (isAr ? "وثائق دون مصدر" : "sources manquantes") + '</span></div><div><strong>' + libraryQuality.duplicateRecords + '</strong><span>' + (isAr ? "تكرارات محتملة" : "doublons potentiels") + '</span></div></div>' +
    (libraryQuality.missingDate ? '<p class="library-scope-note">' + (isAr ? "تنبيه: " + libraryQuality.missingDate + " وثيقة دون تاريخ نشر محدد." : "Transparence : " + libraryQuality.missingDate + " document(s) sans date de publication renseignée.") + '</p>' : "") +
    '<div class="library-shelf"><div class="library-section-heading"><h4>' + (isAr ? "أنواع الوثائق" : "Collections documentaires") + '</h4><span>' + typeCounts.size + ' ' + (isAr ? "أنواع" : "types") + '</span></div><div class="library-type-list">' + typeChips + '</div></div>' +
    '<div class="library-shelf"><div class="library-section-heading"><h4>' + (isAr ? "أحدث الوثائق المفهرسة" : "Derniers documents indexés") + '</h4><span>' + (isAr ? "حسب تاريخ النشر" : "Par date de publication") + '</span></div><div class="library-recent-list">' + recentMarkup + '</div></div>' +
    '<div class="library-shelf"><div class="library-section-heading"><h4>' + (isAr ? "مصادر ومؤسسات مرجعية" : "Institutions & fonds documentaires") + '</h4><span>' + (isAr ? "الوصول إلى المصادر الأصلية" : "Accès aux sources originales") + '</span></div><div class="library-source-grid">' + sourceCards + '</div></div>' +
    '<p class="library-scope-note">' + (isAr ? "قد تحتوي بوابات المؤسسات على وثائق إضافية غير مفهرسة في KITN. يظل المصدر الأصلي مرجع النشر." : "Les portails institutionnels peuvent proposer d’autres documents qui ne sont pas encore indexés dans KITN. La source originale reste la référence de publication.") + '</p>' +
    '</section>';
}

function getRelatedKnowledgeItems(item, limit = 3) {
  return findRelatedKnowledgeItems(indexItems, item, {
    getSpace: resolveItemSpace,
    getKey: getItemKey,
    isFutureDate,
    normalizeText: normalizeSearchText,
    limit
  });
}

function renderArticlePage(item) {
  const isAr = lang === "ar";
  const title = item.titre_original || (isAr ? "منشور" : "Publication");
  const editorialSummary = getEditorialSummary(item, lang);
  const abstract = editorialSummary.text;
  const analysis = String(item.analyse_strategique || "").trim();
  const sourceUrl = isSafeHttpUrl(item.url_publication) ? item.url_publication.trim() : "";
  const pdfUrl = isSafeHttpUrl(item.pdf_direct) ? item.pdf_direct.trim() : "";
  const doiUrl = getDoiUrl(item.doi);
  const relatedItems = getRelatedKnowledgeItems(item);
  const relatedMarkup = relatedItems.length ? `<section class="related-knowledge"><div class="related-knowledge-heading"><span class="mini-label">${isAr ? "روابط معرفية" : "CONTENUS ASSOCIÉS"}</span><h2>${isAr ? "اكتشف امتدادات هذا الموضوع" : "Prolonger l’exploration"}</h2><p>${isAr ? "محتويات من KITN ترتبط بهذه المادة موضوعياً، مع إعطاء الأولوية للمجالات الأخرى عند توفر روابط موثوقة." : "Des contenus de KITN liés par leurs thèmes, avec priorité aux autres espaces lorsque des correspondances fiables existent."}</p></div><div class="related-knowledge-grid">${relatedItems.map(({ item: related, crossSpace, sharedTerms }) => `<button type="button" class="related-knowledge-card" data-open-home-item="${escapeHtml(getItemKey(related))}"><span>${escapeHtml(crossSpace ? (isAr ? "مجال آخر" : "Autre espace") : (isAr ? "موضوع مرتبط" : "Même espace"))} · ${escapeHtml(formatPole(related.pole) || formatDocType(related.type_document) || "")}</span><strong>${escapeHtml(related.titre_original || (isAr ? "محتوى" : "Contenu sans titre"))}</strong><small>${escapeHtml(related.source_nom || related.revue_ou_institution || "")}</small><small>${escapeHtml(isAr ? "مواضيع مشتركة: " : "Thèmes communs : ")}${escapeHtml(sharedTerms.slice(0, 3).join(" · "))}</small></button>`).join("")}</div></section>` : "";
  const authors = Array.isArray(item.auteurs) && item.auteurs.length
    ? item.auteurs.join(", ")
    : (isAr ? "المؤلف غير محدد" : "Auteur non renseigné");
  return `
    <article class="article-reading section">
      <button type="button" class="article-back link-btn" data-space-id="all">← ${isAr ? "العودة إلى KITN" : "Retour à KITN"}</button>
      <div class="article-reading-header">
        <span class="mini-label">${escapeHtml(formatDocType(item.type_document) || formatPole(item.pole) || (isAr ? "منشور" : "Publication"))}</span>
        <h1>${escapeHtml(title)}</h1>
        <p class="article-reading-lead">${escapeHtml(authors)} · ${escapeHtml(item.date_publication || "—")}</p>
        <p class="article-reading-source">${escapeHtml(item.revue_ou_institution || item.source_nom || (isAr ? "المصدر غير محدد" : "Source non précisée"))}</p>
      </div>
      <div class="article-reading-body">
        <section>
          <h2>${isAr ? "الملخص المتاح" : "Résumé disponible"}</h2>
          <p>${escapeHtml(abstract || (isAr ? "لم يقدم المصدر ملخصاً لهذا المنشور." : c.noAbstract))}</p>
          ${editorialSummary.status === "original-en" ? `<small class="editorial-language-note">${isAr ? "الملخص الأصلي باللغة الإنجليزية — لم تعتمد ترجمة عربية بعد." : "Résumé original en anglais — traduction française non encore validée."}</small>` : ""}
        </section>
        ${analysis ? `<section><h2>${isAr ? "قراءة تحليلية" : "Éclairage analytique"}</h2><p>${escapeHtml(analysis)}</p></section>` : ""}
        <aside class="article-rights-note">
          ${isAr
            ? "تعرض KITN هنا البيانات الوصفية والملخص المتاح. لا يُنشر النص الكامل إلا إذا كانت حقوق إعادة النشر أو رخصة المصدر تسمح بذلك."
            : "KITN présente ici les métadonnées et le résumé disponible. Le texte intégral ne sera reproduit que si les droits ou la licence de la source l'autorisent."}
        </aside>
        ${relatedMarkup}
        <section class="article-citation">
          <h2>${isAr ? "المصدر والمراجع" : "Source et références"}</h2>
          <p><strong>${escapeHtml(authors)}</strong>. ${escapeHtml(title)}. ${escapeHtml(item.revue_ou_institution || item.source_nom || "")}. ${escapeHtml(item.date_publication || "")}.</p>
          ${item.doi ? `<p>DOI : ${doiUrl ? `<a href="${escapeHtml(doiUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(item.doi)}</a>` : escapeHtml(item.doi)}</p>` : ""}
          <div class="result-actions">
            ${sourceUrl ? `<a href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">${isAr ? "المنشور الأصلي" : "Publication originale"} ↗</a>` : ""}
            ${pdfUrl ? `<a href="${escapeHtml(pdfUrl)}" target="_blank" rel="noopener noreferrer">${isAr ? "وثيقة PDF" : "Document PDF"} ↗</a>` : ""}
          </div>
        </section>
      </div>
    </article>`;
}

function renderModal() {
  const existing = document.getElementById("notice-modal");
  if (existing) existing.remove();
  if (!activeModalItem) {
    if (modalReturnFocus?.isConnected) modalReturnFocus.focus();
    modalReturnFocus = null;
    return;
  }

  const c = COPY[lang];
  const item = activeModalItem;
  const st = getEffectiveStatus(item);
  const authorsText = Array.isArray(item.auteurs) && item.auteurs.length
    ? item.auteurs.join(", ")
    : (lang === "ar" ? "مؤلف غير مذكور" : "Auteur non renseigné");
  const keywordsText = Array.isArray(item.mots_cles) && item.mots_cles.length
    ? item.mots_cles.join(" · ")
    : "";
  const localizedSummary = getLocalizedSummary(item, lang);
  const resumeText = localizedSummary || c.noAbstract;
  const statusLabel = st === "archive"
    ? c.statusArchived
    : (st === "valide" && !isFutureDate(item) ? c.statusValid : c.statusReview);

  const safeUrl = isSafeHttpUrl(item.url_publication) ? item.url_publication.trim() : "";
  const safePdf = isSafeHttpUrl(item.pdf_direct) ? item.pdf_direct.trim() : "";
  const doiUrl = getDoiUrl(item.doi);
  const isManual = item.origine === "manuel" || String(item.id || "").startsWith("kitn_manual_");
  const relatedItems = getRelatedKnowledgeItems(item);
  const relatedMarkup = relatedItems.length ? `
    <section class="related-knowledge related-knowledge-modal">
      <div class="related-knowledge-heading">
        <span class="mini-label">${lang === "ar" ? "روابط معرفية" : "CONNEXIONS TRANSVERSALES"}</span>
        <h4>${lang === "ar" ? "اكتشف مواضيع مرتبطة" : "À explorer également"}</h4>
      </div>
      <div class="related-knowledge-grid">
        ${relatedItems.map(({ item: related, crossSpace, sharedTerms }) => `
          <button type="button" class="related-knowledge-card" data-related-item="${escapeHtml(getItemKey(related))}">
            <span>${escapeHtml(crossSpace ? (lang === "ar" ? "مجال آخر" : "Autre espace") : (lang === "ar" ? "موضوع مرتبط" : "Même espace"))}</span>
            <strong>${escapeHtml(related.titre_original || "")}</strong>
            <small>${escapeHtml(sharedTerms.slice(0, 3).join(" · "))}</small>
          </button>`).join("")}
      </div>
    </section>` : "";


  const modal = document.createElement("div");
  modal.id = "notice-modal";
  modal.className = "modal-backdrop";
  modal.innerHTML = `
    <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="notice-modal-title">
      <div class="modal-head">
        <span>${escapeHtml(formatDocType(item.type_document) || formatPole(item.pole) || "")}</span>
        <button type="button" class="modal-close" id="close-modal">${escapeHtml(c.closeBtn)} ✕</button>
      </div>
      <h3 id="notice-modal-title">${escapeHtml(item.titre_original || "")}</h3>
      ${isFutureDate(item) ? `<span class="flag-warn">${escapeHtml(c.futureBadge)}</span>` : ""}
      <dl class="modal-meta">
        <div><dt>${escapeHtml(c.labelAuthor)}</dt><dd>${escapeHtml(authorsText)}</dd></div>
        ${item.revue_ou_institution || item.source_nom ? `<div><dt>${escapeHtml(c.labelVenue)}</dt><dd>${escapeHtml(item.revue_ou_institution || item.source_nom)}</dd></div>` : ""}
        <div><dt>${escapeHtml(c.labelDate)}</dt><dd>${escapeHtml(item.date_publication || "—")}</dd></div>
        ${item.collecte_le ? `<div><dt>${escapeHtml(c.labelCollected)}</dt><dd>${escapeHtml(String(item.collecte_le).slice(0, 10))}</dd></div>` : ""}
        ${item.mis_a_jour_le ? `<div><dt>${escapeHtml(c.labelUpdated)}</dt><dd>${escapeHtml(String(item.mis_a_jour_le).slice(0, 10))}</dd></div>` : ""}
        <div><dt>${escapeHtml(c.labelPole)}</dt><dd>${escapeHtml(formatPole(item.pole) || "—")}</dd></div>
        <div><dt>${escapeHtml(c.labelStatus)}</dt><dd>${escapeHtml(statusLabel)}</dd></div>
        ${item.langue_originale ? `<div><dt>${escapeHtml(c.labelDocLang)}</dt><dd>${escapeHtml(formatDocLang(item.langue_originale))}</dd></div>` : ""}
        ${item.doi ? `<div><dt>${escapeHtml(c.labelDoi)}</dt><dd>${doiUrl ? `<a href="${escapeHtml(doiUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(item.doi)}</a>` : escapeHtml(item.doi)} ${item.doi_statut === "invalide" ? `<span class="flag-warn">${lang === "ar" ? "معرّف غير صالح — للتحقق" : "Identifiant invalide — à vérifier"}</span>` : ""}</dd></div>` : ""}
        ${keywordsText ? `<div><dt>${escapeHtml(c.labelKeywords)}</dt><dd>${escapeHtml(keywordsText)}</dd></div>` : ""}
      </dl>
      <div class="modal-resume">
        <strong>${escapeHtml(c.labelAbstract)}</strong>
        <p>${escapeHtml(resumeText)}</p>
      </div>
      ${item.analyse_strategique ? `
        <div class="modal-resume">
          <strong>${escapeHtml(c.labelAnalysis)}</strong>
          <p>${escapeHtml(item.analyse_strategique)}</p>
        </div>
      ` : ""}
      ${relatedMarkup}\n      <div class="result-actions">
        ${safeUrl ? `<a href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(c.sourceLink)}</a>` : ""}
        ${doiUrl ? `<a href="${escapeHtml(doiUrl)}" target="_blank" rel="noopener noreferrer">DOI ↗</a>` : ""}
        ${safePdf ? `<a href="${escapeHtml(safePdf)}" target="_blank" rel="noopener noreferrer">${escapeHtml(c.pdfLink)}</a>` : ""}
        <button type="button" class="link-btn" id="modal-validate-btn">${escapeHtml(c.validateBtn)}</button>
        <button type="button" class="link-btn" id="modal-archive-btn">${escapeHtml(c.archiveBtn)}</button>
        ${isManual ? `<button type="button" class="link-btn" id="modal-delete-btn">${escapeHtml(c.deleteBtn)}</button>` : ""}
      </div>
    </div>
  `;

  document.body.appendChild(modal);
  document.getElementById("close-modal")?.focus();
  modal.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      event.preventDefault();
      activeModalItem = null;
      renderModal();
      return;
    }
    if (event.key !== "Tab") return;
    const focusable = [...modal.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])')]
      .filter((element) => element.getAttribute("aria-hidden") !== "true" && element.getClientRects().length);
    if (!focusable.length) {
      event.preventDefault();
      return;
    }
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && (document.activeElement === first || !modal.contains(document.activeElement))) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && (document.activeElement === last || !modal.contains(document.activeElement))) {
      event.preventDefault();
      first.focus();
    }
  });
  modal.querySelectorAll("[data-related-item]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-related-item");
      if (!key || !indexItems.some((item) => getItemKey(item) === key)) return;
      activeModalItem = null;
      activeArticleId = key;
      activeSpace = "all";
      render();
      window.history.pushState({ kitnArticle: key }, "", "/publication/" + encodeURIComponent(key));
      lastSuccessfulNavigation = {
        state: window.history.state,
        url: window.location.pathname + window.location.search + window.location.hash
      };
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });
  document.getElementById("close-modal")?.addEventListener("click", () => {
    activeModalItem = null;
    renderModal();
  });
  modal.addEventListener("click", (e) => {
    if (e.target === modal) {
      activeModalItem = null;
      renderModal();
    }
  });
  document.getElementById("modal-validate-btn")?.addEventListener("click", () => setItemStatus(item, "valide"));
  document.getElementById("modal-archive-btn")?.addEventListener("click", () => setItemStatus(item, "archive"));
  document.getElementById("modal-delete-btn")?.addEventListener("click", () => deleteManualItem(item));
}

function renderResults() {
  const container = document.getElementById("results-grid");
  const countBadge = document.getElementById("index-count");
  const poleBanner = document.getElementById("active-pole-banner");
  if (!container || !countBadge) return;

  if (activeSpace === "chiffres") {
    if (statisticsView === "regional") {
      countBadge.textContent = regionalStatisticsLoading
        ? (lang === "ar" ? "جارٍ التحميل…" : "Chargement…")
        : regionalStatisticsData?.series_count
          ? `${regionalStatisticsData.series_count.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA")} ${lang === "ar" ? "سلسلة جهوية" : "séries régionales"}`
          : (regionalStatisticsLoadFailed ? (lang === "ar" ? "تعذر التحميل" : "Chargement impossible") : "—");
    } else {
      countBadge.textContent = statisticsLoading
        ? (lang === "ar" ? "جارٍ التحميل…" : "Chargement…")
        : statisticsData?.indicators?.length
          ? `${statisticsData.indicators.length.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA")} ${lang === "ar" ? "مؤشر" : "indicateurs"}`
          : (statisticsLoadFailed ? (lang === "ar" ? "تعذر التحميل" : "Chargement impossible") : "—");
    }
    if (poleBanner) {
      poleBanner.style.display = "none";
      poleBanner.innerHTML = "";
    }
    container.innerHTML = "";
    return;
  }

  if (activeSpace === "all" && !searchQuery.trim()) {
    const visibleCount = indexItems.filter((item) => !isFutureDate(item)).length;
    countBadge.textContent = indexLoading
      ? COPY[lang].indexLoading
      : indexLoadFailed
        ? COPY[lang].indexUnavailable
        : lang === "ar"
          ? `${visibleCount.toLocaleString("ar-MA")} مادة مفهرسة`
          : `${visibleCount.toLocaleString("fr-MA")} notices indexées`;
    container.innerHTML = `<p class="empty-results">${escapeHtml(lang === "ar" ? "اكتب كلمة أو عبارة لعرض النتائج من جميع فضاءات KITN." : "Saisissez un mot ou une expression pour afficher les résultats de tous les espaces KITN.")}</p>`;
    if (poleBanner) {
      poleBanner.style.display = "none";
      poleBanner.innerHTML = "";
    }
    return;
  }

  const filterKey = JSON.stringify([
    activeSpace, searchQuery, selectedPolesFilter, selectedSinglePoleFilter,
    selectedTypeFilter, selectedValidationStatusFilter, selectedDocLangFilter, scienceAuthorFilter, scienceDisciplineFilter,
    dateFromFilter, dateToFilter, sortOrder, futureDatesOnly, favoritesOnly,
    favoritesOnly ? favorites : []
  ]);
  if (filterKey !== lastResultsFilterKey) {
    resultsPage = 1;
    lastResultsFilterKey = filterKey;
  }
  const filtered = getFilteredItems();
  const pagination = getPageSlice(filtered, resultsPage, RESULTS_PAGE_SIZE);
  resultsPage = pagination.page;
  const pageItems = pagination.items;
  const globalQuery = normalizeSearchText(searchQuery);
  const dossierMatches = activeSpace === "all" && globalQuery ? matchDossiersQuery(searchQuery) : [];
  const allGlobalStatisticMatches = activeSpace === "all" && globalQuery
    ? (Array.isArray(statisticsData?.indicators) ? statisticsData.indicators : []).filter((indicator) => {
        const searchable = normalizeSearchText([indicator.label_fr, indicator.label_ar, getLocalizedStatisticField(indicator, "label", "ar"), indicator.description_fr, indicator.description_ar, getLocalizedStatisticField(indicator, "description", "ar"), indicator.source_name, indicator.unit_fr, indicator.unit_ar, getLocalizedStatisticField(indicator, "unit", "ar"), indicator.indicator_code].filter(Boolean).join(" "));
        return matchesSearchQuery(searchable, globalQuery);
      })
    : [];
  const globalStatisticWindow = getSearchResultWindow(allGlobalStatisticMatches, 12);
  const globalStatisticMatches = globalStatisticWindow.items;
  const combinedCount = filtered.length + globalStatisticWindow.total + dossierMatches.length;
  const suffix = lang === "ar" ? " نتيجة" : combinedCount > 1 ? " résultats" : " résultat";
  countBadge.textContent = `${combinedCount}${suffix}`;

  if (poleBanner) {
    if (selectedPolesFilter && activePoleLabel) {
      poleBanner.innerHTML = `
        <span>${escapeHtml(COPY[lang].activePoleBanner)} <strong>${escapeHtml(activePoleLabel)}</strong></span>
        <button type="button" class="link-btn" id="clear-pole-inline">${escapeHtml(COPY[lang].allPoles)} ✕</button>
      `;
      poleBanner.style.display = "flex";
      document.getElementById("clear-pole-inline")?.addEventListener("click", () => {
        selectedPolesFilter = null;
        activePoleLabel = "";
        renderResults();
      });
    } else {
      poleBanner.style.display = "none";
      poleBanner.innerHTML = "";
    }
  }

  if (!filtered.length && !globalStatisticMatches.length && !dossierMatches.length) {
    container.innerHTML = `<p class="empty-results">${escapeHtml(COPY[lang].noResults)}</p>`;
    return;
  }

  const documentResultsHtml = pageItems
    .map((item, idx) => {
      const isSaved = hasFavorite(favorites, item?.id) || favorites.includes(getItemKey(item));
      const st = getEffectiveStatus(item);
      const authorsText = Array.isArray(item.auteurs) && item.auteurs.length
        ? item.auteurs.join(", ")
        : (lang === "ar" ? "مؤلف غير مذكور" : "Auteur non renseigné");
      const venueText = item.revue_ou_institution || item.source_nom || "";
      const metaLeft = escapeHtml(item.date_publication || "");
      const spaceLabels = { chiffres: lang === "ar" ? "المغرب بالأرقام" : "Maroc en chiffres", veille: lang === "ar" ? "الرصد" : "Veille", science: lang === "ar" ? "الدراسات والبحث" : "Études & recherche", bibliotheque: lang === "ar" ? "المكتبة" : "Bibliothèque", academy: lang === "ar" ? "أكاديمية KITN" : "KITN Academy" };
      const itemSpaceLabel = spaceLabels[resolveItemSpace(item)] || "";
      const metaRight = escapeHtml(activeSpace === "all" ? itemSpaceLabel + " · " + (formatDocType(item.type_document) || formatPole(item.pole) || "") : (formatDocType(item.type_document) || formatPole(item.pole) || ""));
      const statusFlag = st === "archive"
        ? `<span class="flag-warn">${escapeHtml(COPY[lang].archivedBadge)}</span>`
        : (isFutureDate(item)
            ? `<span class="flag-warn">${escapeHtml(COPY[lang].futureBadge)}</span>`
            : (st === "a_verifier"
                ? `<span class="flag-warn">${escapeHtml(COPY[lang].unverifiedBadge)}</span>`
                : ""));
      const localizedSummary = getLocalizedSummary(item, lang);
      const resumeSnippet = localizedSummary
        ? `<p class="result-resume">${escapeHtml(localizedSummary)}</p>`
        : "";
      const safePdf = isSafeHttpUrl(item.pdf_direct) ? item.pdf_direct.trim() : "";
      const safeUrl = isSafeHttpUrl(item.url_publication) ? item.url_publication.trim() : "";
      const doiUrl = getDoiUrl(item.doi);
      const doiHtml = doiUrl
        ? `<a href="${escapeHtml(doiUrl)}" target="_blank" rel="noopener noreferrer">DOI ↗</a>`
        : "";
      const pdfHtml = safePdf
        ? `<a href="${escapeHtml(safePdf)}" target="_blank" rel="noopener noreferrer">${escapeHtml(COPY[lang].pdfLink)}</a>`
        : "";
      const sourceHtml = safeUrl
        ? `<a href="${escapeHtml(safeUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(COPY[lang].sourceLink)}</a>`
        : "";

      return `
        <article class="result-card">
          <div class="result-meta">
            <span>${metaLeft}</span>
            <span>${metaRight}</span>
          </div>
          ${statusFlag}
          <h3>${escapeHtml(item.titre_original || "")}</h3>
          <p class="result-authors">${escapeHtml(authorsText)}${venueText ? ` · ${escapeHtml(venueText)}` : ""}</p>
          ${resumeSnippet}
          <div class="result-actions">
            ${sourceHtml}
            ${doiHtml}
            ${pdfHtml}
            <button type="button" class="link-btn" data-open-index="${idx}">${escapeHtml(COPY[lang].detailsBtn)}</button>
            <button type="button" class="fav-btn ${isSaved ? "is-saved" : ""}" data-fav-index="${idx}">${isSaved ? "★ " : "☆ "}${escapeHtml(isSaved ? COPY[lang].savedBtn : COPY[lang].saveBtn)}</button>
          </div>
        </article>
      `;
    })
    .join("");
  const statisticResultsHtml = globalStatisticMatches.length
    ? `<section class="global-stat-results"><div class="global-stat-results-heading"><span class="mini-label">${lang === "ar" ? "نتائج إحصائية" : "INDICATEURS STATISTIQUES"}</span><strong>${lang === "ar" ? "بيانات المغرب" : "Les données du Maroc"}</strong></div>${globalStatisticMatches.map((indicator) => {
        const label = lang === "ar" ? (getLocalizedStatisticField(indicator, "label", "ar") || indicator.indicator_code) : (indicator.label_fr || indicator.label_ar || indicator.indicator_code);
        const description = lang === "ar" ? getLocalizedStatisticField(indicator, "description", "ar") : (indicator.description_fr || indicator.description_ar || "");
        const unit = lang === "ar" ? getLocalizedStatisticField(indicator, "unit", "ar") : (indicator.unit_fr || indicator.unit_ar || "");
        const latest = indicator.latest && indicator.latest.value !== null && indicator.latest.value !== undefined
          ? formatStatisticValue(indicator, indicator.latest.value) + (unit ? " " + unit : "")
          : "";
        return `<button type="button" class="global-stat-result" data-space-id="chiffres" data-stat-search-code="${escapeHtml(indicator.indicator_code || "")}"><span class="global-stat-result-type">${lang === "ar" ? "مؤشر إحصائي" : "Indicateur statistique"} · ${escapeHtml(indicator.indicator_code || "")}</span><strong>${escapeHtml(label)}</strong>${description ? `<span>${escapeHtml(description)}</span>` : ""}<small>${escapeHtml(indicator.source_name || "")}${latest ? " · " + escapeHtml(latest) : ""}</small></button>`;
      }).join("")}</section>`
    : "";
  const dossierResultsHtml = dossierMatches.length
    ? '<section class="global-dossier-results"><div class="global-stat-results-heading"><span class="mini-label">' + (lang === "ar" ? "ملفات موضوعاتية" : "DOSSIERS THÉMATIQUES") + '</span><strong>' + (lang === "ar" ? "استكشف القضايا المترابطة" : "Explorer les enjeux reliés") + '</strong></div><div class="global-dossier-results-grid">' +
      dossierMatches.map((dossier) => '<a href="' + dossier.path + '" data-dossier-route="' + dossier.path + '"><strong>' + escapeHtml(dossier.title[lang] || dossier.title.fr) + '</strong><span>' + escapeHtml(dossier.deck[lang] || dossier.deck.fr) + '</span><em>' + (lang === "ar" ? "فتح الملف" : "Ouvrir le dossier") + ' ↗</em></a>').join("") + '</div></section>'
    : "";
  const paginationHtml = pagination.pageCount > 1
    ? `<nav class="results-pagination" aria-label="${lang === "ar" ? "التنقل بين صفحات النتائج" : "Pagination des résultats"}">
        <button type="button" class="link-btn" data-results-page="${pagination.page - 1}" ${pagination.page <= 1 ? "disabled" : ""}>${lang === "ar" ? "السابق" : "Précédent"}</button>
        <span aria-live="polite">${lang === "ar" ? "صفحة" : "Page"} <strong>${pagination.page}</strong> / ${pagination.pageCount} <small>· ${pagination.startIndex + 1}–${pagination.endIndex} / ${pagination.total}</small></span>
        <button type="button" class="link-btn" data-results-page="${pagination.page + 1}" ${pagination.page >= pagination.pageCount ? "disabled" : ""}>${lang === "ar" ? "التالي" : "Suivant"}</button>
      </nav>`
    : "";
  container.innerHTML = dossierResultsHtml + documentResultsHtml + statisticResultsHtml + paginationHtml;

  container.querySelectorAll("[data-results-page]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const requestedPage = Number(btn.getAttribute("data-results-page"));
      if (!Number.isInteger(requestedPage)) return;
      resultsPage = requestedPage;
      renderResults();
      container.scrollIntoView({ block: "start", behavior: "smooth" });
    });
  });

  container.querySelectorAll("[data-open-index]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const i = Number(btn.getAttribute("data-open-index"));
      modalReturnFocus = btn;
      activeModalItem = pageItems[i] || null;
      renderModal();
    });
  });

  container.querySelectorAll("[data-fav-index]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const i = Number(btn.getAttribute("data-fav-index"));
      if (pageItems[i]) toggleFavorite(pageItems[i]);
    });
  });
}

const SPACE_VISUALS = {
  chiffres: {
    src: "https://images.pexels.com/photos/37401852/pexels-photo-37401852.jpeg?auto=compress&cs=tinysrgb&w=2000",
    altFr: "Vallée verdoyante de l’Ourika et villages du Haut Atlas",
    altAr: "وادي أوريكا الأخضر وقرى الأطلس الكبير",
    credit: "pierre matile · Pexels",
    url: "https://www.pexels.com/photo/breathtaking-landscape-of-the-atlas-mountains-morocco-37401852/",
    fallbackSrc: "https://images.pexels.com/photos/35024220/pexels-photo-35024220.jpeg?auto=compress&cs=tinysrgb&w=2000"
  },
  veille: {
    src: "https://images.pexels.com/photos/35024220/pexels-photo-35024220.jpeg?auto=compress&cs=tinysrgb&w=2000",
    altFr: "Rue animée de la médina de Fès et vie quotidienne de ses habitants",
    altAr: "شارع حيوي في المدينة القديمة بفاس ومشهد من الحياة اليومية",
    credit: "Abderrahmane Habibi · Pexels",
    url: "https://www.pexels.com/photo/vibrant-street-scene-in-fes-medina-morocco-35024220/",
    fallbackSrc: "https://images.pexels.com/photos/37401852/pexels-photo-37401852.jpeg?auto=compress&cs=tinysrgb&w=2000"
  },
  science: {
    src: "https://images.pexels.com/photos/15242929/pexels-photo-15242929.jpeg?auto=compress&cs=tinysrgb&w=2000",
    altFr: "Grande bibliothèque lumineuse sous une verrière, avec des étudiants en lecture",
    altAr: "مكتبة جامعية واسعة ومضيئة تحت سقف زجاجي، يتابع فيها الطلبة القراءة",
    credit: "Nida Topsakal · Pexels",
    url: "https://www.pexels.com/photo/people-sitting-in-library-15242929/",
    fallbackSrc: "https://images.pexels.com/photos/36733635/pexels-photo-36733635.jpeg?auto=compress&cs=tinysrgb&w=2000"
  },
  bibliotheque: {
    src: "https://images.pexels.com/photos/36733635/pexels-photo-36733635.jpeg?auto=compress&cs=tinysrgb&w=2000",
    altFr: "Salle de lecture chaleureuse avec des rayonnages baignés de lumière",
    altAr: "قاعة مطالعة دافئة تتخللها أشعة الشمس ورفوف الكتب",
    credit: "ilayda 0700 · Pexels",
    url: "https://www.pexels.com/photo/cozy-sunlit-reading-room-with-bookshelf-36733635/",
    fallbackSrc: "https://images.pexels.com/photos/15242929/pexels-photo-15242929.jpeg?auto=compress&cs=tinysrgb&w=2000"
  },
};

// If an external photograph fails, replace it with a verified KITN visual instead of leaving an empty frame.
document.addEventListener("error", (event) => {
  const image = event.target;
  if (!(image instanceof HTMLImageElement)) return;
  const visualFrame = image.closest(".space-cover, .observatory-chapter, .atlas-tile, .observatory-space, .observatory-hero-image");
  if (!visualFrame) return;
  const classSpace = [...visualFrame.classList].map((name) => name.match(/^space-cover--(.+)$/)?.[1]).find(Boolean);
  const space = visualFrame.dataset.spaceId || classSpace || "chiffres";
  const fallbackSrc = image.dataset.fallbackSrc || SPACE_VISUALS[space]?.fallbackSrc || SPACE_VISUALS.chiffres.fallbackSrc;
  if (!image.dataset.kitnFallbackApplied && fallbackSrc && image.src !== fallbackSrc) {
    image.dataset.kitnFallbackApplied = "true";
    image.src = fallbackSrc;
    return;
  }
  image.style.display = "none";
}, true);

function renderSafelyAfterAsync(context) {
  try {
    render();
    return true;
  } catch (error) {
    console.error(`KITN asynchronous render failed [${context}]:`, error);
    const notice = document.createElement("p");
    notice.className = "navigation-error";
    notice.setAttribute("role", "alert");

    notice.textContent = lang === "ar"
      ? "تعذر تحديث هذا الفضاء. يمكنك متابعة استخدام بقية KITN."
      : "Une erreur a empêché la mise à jour de cet espace. Les autres fonctions restent disponibles.";
    document.getElementById("app")?.prepend(notice);
    return false;
  }
}

function renderSectionSafely(sectionName, renderer) {
  try {
    return renderer();
  } catch (error) {
    console.error(`KITN section render failed [${sectionName}]:`, error);
    const message = lang === "ar"
      ? "تعذر تحميل هذا الجزء. يمكنك متابعة استخدام بقية KITN."
      : "Cette partie n’a pas pu être chargée. Vous pouvez continuer à utiliser les autres espaces de KITN.";
    return `<section class="render-fallback" role="status" data-render-fallback="${escapeHtml(sectionName)}"><span class="mini-label">KITN · ${escapeHtml(sectionName)}</span><p>${escapeHtml(message)}</p></section>`;
  }
}

function renderSpaceVisual(space) {
  const visual = SPACE_VISUALS[space];
  if (!visual) return "";
  const isAr = lang === "ar";
  const spaceLabel = SPACES[lang].find((item) => item.id === space)?.label || "";
  const description = SPACE_DESCRIPTIONS[lang][space] || "";
  return `
    <div class="space-cover space-cover--${escapeHtml(space)}">
      <img class="space-cover-image" src="${visual.src}" alt="${escapeHtml(isAr ? visual.altAr : visual.altFr)}" loading="eager" decoding="async" />
      <div class="space-cover-shade" aria-hidden="true"></div>
      <div class="space-cover-content">
        <span class="space-cover-kicker">${escapeHtml(isAr ? "اكتشف KITN" : "EXPLORER KITN")} <span aria-hidden="true">/</span> ${escapeHtml(spaceLabel)}</span>
        <h1>${escapeHtml(spaceLabel)}</h1>
        <p>${escapeHtml(description)}</p>
        <span class="count-badge space-cover-count" id="index-count">0</span>
      </div>
      <div class="space-cover-credit">
        <a href="${visual.url}" target="_blank" rel="noopener noreferrer">${escapeHtml(visual.credit)}</a>
        ${visual.licenseUrl ? `<a href="${visual.licenseUrl}" target="_blank" rel="noopener noreferrer">${escapeHtml(visual.licenseLabel)}</a>` : ""}
      </div>
    </div>`;
}

function render() {

  // Local contribution tools are not a public navigation space; keep old sessions safe.
  if (activeSpace === "contribuer") activeSpace = "all";
  const c = COPY[lang];
  const themes = THEMES[lang];
  const principles = PRINCIPLES[lang];
  const spaces = SPACES[lang];
  const activeTheme = themes[selectedThemeIndex] || themes[0];
  const activeSpaceObj = spaces.find((s) => s.id === activeSpace) || spaces[0];
  const activeArticleItem = activeArticleId ? indexItems.find((item) => getItemKey(item) === activeArticleId) || null : null;
  const activeDossier = activeDossierId && activeDossierId !== "index" ? findDossierById(activeDossierId) : null;
  const isDossierPage = Boolean(activeDossierId);
  const normalizedCurrentPath = window.location.pathname.replace(/\/+$/, "") || "/";
  const currentEditorialSubroute = EDITORIAL_SUBROUTES[normalizedCurrentPath];
  const scienceDirectoryView = currentEditorialSubroute?.directory || "";
  const isKnownPublicRoute = Object.values(SPACE_PATHS).includes(normalizedCurrentPath)
    || Object.prototype.hasOwnProperty.call(EDITORIAL_SUBROUTES, normalizedCurrentPath)
    || normalizedCurrentPath === "/dossiers"
    || DOSSIERS.some((dossier) => dossier.path === normalizedCurrentPath)
    || Boolean(activeArticleItem);
  const isNotFoundPage = !isKnownPublicRoute;
  if (isDossierPage && !statisticsLoaded && !statisticsLoading) initStatistics({ renderOnStart: false });
  if (isDossierPage && activeDossier?.regionalCodes?.length && !regionalStatisticsLoaded && !regionalStatisticsLoading) initRegionalStatistics();
  document.title = isNotFoundPage
    ? (lang === "ar" ? "الصفحة غير موجودة | KITN" : "Page introuvable | KITN")
    : activeArticleItem
    ? `${activeArticleItem.titre_original || "Publication"} | KITN`
    : activeDossier
      ? `${activeDossier.title[lang] || activeDossier.title.fr} | KITN`
      : activeDossierId === "index"
        ? (lang === "ar" ? "الملفات الموضوعاتية | KITN" : "Dossiers thématiques | KITN")
        : activeSpace === "all"
          ? "KITN — De l'information à la maîtrise"
          : `${activeSpaceObj.label} | KITN`;
  const canonical = document.querySelector('link[rel="canonical"]');
  if (canonical) canonical.href = new URL(window.location.pathname, window.location.origin).href;
  const description = document.querySelector('meta[name="description"]');
  if (description) {
    const descriptions = {
      all: "KITN — Observatoire indépendant : veille stratégique, recherche, statistiques du Maroc et bibliothèque documentaire.",
      chiffres: "Explorer les indicateurs économiques et sociaux du Maroc, leurs évolutions et les comparaisons régionales documentées.",
      veille: "Suivre les actualités, les institutions et les transformations du Maroc à travers une veille documentaire sourcée.",
      science: "Consulter les publications scientifiques, leurs résumés français, auteurs, références et DOI sur le Maroc.",
      bibliotheque: "Retrouver les rapports, études et documents institutionnels de référence consacrés au Maroc.",
      academy: "Découvrir les ressources pédagogiques, fiches de révision et supports de préparation de KITN Academy."
    };
    description.content = isNotFoundPage
      ? (lang === "ar" ? "الصفحة المطلوبة غير متاحة." : "La page demandée est introuvable.")
      : activeDossier ? (activeDossier.deck[lang] || activeDossier.deck.fr) : (isDossierPage ? (lang === "ar" ? "ملفات موضوعاتية تربط البيانات والرصد والأبحاث والتقارير." : "Dossiers thématiques reliant données, veille, recherche et rapports.") : (descriptions[activeSpace] || descriptions.all));
  }
  const isDedicatedSpace = activeSpace !== "all";
  const allPoleKeys = Object.keys(POLE_LABELS[lang]);
  const availableTypes = [...new Set(indexItems.map((it) => it.type_document).filter(Boolean))];
  const availableDocLangs = [...new Set(indexItems.map((it) => it.langue_originale).filter(Boolean))];
  const scienceItems = indexItems.filter((it) => resolveItemSpace(it) === "science");
  const scienceYears = [...new Set(scienceItems
    .map((it) => String(it.date_publication || "").slice(0, 4))
    .filter((year) => /^\d{4}$/.test(year)))]
    .sort((a, b) => b.localeCompare(a));
  const scienceWithAbstract = scienceItems.filter((it) => String(it.resume || "").trim()).length;
  const scienceWithDoi = scienceItems.filter((it) => getDoiUrl(it.doi)).length;
  const scienceNeedsReview = scienceItems.filter((it) => isFutureDate(it) || it.statut_validation === "a_verifier").length;
  const scienceFutureDateCount = scienceItems.filter((it) => isFutureDate(it)).length;

  const visibleItems = indexItems.filter((it) => !isFutureDate(it));
  const homeFeaturedItems = getHomeFeaturedItems(visibleItems, { getSpace: resolveItemSpace, getKey: getItemKey, limit: 5 });
  const scienceVisibleCount = visibleItems.filter((it) => resolveItemSpace(it) === "science").length;
  const scienceCount = scienceVisibleCount;
  const statsCount = visibleItems.filter((it) => resolveItemSpace(it) === "chiffres").length;
  const libraryCount = visibleItems.filter((it) => resolveItemSpace(it) === "bibliotheque").length;
  const watchCount = visibleItems.filter((it) => resolveItemSpace(it) === "veille").length;
  const hubCards = spaces.filter((s) => s.id !== "all");

  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

  const app = document.getElementById("app");
  if (!app) return;

  app.innerHTML = `
    <a class="skip-link" href="#main-content">${lang === "ar" ? "انتقل إلى المحتوى الرئيسي" : "Aller au contenu principal"}</a>
    <header class="topbar">
      <a href="/" class="brand" id="brand-home" data-space-id="all">
        <span class="brand-mark">K</span>
        <span class="brand-name">KITN<span class="brand-dot">.</span></span>
        <span class="brand-author">by Hamza</span>
      </a>
      <nav class="nav ${mobileMenuOpen ? "is-open" : ""}" id="main-nav" aria-label="${lang === "ar" ? "التنقل الرئيسي" : "Navigation principale"}">
        <a class="nav-link ${activeSpace === "all" ? "is-active" : ""}" href="/" data-space-id="all" ${activeSpace === "all" && !activeArticleItem ? 'aria-current="page"' : ""}>${lang === "ar" ? "الرئيسية" : "Accueil"}</a>
        <div class="nav-group ${mobileOpenSubmenu === "chiffres" ? "is-open" : ""}">
          <div class="nav-group-header">
            <a class="nav-link nav-parent ${activeSpace === "chiffres" ? "is-active" : ""}" href="/maroc-en-chiffres" data-space-id="chiffres" ${activeSpace === "chiffres" ? 'aria-current="page"' : ""}>${lang === "ar" ? "المغرب بالأرقام" : "Maroc en chiffres"}</a>
            <button type="button" class="nav-submenu-toggle" data-submenu-toggle="chiffres" aria-label="${lang === "ar" ? "فتح القائمة الفرعية" : "Ouvrir le sous-menu"}" aria-expanded="${mobileOpenSubmenu === "chiffres"}" aria-controls="nav-submenu-chiffres"><span aria-hidden="true">⌄</span></button>
          </div>
          <div class="nav-dropdown" id="nav-submenu-chiffres">
            <a href="/maroc-en-chiffres/indicateurs-nationaux" data-space-id="chiffres" data-editorial-route="/maroc-en-chiffres/indicateurs-nationaux">${lang === "ar" ? "المؤشرات الوطنية" : "Indicateurs nationaux"}</a>
            <a href="/maroc-en-chiffres/regions" data-space-id="chiffres" data-editorial-route="/maroc-en-chiffres/regions">${lang === "ar" ? "المقارنة الجهوية" : "Comparaison régionale"}</a>
            <a href="/maroc-en-chiffres/economie-finances" data-space-id="chiffres" data-editorial-route="/maroc-en-chiffres/economie-finances">${lang === "ar" ? "الاقتصاد والمالية" : "Économie & finances publiques"}</a>
            <a href="/maroc-en-chiffres/developpement-humain" data-space-id="chiffres" data-editorial-route="/maroc-en-chiffres/developpement-humain">${lang === "ar" ? "المجتمع والتنمية" : "Société & développement humain"}</a>
          </div>
        </div>
        <div class="nav-group ${mobileOpenSubmenu === "veille" ? "is-open" : ""}">
          <div class="nav-group-header">
            <a class="nav-link nav-parent ${activeSpace === "veille" ? "is-active" : ""}" href="/veille" data-space-id="veille" ${activeSpace === "veille" ? 'aria-current="page"' : ""}>${lang === "ar" ? "الرصد" : "Veille"}</a>
            <button type="button" class="nav-submenu-toggle" data-submenu-toggle="veille" aria-label="${lang === "ar" ? "فتح القائمة الفرعية" : "Ouvrir le sous-menu"}" aria-expanded="${mobileOpenSubmenu === "veille"}" aria-controls="nav-submenu-veille"><span aria-hidden="true">⌄</span></button>
          </div>
          <div class="nav-dropdown" id="nav-submenu-veille">
            <a href="/veille/actualites-institutions" data-space-id="veille" data-editorial-route="/veille/actualites-institutions">${lang === "ar" ? "الأخبار والمؤسسات" : "Actualités & institutions"}</a>
            <a href="/veille/gouvernance" data-space-id="veille" data-editorial-route="/veille/gouvernance">${lang === "ar" ? "المؤسسات والحكامة" : "Institutions & gouvernance"}</a>
            <a href="/veille/securite-affaires-interieures" data-space-id="veille" data-editorial-route="/veille/securite-affaires-interieures">${lang === "ar" ? "الأمن والشؤون الداخلية" : "Sécurité & affaires intérieures"}</a>
                      <a href="/veille/relations-internationales" data-space-id="veille" data-editorial-route="/veille/relations-internationales">${lang === "ar" ? "العلاقات الدولية" : "Relations internationales"}</a>
          </div>
        </div>
        <div class="nav-group ${mobileOpenSubmenu === "science" ? "is-open" : ""}">
          <div class="nav-group-header">
            <a class="nav-link nav-parent ${activeSpace === "science" ? "is-active" : ""}" href="/etudes-recherche" data-space-id="science" ${activeSpace === "science" ? 'aria-current="page"' : ""}>${lang === "ar" ? "الدراسات والبحث" : "Études & recherche"}</a>
            <button type="button" class="nav-submenu-toggle" data-submenu-toggle="science" aria-label="${lang === "ar" ? "فتح القائمة الفرعية" : "Ouvrir le sous-menu"}" aria-expanded="${mobileOpenSubmenu === "science"}" aria-controls="nav-submenu-science"><span aria-hidden="true">⌄</span></button>
          </div>
          <div class="nav-dropdown" id="nav-submenu-science">
            <button type="button" data-space-id="science">${lang === "ar" ? "المنشورات العلمية" : "Publications scientifiques"}</button>
            <a href="/etudes-recherche/recherche-scientifique" data-space-id="science" data-editorial-route="/etudes-recherche/recherche-scientifique">${lang === "ar" ? "البحث العلمي" : "Recherche scientifique"}</a>
            <a href="/etudes-recherche/auteurs" data-space-id="science" data-editorial-route="/etudes-recherche/auteurs">${lang === "ar" ? "المؤلفون والباحثون" : "Auteurs & chercheurs"}</a>
            <a href="/etudes-recherche/disciplines" data-space-id="science" data-editorial-route="/etudes-recherche/disciplines">${lang === "ar" ? "مجالات البحث" : "Domaines de recherche"}</a>
          </div>
        </div>
        <div class="nav-group ${mobileOpenSubmenu === "bibliotheque" ? "is-open" : ""}">
          <div class="nav-group-header">
            <a class="nav-link nav-parent ${activeSpace === "bibliotheque" ? "is-active" : ""}" href="/bibliotheque" data-space-id="bibliotheque" ${activeSpace === "bibliotheque" ? 'aria-current="page"' : ""}>${lang === "ar" ? "المكتبة" : "Bibliothèque"}</a>
            <button type="button" class="nav-submenu-toggle" data-submenu-toggle="bibliotheque" aria-label="${lang === "ar" ? "فتح القائمة الفرعية" : "Ouvrir le sous-menu"}" aria-expanded="${mobileOpenSubmenu === "bibliotheque"}" aria-controls="nav-submenu-bibliotheque"><span aria-hidden="true">⌄</span></button>
          </div>
          <div class="nav-dropdown" id="nav-submenu-bibliotheque">
            <a href="/bibliotheque/rapports" data-space-id="bibliotheque" data-editorial-route="/bibliotheque/rapports">${lang === "ar" ? "التقارير" : "Rapports"}</a>
            <a href="/bibliotheque/documents-institutionnels" data-space-id="bibliotheque" data-editorial-route="/bibliotheque/documents-institutionnels">${lang === "ar" ? "الوثائق المؤسساتية" : "Documents institutionnels"}</a>
            <a href="/bibliotheque/archives" data-space-id="bibliotheque" data-editorial-route="/bibliotheque/archives">${lang === "ar" ? "الأرشيف" : "Archives"}</a>
          </div>
        </div>
        <a class="nav-link ${activeSpace === "academy" ? "is-active" : ""}" href="/academy" data-space-id="academy" ${activeSpace === "academy" ? 'aria-current="page"' : ""}>${lang === "ar" ? "أكاديمية KITN" : "KITN Academy"}</a>
        <a class="nav-link ${isDossierPage ? "is-active" : ""}" href="/dossiers" data-dossier-route="/dossiers" ${isDossierPage ? "aria-current=\"page\"" : ""}>${lang === "ar" ? "الملفات" : "Dossiers"}</a>
      </nav>
      <div class="topbar-actions">
        ${isDedicatedSpace || isDossierPage ? `<button type="button" class="lang" id="back-portal-top" data-space-id="all">${escapeHtml(c.backPortalBtn)}</button>` : ""}
        <button type="button" class="menu-toggle" id="menu-toggle" aria-expanded="${mobileMenuOpen}" aria-controls="main-nav">${c.menuBtn}</button>
        <button type="button" class="lang" id="lang-toggle">${c.langBtn}</button>
      </div>
    </header>

    <main id="main-content" tabindex="-1">
    ${isNotFoundPage ? `<section class="not-found-page"><span class="observatory-eyebrow">KITN / 404</span><h1>${lang === "ar" ? "هذه الصفحة غير موجودة" : "Cette page n’existe pas."}</h1><p>${lang === "ar" ? "قد يكون الرابط غير صحيح أو أن الصفحة لم تعد متاحة." : "Le lien est peut-être incorrect ou cette page n’est plus disponible."}</p><a class="btn primary" href="/" data-space-id="all">${lang === "ar" ? "العودة إلى الرئيسية" : "Retour à l’accueil"} ↗</a></section>` : ""}
    ${!isNotFoundPage && activeArticleItem ? renderArticlePage(activeArticleItem) : ""}
    ${!isNotFoundPage && isDossierPage && !activeArticleItem ? renderDossierView(buildDossierViewContext()) : ""}
    ${!isNotFoundPage && !isDedicatedSpace && !isDossierPage ? `
      <section class="observatory-hero" aria-labelledby="home-title">
        <div class="observatory-hero-image" data-space-id="veille">
          <img data-fallback-src="https://images.pexels.com/photos/35024220/pexels-photo-35024220.jpeg?auto=compress&cs=tinysrgb&w=2000" src="https://images.pexels.com/photos/29735561/pexels-photo-29735561.jpeg?auto=compress&cs=tinysrgb&w=2400" alt="${lang === "ar" ? "أفق الدار البيضاء ومركزها المالي على المحيط الأطلسي" : "Casablanca, son quartier financier et l’Atlantique"}" fetchpriority="high" decoding="async" />
        </div>
        <div class="observatory-hero-shade"></div>
        <div class="observatory-hero-content">
          <p class="observatory-eyebrow"><span></span>${lang === "ar" ? "مرصد مستقل للمغرب" : "MOROCCO · OBSERVATOIRE INDÉPENDANT"}</p>
          <p class="observatory-overline">KITN / ${lang === "ar" ? "المغرب" : "MAROC"}</p>
          <h1 id="home-title">${lang === "ar" ? "قراءة المغرب،" : "Lire le Maroc,"}<br /><em>${lang === "ar" ? "لفهم تحوّلاته." : "pour comprendre ses mutations."}</em></h1>
          <p class="observatory-lead">${lang === "ar" ? "بيانات موثقة، ورصد، وأبحاث ووثائق لفهم التحولات الاقتصادية والمؤسساتية والترابية والاجتماعية للمغرب." : "Données documentées, veille, recherches et archives pour comprendre les transformations économiques, institutionnelles, territoriales et sociales du Maroc."}</p>
          <div class="observatory-actions">
            <button type="button" class="btn primary" data-space-id="chiffres">${lang === "ar" ? "استكشف المرصد" : "Explorer l’observatoire"} <span>↗</span></button>
            <button type="button" class="text-link" data-space-id="veille">${lang === "ar" ? "متابعة المستجدات" : "Suivre les évolutions"} <span>→</span></button>
          </div>
        </div>
        <div class="observatory-hero-foot">
          <span>${lang === "ar" ? "الدار البيضاء · المحيط الأطلسي" : "CASABLANCA · ATLANTIQUE"}</span>
          <a href="https://www.pexels.com/photo/modern-skyline-of-casablanca-with-moroccan-flags-29735561/" target="_blank" rel="noopener noreferrer">Rahib Oussama · Pexels</a>
        </div>
        <div class="observatory-scroll" aria-hidden="true"><span></span>${lang === "ar" ? "اكتشف" : "DÉCOUVRIR"}</div>
        <nav class="observatory-chapters" aria-label="${lang === "ar" ? "استكشف فضاءات KITN" : "Explorer les espaces KITN"}">
          <span class="observatory-chapters-label">${lang === "ar" ? "استكشف حسب الموضوع" : "EXPLORER PAR ESPACE"}</span>
          ${["chiffres", "veille", "science", "bibliotheque"].map((id) => spaces.find((sp) => sp.id === id)).filter(Boolean).map((sp, i) => {
            const visual = SPACE_VISUALS[sp.id];
            const count = visibleItems.filter((item) => resolveItemSpace(item) === sp.id).length;
            return `<button type="button" class="observatory-chapter" data-space-id="${sp.id}">
              <span class="observatory-chapter-image">${visual ? `<img src="${visual.src}" alt="" loading="lazy" decoding="async" />` : ""}</span>
              <span class="observatory-chapter-copy"><small>0${i + 1} / KITN</small><strong>${escapeHtml(sp.label)}</strong><em>${escapeHtml(count.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))} ${lang === "ar" ? "مادة" : "ressources"}</em></span>
              <span class="observatory-chapter-arrow" aria-hidden="true">↗</span>
            </button>`;
          }).join("")}
        </nav>
      </section>

      <section class="observatory-intro">
        <div class="observatory-intro-label">${lang === "ar" ? "فكرة KITN" : "L’INTENTION KITN"}</div>
        <div class="observatory-intro-copy">
          <h2>${lang === "ar" ? "لا نكتفي بتجميع المعلومات." : "Ne pas seulement accumuler l’information."}<br /><em>${lang === "ar" ? "بل نربطها ونفهمها." : "La relier. La comprendre."}</em></h2>
          <p>${lang === "ar" ? "مشروع مستقل يجمع المؤشرات والمصادر والأبحاث والوثائق في فضاء واحد، ويمنحها سياقاً يساعد على قراءة المغرب بعمق." : "Un projet indépendant qui rapproche indicateurs, sources, recherches et documents dans un même espace — pour donner du contexte aux faits et du sens aux évolutions."}</p>
        </div>
        <div class="observatory-motto">DE L’INFORMATION<br />À LA MAÎTRISE.</div>
      </section>

      <div class="home-legacy-data" hidden aria-hidden="true">
        <div class="principles-grid">
          <div><span>${escapeHtml(indexLoading ? c.indexLoading : indexLoadFailed ? c.indexUnavailable : visibleItems.length.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))}</span></div>
        </div>
        <div class="themes-grid"></div>
      </div>

      <section class="observatory-facts" aria-label="${lang === "ar" ? "مؤشرات KITN" : "Repères KITN"}">
        <div class="observatory-fact-main"><strong>${escapeHtml(indexLoading ? c.indexLoading : indexLoadFailed ? c.indexUnavailable : visibleItems.length.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))}</strong><span>${lang === "ar" ? "مادة مفهرسة" : "RESSOURCES INDEXÉES"}</span></div>
        <div><strong>${escapeHtml(indexLoading ? c.indexLoading : indexLoadFailed ? c.indexUnavailable : scienceCount.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))}</strong><span>${lang === "ar" ? "دراسات وأبحاث" : "ÉTUDES & RECHERCHE"}</span></div>
        <div><strong>${escapeHtml(indexLoading ? c.indexLoading : indexLoadFailed ? c.indexUnavailable : statsCount.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))}</strong><span>${lang === "ar" ? "مؤشرات وبيانات" : "CHIFFRES & DONNÉES"}</span></div>
        <div><strong>${escapeHtml(indexLoading ? c.indexLoading : indexLoadFailed ? c.indexUnavailable : watchCount.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))}</strong><span>${lang === "ar" ? "مواد الرصد" : "VEILLE DOCUMENTAIRE"}</span></div>
      </section>

      <section class="observatory-atlas" aria-labelledby="atlas-title">
        <div class="observatory-atlas-intro">
          <span class="observatory-kicker">${lang === "ar" ? "المغرب من زوايا متعددة" : "LE MAROC, À PLUSIEURS ÉCHELLES"}</span>
          <h2 id="atlas-title">${lang === "ar" ? "من المجال إلى القرار." : "Du territoire aux décisions."}</h2>
          <p>${lang === "ar" ? "افهم التحولات من خلال المدن والمجالات والمؤسسات والمعرفة." : "Lire les transformations du pays à travers ses territoires, ses institutions et les savoirs qui les éclairent."}</p>
        </div>
        <div class="observatory-atlas-grid">
          <button type="button" class="atlas-tile atlas-tile--territory" data-space-id="chiffres">
            <img src="https://images.pexels.com/photos/37700545/pexels-photo-37700545.jpeg?auto=compress&cs=tinysrgb&w=2000" alt="${lang === "ar" ? "طريق جبلي وسط جبال الأطلس بالمغرب" : "Route de montagne au cœur du Haut Atlas marocain"}" loading="lazy" decoding="async" />
            <span class="atlas-tile-overlay"></span>
            <span class="atlas-tile-content"><small>01 · ${lang === "ar" ? "المجال" : "TERRITOIRES"}</small><strong>${lang === "ar" ? "المغرب بكل جهاته" : "Le Maroc, dans toutes ses régions"}</strong><em>${lang === "ar" ? "المؤشرات والفوارق المجالية" : "Indicateurs et réalités territoriales"} ↗</em></span>
          </button>
          <button type="button" class="atlas-tile atlas-tile--institutions" data-space-id="veille">
            <img src="https://images.pexels.com/photos/34357216/pexels-photo-34357216.jpeg?auto=compress&cs=tinysrgb&w=2000" alt="${lang === "ar" ? "عمارة حضرية حديثة في الدار البيضاء" : "Architecture urbaine contemporaine à Casablanca"}" loading="lazy" decoding="async" />
            <span class="atlas-tile-overlay"></span>
            <span class="atlas-tile-content"><small>02 · ${lang === "ar" ? "المؤسسات" : "INSTITUTIONS"}</small><strong>${lang === "ar" ? "قراءة التحولات والقرارات" : "Comprendre les choix publics"}</strong><em>${lang === "ar" ? "الحكامة والسياسات العمومية" : "Gouvernance et politiques publiques"} ↗</em></span>
          </button>
          <button type="button" class="atlas-tile atlas-tile--knowledge" data-space-id="science">
            <img src="https://images.pexels.com/photos/6549627/pexels-photo-6549627.jpeg?auto=compress&cs=tinysrgb&w=2000" alt="${lang === "ar" ? "طلبة وباحثون يعملون معاً داخل مكتبة جامعية مضيئة" : "Étudiants et chercheurs réunis dans une bibliothèque universitaire lumineuse"}" loading="lazy" decoding="async" />
            <span class="atlas-tile-overlay"></span>
            <span class="atlas-tile-content"><small>03 · ${lang === "ar" ? "المعرفة" : "CONNAISSANCES"}</small><strong>${lang === "ar" ? "ربط البحث بالواقع" : "Relier la recherche au réel"}</strong><em>${lang === "ar" ? "دراسات وتحليلات موثقة" : "Études et analyses documentées"} ↗</em></span>
          </button>
        </div>
      </section>

      <section class="observatory-spaces" id="observatory-space-index">
        <div class="observatory-section-head">
          <div><span class="observatory-kicker">${lang === "ar" ? "استكشف KITN" : "EXPLORER KITN · 01"}</span><h2>${lang === "ar" ? "أربع زوايا لفهم بلد." : "Quatre façons de lire un pays."}</h2></div>
          <p>${lang === "ar" ? "من المؤشرات إلى الوثائق، لكل فضاء دوره في بناء صورة أكثر وضوحاً." : "Des indicateurs aux archives, chaque espace éclaire une facette des transformations du Maroc."}</p>
        </div>
        <div class="home-space-grid observatory-space-grid">
          ${spaces.filter((sp) => !["all", "contribuer"].includes(sp.id)).map((sp, i) => {
            const visual = SPACE_VISUALS[sp.id];
            const count = visibleItems.filter((item) => matchesSpace(item, sp.id)).length;
            const index = String(i + 1).padStart(2, "0");
            return `
              <button type="button" class="home-space-card observatory-space observatory-space--${sp.id}" data-space-id="${sp.id}">
                <span class="home-space-image">
                  ${visual ? `<img src="${visual.src}" alt="${escapeHtml(lang === "ar" ? visual.altAr : visual.altFr)}" loading="lazy" decoding="async" />` : ""}
                  <span class="home-space-image-index">${index}</span>
                  <span class="observatory-space-arrow" aria-hidden="true">↗</span>
                </span>
                <span class="observatory-space-copy">
                  <span class="observatory-space-meta">${lang === "ar" ? "فضاء KITN" : "ESPACE KITN"} · ${escapeHtml(count.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA"))} ${lang === "ar" ? "مادة" : "ressources"}</span>
                  <strong>${escapeHtml(sp.label)}</strong>
                  <p>${escapeHtml(SPACE_DESCRIPTIONS[lang][sp.id] || "")}</p>
                  <span class="observatory-space-link">${lang === "ar" ? "اكتشف الفضاء" : "Découvrir l’espace"} <b>↗</b></span>
                </span>
              </button>`;
          }).join("")}
        </div>
      </section>

      <section class="observatory-editorial">
        <div class="observatory-section-head">
          <div><span class="observatory-kicker">${lang === "ar" ? "من قاعدة KITN" : "DANS LES RESSOURCES · 02"}</span><h2>${lang === "ar" ? "لفهم ما يتغير." : "Pour comprendre ce qui change."}</h2></div>
          <button type="button" class="observatory-text-link" data-space-id="bibliotheque">${lang === "ar" ? "كل الوثائق" : "Toute la bibliothèque"} ↗</button>
        </div>
        <div class="observatory-stories home-featured-grid">
          ${indexLoading
            ? `<p class="empty-results">${escapeHtml(c.indexLoading)}</p>`
            : indexLoadFailed
              ? `<p class="empty-results">${escapeHtml(c.indexUnavailable)}</p>`
              : homeFeaturedItems.slice(0, 4).map((item, i) => {
                const summary = getEditorialSummary(item, lang);
                const spaceName = spaces.find((space) => space.id === resolveItemSpace(item))?.label || formatPole(item.pole);
                return `
                  <article class="observatory-story">
                    <span class="observatory-story-number">${String(i + 1).padStart(2, "0")}</span>
                    <div class="observatory-story-body">
                      <div class="observatory-story-meta"><span>${escapeHtml(spaceName)}</span><span>${escapeHtml(item.date_publication || "—")}</span></div>
                      <h3>${escapeHtml(item.titre_original || "")}</h3>
                      <p>${escapeHtml(summary.text ? summary.text.slice(0, 210) + (summary.text.length > 210 ? "…" : "") : c.noAbstract)}</p>
                      <button type="button" data-open-home-item="${escapeHtml(getItemKey(item))}">${lang === "ar" ? "قراءة المادة" : "Lire la publication"} <span>↗</span></button>
                    </div>
                  </article>`;
              }).join("")}
        </div>
      </section>

      <section class="observatory-dossiers" id="observatory-dossiers">
        <div class="observatory-section-head">
          <div><span class="observatory-kicker">${lang === "ar" ? "ملفات KITN" : "DOSSIERS · 04"}</span><h2>${lang === "ar" ? "قضايا مترابطة، قراءة واحدة." : "Des enjeux reliés, une lecture d’ensemble."}</h2></div>
          <a class="observatory-text-link" href="/dossiers" data-dossier-route="/dossiers">${lang === "ar" ? "كل الملفات" : "Tous les dossiers"} ↗</a>
        </div>
        <div class="home-dossier-grid">${renderDossierHomeCards()}</div>
      </section>

      <section class="observatory-themes" id="observatory-theme-index">
        <div class="observatory-section-head">
          <div><span class="observatory-kicker">${lang === "ar" ? "القضايا الكبرى" : "LES GRANDS ENJEUX · 03"}</span><h2>${lang === "ar" ? "ستة محاور، صورة واحدة." : "Six angles pour prendre du recul."}</h2></div>
          <p>${lang === "ar" ? "محاور مترابطة لتجاوز الأخبار اليومية وفهم الديناميات العميقة." : "Des champs complémentaires pour dépasser l’actualité et retrouver les dynamiques de fond."}</p>
        </div>
        <div class="observatory-theme-list">
          ${themes.map((th, i) => `
            <button type="button" class="observatory-theme-row ${i === selectedThemeIndex ? "is-active" : ""}" data-theme-idx="${i}">
              <span>${th.num}</span><strong>${escapeHtml(th.title)}</strong><span>${escapeHtml(th.desc)}</span><b>↗</b>
            </button>
          `).join("")}
        </div>
        <div class="observatory-theme-detail">
          <div><strong>${escapeHtml(activeTheme.title)}</strong><p>${escapeHtml(activeTheme.detail)}</p></div>
          <button type="button" id="filter-by-theme">${escapeHtml(c.openPole)} <span>↗</span></button>
        </div>
      </section>
    ` : ""}
    ${!isNotFoundPage && isDedicatedSpace && !isDossierPage ? `
    <section class="section" id="research">
      <div class="space-page-heading">
        ${renderSectionSafely("cover", () => renderSpaceVisual(activeSpace))}
        <nav class="space-chapter-rail" aria-label="${lang === "ar" ? "فضاءات أخرى" : "Explorer les autres espaces"}">
          <span class="space-chapter-rail-label">${lang === "ar" ? "واصل الاستكشاف" : "POURSUIVRE L’EXPLORATION"}</span>
          ${spaces.filter((sp) => !["all", "contribuer", activeSpace].includes(sp.id)).map((sp) => `<button type="button" data-space-id="${sp.id}">${escapeHtml(sp.label)} <span aria-hidden="true">↗</span></button>`).join("")}
        </nav>
      </div>

      ${activeSpace === "chiffres" ? renderSectionSafely("statistics", renderStatisticsDashboard) : ""}
      ${activeSpace === "bibliotheque" ? renderSectionSafely("library", renderLibraryDirectory) : ""}
      ${activeSpace === "veille" ? renderSectionSafely("watch", renderWatchDashboard) : ""}
      ${activeSpace === "academy" ? renderSectionSafely("academy", renderAcademyDirectory) : ""}
      ${activeSpace === "science" && scienceDirectoryView ? renderSectionSafely("science-directory", () => renderScienceDirectory(scienceDirectoryView)) : ""}

      ${activeSpace === "contribuer" ? `
        <form class="manual-form" id="manual-form">
          <h3>${escapeHtml(c.manualTitle)}</h3>
          <p>${escapeHtml(c.manualSub)}</p>
          <div class="manual-grid">
            <label>
              <span>${escapeHtml(c.manualLabelTitle)}</span>
              <input type="text" id="m-title" required />
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelType)}</span>
              <select id="m-type">
                ${Object.entries(DOC_TYPES[lang]).map(([k, lbl]) => `<option value="${k}">${escapeHtml(lbl)}</option>`).join("")}
              </select>
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelSpace)}</span>
              <select id="m-space">
                ${spaces.filter((s) => !["all", "contribuer"].includes(s.id)).map((s) => `<option value="${s.id}">${escapeHtml(s.label)}</option>`).join("")}
              </select>
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelPole)}</span>
              <select id="m-pole">
                ${allPoleKeys.map((pk) => `<option value="${pk}">${escapeHtml(formatPole(pk))}</option>`).join("")}
              </select>
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelDate)}</span>
              <input type="date" id="m-date" value="${REFERENCE_DATE}" />
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelVenue)}</span>
              <input type="text" id="m-venue" />
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelKeywords)}</span>
              <input type="text" id="m-keywords" />
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelUrl)}</span>
              <input type="url" id="m-url" placeholder="https://..." />
            </label>
            <label>
              <span>${escapeHtml(c.manualLabelPdf)}</span>
              <input type="url" id="m-pdf" placeholder="https://..." />
            </label>
          </div>
          <label class="manual-resume-field">
            <span>${escapeHtml(c.manualLabelResume)}</span>
            <textarea id="m-resume" rows="3"></textarea>
          </label>
          <label class="manual-resume-field">
            <span>${escapeHtml(c.manualLabelAnalysis)}</span>
            <textarea id="m-analysis" rows="2"></textarea>
          </label>
          <div class="manual-actions">
            <button type="submit" class="btn primary">${escapeHtml(c.manualAddBtn)}</button>
            <button type="button" class="link-btn" id="manual-export">${escapeHtml(c.manualExportBtn)}</button>
            <label class="link-btn">
              <span>${escapeHtml(c.manualImportBtn)}</span>
              <input type="file" id="manual-import-file" accept=".json,application/json" style="display:none;" />
            </label>
            <button type="button" class="link-btn" id="manual-clear">${escapeHtml(c.manualClearBtn)}</button>
          </div>
          <p class="manual-status" id="manual-status"></p>
        </form>
      ` : ""}

      <div id="active-pole-banner" class="pole-banner" style="display:none;"></div>

      ${renderSectionSafely("science-filters", () => activeSpace === "science" ? `
        <div class="science-search-panel">
          <div class="science-metrics">
            <div><strong>${scienceVisibleCount}</strong><span>${lang === "ar" ? "منشور متاح" : "publications visibles"}</span></div>
            <div><strong>${scienceWithAbstract}</strong><span>${lang === "ar" ? "ملخص متاح" : "résumés disponibles"}</span></div>
            <div><strong>${scienceWithDoi}</strong><span>DOI</span></div>
            <div><strong>${scienceNeedsReview}</strong><span>${lang === "ar" ? "تحتاج إلى التحقق" : "à vérifier"}</span></div>
          </div>
          <p class="science-quality-note">${lang === "ar"
            ? `${scienceItems.length} منشور مفهرس إجمالاً · ${scienceFutureDateCount} بتاريخ مستقبلي مستبعد مؤقتاً · ${scienceItems.length - scienceWithAbstract} دون ملخص · ${scienceItems.filter((it) => !Array.isArray(it.auteurs) || !it.auteurs.length).length} دون مؤلف محدد`
            : `${scienceItems.length} publications indexées au total · ${scienceFutureDateCount} avec une date future temporairement exclues · ${scienceItems.length - scienceWithAbstract} sans résumé · ${scienceItems.filter((it) => !Array.isArray(it.auteurs) || !it.auteurs.length).length} sans auteur renseigné`}</p>
          <div class="science-specific-filters">
            <label>
              <span>${lang === "ar" ? "الباحث / المؤلف" : "Auteur / chercheur"}</span>
              <input type="search" id="science-author-input" value="${escapeHtml(scienceAuthorFilter)}" placeholder="${lang === "ar" ? "ابحث عن اسم المؤلف" : "Nom d'un auteur"}" />
            </label>
            <label>
              <span>${lang === "ar" ? "التخصص / الكلمات المفتاحية" : "Discipline / mots-clés"}</span>
              <input type="search" id="science-discipline-input" value="${escapeHtml(scienceDisciplineFilter)}" placeholder="${lang === "ar" ? "اقتصاد، أمن، حكامة..." : "Économie, sécurité, gouvernance..."}" />
            </label>
            <label>
              <span>${lang === "ar" ? "سنة النشر" : "Année de publication"}</span>
              <select id="science-year-select">
                <option value="">${lang === "ar" ? "كل السنوات" : "Toutes les années"}</option>
                ${scienceYears.map((year) => `<option value="${year}" ${scienceYearFilter === year ? "selected" : ""}>${year}</option>`).join("")}
              </select>
            </label>
          </div>
        </div>
      ` : "")}
      <div class="filters-bar">
        <input type="search" id="search-input" placeholder="${escapeHtml(activeSpace === "science" ? (lang === "ar" ? "ابحث بعنوان المنشور أو الملخص..." : "Rechercher un titre, un résumé, une revue...") : c.searchPlaceholder)}" value="${escapeHtml(searchQuery)}" />
        <label class="date-range-field">
          <span>${escapeHtml(c.dateFromLabel)}</span>
          <input type="date" id="date-from-input" value="${escapeHtml(dateFromFilter)}" />
        </label>
        <label class="date-range-field">
          <span>${escapeHtml(c.dateToLabel)}</span>
          <input type="date" id="date-to-input" value="${escapeHtml(dateToFilter)}" />
        </label>
        <select id="pole-select">
          <option value="">${escapeHtml(c.allPolesSelect)}</option>
          ${allPoleKeys.map((pk) => `<option value="${pk}" ${selectedSinglePoleFilter === pk ? "selected" : ""}>${escapeHtml(formatPole(pk))}</option>`).join("")}
        </select>
        <select id="type-select">
          <option value="">${escapeHtml(c.allTypes)}</option>
          ${availableTypes.map((dt) => `<option value="${dt}" ${selectedTypeFilter === dt ? "selected" : ""}>${escapeHtml(formatDocType(dt))}</option>`).join("")}
        </select>
        <select id="lang-doc-select">
          <option value="">${escapeHtml(c.allDocLangs)}</option>
          ${availableDocLangs.map((dl) => `<option value="${dl}" ${selectedDocLangFilter === dl ? "selected" : ""}>${escapeHtml(formatDocLang(dl))}</option>`).join("")}
        </select>
        <select id="sort-select">
          <option value="newest" ${sortOrder === "newest" ? "selected" : ""}>${escapeHtml(c.sortNewest)}</option>
          <option value="oldest" ${sortOrder === "oldest" ? "selected" : ""}>${escapeHtml(c.sortOldest)}</option>
          <option value="score" ${sortOrder === "score" ? "selected" : ""}>${escapeHtml(c.sortScore)}</option>
        </select>
      </div>

      <div class="filters-secondary">
        <label class="check-pill">
          <input type="checkbox" id="fav-only" ${favoritesOnly ? "checked" : ""} />
          <span>${escapeHtml(c.savedOnly)} (${favorites.length})</span>
        </label>
        <label class="check-pill">
          <input type="checkbox" id="future-only" ${futureDatesOnly ? "checked" : ""} />
          <span>${escapeHtml(c.futureOnly)}</span>
        </label>
        <button type="button" class="link-btn" id="reset-filters">${escapeHtml(c.resetFilters)}</button>
      </div>

      <div id="results-grid" class="results-grid"></div>
    </section>
    ` : `
    ${renderSectionSafely("global-search", renderGlobalSearchOverview)}

    `}

    </main>

    <footer class="footer">
      <span>${escapeHtml(c.footerCopy)}</span>
      <nav class="footer-links" aria-label="${lang === "ar" ? "روابط مؤسسية" : "Informations institutionnelles"}">
        <a href="/a-propos.html">${lang === "ar" ? "عن KITN" : "À propos"}</a>
        <a href="/methodologie.html">${lang === "ar" ? "المنهجية" : "Méthodologie"}</a>
        <a href="/confidentialite.html">${lang === "ar" ? "الخصوصية" : "Confidentialité"}</a>
        <a href="/mentions-legales.html">${lang === "ar" ? "إشعارات قانونية" : "Mentions légales"}</a>
        <a href="/contact.html">${lang === "ar" ? "اتصل بنا" : "Contact"}</a>
      </nav>
    </footer>
  `;
  document.body.classList.toggle("is-article-view", Boolean(activeArticleItem));
  document.body.classList.toggle("is-home-view", !isNotFoundPage && activeSpace === "all" && !activeArticleItem && !isDossierPage);
  document.body.classList.toggle("is-dedicated-view", !isNotFoundPage && isDedicatedSpace && !activeArticleItem && !isDossierPage);
  document.body.classList.toggle("is-dossier-view", !isNotFoundPage && isDossierPage && !activeArticleItem);
  document.body.classList.toggle("is-not-found-view", isNotFoundPage);

  document.getElementById("lang-toggle")?.addEventListener("click", () => {
    lang = lang === "fr" ? "ar" : "fr";
    try {
      if (lang === "ar") localStorage.setItem("kitn_language", "ar");
      else localStorage.removeItem("kitn_language");
    } catch {
      // Language switching remains available when browser storage is restricted.
    }
    const languageUrl = new URL(window.location.href);
    if (lang === "ar") languageUrl.searchParams.set("lang", "ar");
    else languageUrl.searchParams.delete("lang");
    window.history.replaceState(window.history.state, "", languageUrl.pathname + languageUrl.search + languageUrl.hash);
    if (Array.isArray(selectedPolesFilter) && selectedPolesFilter.length) {
      const localizedTheme = THEMES[lang].find((theme) =>
        theme.poles.length === selectedPolesFilter.length
        && theme.poles.every((pole, index) => pole === selectedPolesFilter[index])
      );
      if (localizedTheme) activePoleLabel = localizedTheme.title;
    }
    render();
  });

  document.getElementById("menu-toggle")?.addEventListener("click", () => {
    mobileMenuOpen = !mobileMenuOpen;
    render();
    // render() rebuilds the header; return keyboard focus to the replacement button.
    document.getElementById("menu-toggle")?.focus();
  });

  

  document.querySelectorAll("[data-theme-idx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedThemeIndex = Number(btn.getAttribute("data-theme-idx")) || 0;
      render();
    });
  });

  document.getElementById("filter-by-theme")?.addEventListener("click", () => {
    const th = THEMES[lang][selectedThemeIndex] || THEMES[lang][0];
    const filterState = getThemePoleFilterState(th.poles, th.title);
    selectedPolesFilter = filterState.selectedPolesFilter;
    activePoleLabel = filterState.activePoleLabel;
    selectedSinglePoleFilter = filterState.selectedSinglePoleFilter;
    renderResults();
    document.getElementById("research")?.scrollIntoView({ behavior: "smooth" });
  });

  document.querySelectorAll("[data-principle-idx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedPrincipleIndex = Number(btn.getAttribute("data-principle-idx")) || 0;
      render();
    });
  });

  document.querySelectorAll("[data-submenu-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const submenu = btn.getAttribute("data-submenu-toggle") || "";
      if (!submenu) return;
      mobileOpenSubmenu = mobileOpenSubmenu === submenu ? "" : submenu;
      render();
      document.querySelector('[data-submenu-toggle="' + submenu + '"]')?.focus();
    });
  });

  document.querySelectorAll("[data-open-home-item]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-open-home-item");
      if (!key || !indexItems.some((item) => getItemKey(item) === key)) return;
      activeArticleId = key;
      activeSpace = "all";
      render();
      window.history.pushState({ kitnArticle: key }, "", "/publication/" + encodeURIComponent(key));
      lastSuccessfulNavigation = {
        state: window.history.state,
        url: window.location.pathname + window.location.search + window.location.hash
      };
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });
  document.querySelectorAll("[data-stat-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      statisticsView = btn.getAttribute("data-stat-view") === "regional" ? "regional" : "national";
      render();
      commitStatisticsNavigation();
    });
  });
  document.querySelector("[data-stat-retry]")?.addEventListener("click", () => {
    statisticsLoaded = false;
    statisticsLoadFailed = false;
    initStatistics();
  });
  document.querySelector("[data-regional-stat-retry]")?.addEventListener("click", () => {
    regionalStatisticsLoaded = false;
    regionalStatisticsLoadFailed = false;
    initRegionalStatistics();
  });

  document.querySelector("[data-stat-search]")?.addEventListener("change", (event) => {
    statisticsSearch = event.target.value || "";
    statisticsPage = 1;
    render();
  });

  document.querySelectorAll("[data-stat-priority]").forEach((btn) => {
    btn.addEventListener("click", () => {
      statisticsPriorityMode = btn.getAttribute("data-stat-priority") === "all" ? "all" : "core";
      statisticsPage = 1;
      render();
    });
  });

  document.querySelectorAll("[data-stat-category]").forEach((btn) => {
    btn.addEventListener("click", () => {
      statisticsCategory = btn.getAttribute("data-stat-category") || "all";
      statisticsPriorityMode = statisticsCategory === "all" ? "core" : "all";
      statisticsSearch = "";
      statisticsPage = 1;
      render();
      commitStatisticsNavigation();
    });
  });

  document.querySelectorAll("[data-stat-range]").forEach((btn) => {
    btn.addEventListener("click", () => {
      statisticsRange = btn.getAttribute("data-stat-range") || "all";
      statisticsPage = 1;
      render();
    });
  });
  document.querySelectorAll("[data-stat-page]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const requestedPage = Number(btn.getAttribute("data-stat-page"));
      if (!Number.isInteger(requestedPage) || requestedPage < 1) return;
      statisticsPage = requestedPage;
      render();
      document.querySelector(".stats-heading")?.scrollIntoView({ block: "start", behavior: "smooth" });
    });
  });

  document.querySelectorAll("[data-regional-priority]").forEach((btn) => {
    btn.addEventListener("click", () => {
      regionalPriorityMode = btn.getAttribute("data-regional-priority") === "all" ? "all" : "core";
      render();
    });
  });
  document.querySelector("[data-regional-indicator]")?.addEventListener("change", (event) => {
    regionalIndicatorCode = event.target.value || "";
    render();
  });
  document.querySelectorAll("[data-regional-scope]").forEach((btn) => {
    btn.addEventListener("click", () => {
      regionalResidenceScope = btn.getAttribute("data-regional-scope") || "all";
      render();
    });
  });

  document.getElementById("manual-form")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const titleVal = (document.getElementById("m-title")?.value || "").trim();
    if (!titleVal) return;
    const typeVal = document.getElementById("m-type")?.value || "article";
    const spaceVal = document.getElementById("m-space")?.value || "veille";
    const poleVal = document.getElementById("m-pole")?.value || "institutions_gouvernance";
    const dateVal = document.getElementById("m-date")?.value || REFERENCE_DATE;
    const venueVal = (document.getElementById("m-venue")?.value || "").trim();
    const keywordsVal = (document.getElementById("m-keywords")?.value || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    const urlVal = (document.getElementById("m-url")?.value || "").trim();
    const pdfVal = (document.getElementById("m-pdf")?.value || "").trim();
    const resumeVal = (document.getElementById("m-resume")?.value || "").trim();
    const analysisVal = (document.getElementById("m-analysis")?.value || "").trim();
    const nowIso = new Date().toISOString();

    const newEntry = {
      id: `kitn_manual_${Date.now()}`,
      titre_original: titleVal,
      auteurs: [lang === "ar" ? "إضافة يدوية" : "Contribution manuelle"],
      revue_ou_institution: venueVal || (lang === "ar" ? "إضافة يدوية KITN" : "Contribution manuelle KITN"),
      mots_cles: keywordsVal,
      date_publication: dateVal,
      collecte_le: nowIso,
      mis_a_jour_le: nowIso,
      date_statut: "date_confirmee",
      date_anomalie: false,
      statut_validation: "valide",
      langue_originale: lang,
      source_id: "manual_studio",
      source_nom: lang === "ar" ? "إضافة يدوية KITN" : "Contribution manuelle KITN",
      type_document: typeVal,
      espace: spaceVal,
      pole: poleVal,
      poles_secondaires: [],
      confiance_classification: "eleve",
      score_pertinence: 90,
      url_publication: isSafeHttpUrl(urlVal) ? urlVal : null,
      doi: null,
      pdf_direct: isSafeHttpUrl(pdfVal) ? pdfVal : null,
      texte_integral_disponible: Boolean(isSafeHttpUrl(pdfVal)),
      resume: resumeVal,
      analyse_strategique: analysisVal,
      origine: "manuel"
    };

    const nextManualItems = [newEntry, ...manualItems];
    if (!saveJsonStorage(MANUAL_ITEMS_KEY, nextManualItems)) {
      const statusEl = document.getElementById("manual-status");
      if (statusEl) statusEl.textContent = c.manualStorageErrorMsg;
      return;
    }
    manualItems = nextManualItems;
    rebuildCombinedIndex();
    render();
    const statusEl = document.getElementById("manual-status");
    if (statusEl) statusEl.textContent = c.manualAddedMsg;
  });

  document.getElementById("manual-export")?.addEventListener("click", () => {
    exportJsonPayload(manualItems, "manual_contributions.json");
  });

  document.getElementById("manual-import-file")?.addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    const statusEl = document.getElementById("manual-status");
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const incoming = Array.isArray(parsed)
        ? parsed
        : (Array.isArray(parsed?.items) ? parsed.items : null);
      if (!incoming) {
        if (statusEl) statusEl.textContent = c.manualInvalidJsonMsg;
        return;
      }
      const normalized = incoming
        .filter((x) => x && typeof x === "object" && (x.titre_original || x.title))
        .map((x, idx) => ({
          ...x,
          id: x.id || `kitn_manual_imp_${Date.now()}_${idx}`,
          titre_original: x.titre_original || x.title,
          origine: "manuel"
        }));
      const nextManualItems = [...normalized, ...manualItems];
      if (!saveJsonStorage(MANUAL_ITEMS_KEY, nextManualItems)) {
        if (statusEl) statusEl.textContent = c.manualStorageErrorMsg;
        return;
      }
      manualItems = nextManualItems;
      rebuildCombinedIndex();
      render();
      const afterStatus = document.getElementById("manual-status");
      if (afterStatus) afterStatus.textContent = c.manualImportedMsg;
    } catch {
      if (statusEl) statusEl.textContent = c.manualInvalidJsonMsg;
    }
  });

  document.getElementById("manual-clear")?.addEventListener("click", () => {
    if (!saveJsonStorage(MANUAL_ITEMS_KEY, [])) {
      const statusEl = document.getElementById("manual-status");
      if (statusEl) statusEl.textContent = c.manualStorageErrorMsg;
      return;
    }
    manualItems = [];
    rebuildCombinedIndex();
    render();
  });

  document.getElementById("search-input")?.addEventListener("input", (e) => {
    searchQuery = e.target.value || "";
    renderResults();
    if (activeSpace === "all" && searchQuery.trim() && !statisticsLoaded && !statisticsLoading) {
      initStatistics({ renderOnStart: false });
    }
  });

  document.getElementById("science-author-input")?.addEventListener("input", (e) => {
    scienceAuthorFilter = e.target.value || "";
    renderResults();
  });

  document.getElementById("science-discipline-input")?.addEventListener("input", (e) => {
    scienceDisciplineFilter = e.target.value || "";
    renderResults();
  });

  document.getElementById("science-year-select")?.addEventListener("change", (e) => {
    scienceYearFilter = e.target.value || "";
    renderResults();
  });

  document.querySelectorAll("[data-author-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      scienceAuthorFilter = btn.getAttribute("data-author-filter") || "";
      const input = document.getElementById("science-author-input");
      if (input) input.value = scienceAuthorFilter;
      renderResults();
      document.getElementById("research")?.scrollIntoView({ behavior: "smooth" });
    });
  });

  document.querySelectorAll("[data-discipline-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      scienceDisciplineFilter = btn.getAttribute("data-discipline-filter") || "";
      const input = document.getElementById("science-discipline-input");
      if (input) input.value = scienceDisciplineFilter;
      renderResults();
      document.getElementById("research")?.scrollIntoView({ behavior: "smooth" });
    });
  });

  document.getElementById("date-from-input")?.addEventListener("change", (e) => {
    dateFromFilter = e.target.value || "";
    renderResults();
  });

  document.getElementById("date-to-input")?.addEventListener("change", (e) => {
    dateToFilter = e.target.value || "";
    renderResults();
  });

  document.getElementById("pole-select")?.addEventListener("change", (e) => {
    selectedSinglePoleFilter = e.target.value || "";
    selectedPolesFilter = null;
    activePoleLabel = "";
    renderResults();
  });

  document.getElementById("type-select")?.addEventListener("change", (e) => {
    selectedTypeFilter = e.target.value || "";
    renderResults();
  });

  document.getElementById("lang-doc-select")?.addEventListener("change", (e) => {
    selectedDocLangFilter = e.target.value || "";
    renderResults();
  });

  document.getElementById("sort-select")?.addEventListener("change", (e) => {
    sortOrder = e.target.value || "newest";
    renderResults();
  });

  document.getElementById("fav-only")?.addEventListener("change", (e) => {
    favoritesOnly = Boolean(e.target.checked);
    renderResults();
  });

  document.getElementById("future-only")?.addEventListener("change", (e) => {
    futureDatesOnly = Boolean(e.target.checked);
    renderResults();
  });

  document.getElementById("reset-filters")?.addEventListener("click", resetAllFilters);

  try {
    renderResults();
  } catch (error) {
    console.error("KITN results render failed:", error);
    const resultsGrid = document.getElementById("results-grid");
    if (resultsGrid) {
      resultsGrid.innerHTML = `<p class="render-fallback" role="status">${lang === "ar" ? "تعذر عرض النتائج. بقية الفضاء متاحة." : "Les résultats ne peuvent pas être affichés pour le moment. Le reste de l’espace reste disponible."}</p>`;
    }
  }

  try {
    renderModal();
  } catch (error) {
    console.error("KITN modal render failed:", error);
    activeModalItem = null;
  }

  // Statistical datasets are large: fetch them only when the user opens this space.
  if (activeSpace === "chiffres") {
    if (statisticsView === "regional") {
      if (!regionalStatisticsLoaded && !regionalStatisticsLoading) initRegionalStatistics();
    } else if (!statisticsLoaded && !statisticsLoading) {
      initStatistics();
    }
  }
}

async function initStatistics({ renderOnStart = true } = {}) {
  if (statisticsLoading || statisticsLoaded) return;
  statisticsLoading = true;
  statisticsLoadFailed = false;
  if (renderOnStart) renderSafelyAfterAsync("statistics-loading");
  try {
    const res = await fetch("/data/statistics.json");
    if (!res.ok) throw new Error(`Statistics request failed: ${res.status}`);
    const payload = await res.json();
    if (!Array.isArray(payload?.indicators) || !payload.indicators.length) {
      throw new Error("Statistics payload is empty or invalid");
    }
    statisticsData = payload;
  } catch {
    statisticsData = null;
    statisticsLoadFailed = true;
  } finally {
    statisticsLoading = false;
    statisticsLoaded = true;
    if (renderOnStart || activeSpace === "chiffres" || activeDossierId) renderSafelyAfterAsync("statistics-loaded");
    else {
      try { renderResults(); }
      catch (error) {
        console.error("KITN asynchronous results render failed [statistics-loaded]:", error);
        renderSafelyAfterAsync("statistics-results-recovery");
      }
    }
  }
}

async function initRegionalStatistics() {
  if (regionalStatisticsLoading || regionalStatisticsLoaded) return;
  regionalStatisticsLoading = true;
  regionalStatisticsLoadFailed = false;
  renderSafelyAfterAsync("regional-statistics-loading");
  try {
    const res = await fetch("/data/regional-statistics.json");
    if (!res.ok) throw new Error(`Regional statistics request failed: ${res.status}`);
    const payload = await res.json();
    if (!Array.isArray(payload?.series) || !payload.series.length) {
      throw new Error("Regional statistics payload is empty or invalid");
    }
    regionalStatisticsData = payload;
  } catch {
    regionalStatisticsData = null;
    regionalStatisticsLoadFailed = true;
  } finally {
    regionalStatisticsLoading = false;
    regionalStatisticsLoaded = true;
    renderSafelyAfterAsync("regional-statistics-loaded");
  }
}


async function initIndex() {
  indexLoading = true;
  indexLoadFailed = false;
  try {
    const res = await fetch("/data/index/search-index.json");
    if (!res.ok) throw new Error(`Search index request failed: ${res.status}`);
    const data = await res.json();
    if (!Array.isArray(data?.items)) throw new Error("Search index payload is invalid");
    remoteItems = data.items;
    indexLoadFailed = false;
  } catch {
    remoteItems = [];
    indexLoadFailed = true;
  } finally {
    indexLoading = false;
  }
  rebuildCombinedIndex();
  // Refresh the full portal after remote data arrives so its summary counters
  // are computed from the loaded index, not the initial empty state.
  renderSafelyAfterAsync("search-index-loaded");
}

const SPACE_PATHS = {
  all: "/",
  chiffres: "/maroc-en-chiffres",
  veille: "/veille",
  science: "/etudes-recherche",
  bibliotheque: "/bibliotheque",
  academy: "/academy",
};
function getDossierIdFromLocation(pathname = window.location.pathname) {
  return findDossierByPath(pathname);
}
function getDossierResourceCounts(dossier) {
  const resources = getDossierMatches(dossier, indexItems).filter((item) => !isFutureDate(item));
  return {
    total: resources.length,
    veille: resources.filter((item) => resolveItemSpace(item) === "veille").length,
    science: resources.filter((item) => resolveItemSpace(item) === "science").length,
    library: resources.filter((item) => resolveItemSpace(item) === "bibliotheque").length,
    academy: resources.filter((item) => resolveItemSpace(item) === "academy").length,
    statistics: getDossierIndicatorMatches(dossier, statisticsData?.indicators || []).length,
    regional: getDossierRegionalMatches(dossier, regionalStatisticsData?.series || []).length
  };
}
function buildDossierViewContext() {
  return {
    lang,
    activeDossierId,
    dossiers: DOSSIERS,
    getCounts: getDossierResourceCounts,
    getMatches: (dossier) => getDossierMatches(dossier, indexItems).filter((item) => !isFutureDate(item)),
    getIndicators: (dossier) => getDossierIndicatorMatches(dossier, statisticsData?.indicators || []),
    escapeHtml,
    getEditorialSummary,
    getItemKey,
    resolveItemSpace,
    getLocalizedStatisticField,
    formatStatisticValue,
    statisticsLoading,
    regionalStatisticsLoading
  };
}
function renderDossierHomeCards() {
  return DOSSIERS.map((dossier) => {
    const count = getDossierResourceCounts(dossier).total;
    const title = dossier.title[lang] || dossier.title.fr;
    const deck = dossier.deck[lang] || dossier.deck.fr;
    return '<a class="home-dossier-link" href="' + dossier.path + '" data-dossier-route="' + dossier.path + '">' +
      '<span>' + dossier.number + ' / KITN</span><strong>' + escapeHtml(title) + '</strong>' +
      '<p>' + escapeHtml(deck) + '</p><em>' + count.toLocaleString(lang === "ar" ? "ar-MA" : "fr-MA") + ' ' + (lang === "ar" ? "موارد مرتبطة" : "ressources reliées") + ' ↗</em></a>';
  }).join("");
}
function getArticleIdFromLocation() {
  const prefix = "/publication/";
  const pathname = window.location.pathname;
  if (!pathname.startsWith(prefix)) return null;
  try { return decodeURIComponent(pathname.slice(prefix.length)) || null; }
  catch { return null; }
}

const EDITORIAL_SUBROUTES = {
  "/maroc-en-chiffres/indicateurs-nationaux": { space: "chiffres", view: "national" },
  "/maroc-en-chiffres/regions": { space: "chiffres", view: "regional" },
  "/maroc-en-chiffres/economie-finances": { space: "chiffres", category: "economie_finances_publiques" },
  "/maroc-en-chiffres/developpement-humain": { space: "chiffres", category: "societe_developpement_humain" },
  "/veille/actualites-institutions": { space: "veille", pole: "institutions_gouvernance", type: "article_presse" },
  "/veille/gouvernance": { space: "veille", pole: "institutions_gouvernance" },
  "/veille/securite-affaires-interieures": { space: "veille", pole: "securite_affaires_interieures" },
  "/veille/relations-internationales": { space: "veille", pole: "relations_internationales_diplomatie" },
  "/etudes-recherche/recherche-scientifique": { space: "science", pole: "recherche_scientifique" },
  "/etudes-recherche/auteurs": { space: "science", directory: "authors" },
  "/etudes-recherche/disciplines": { space: "science", directory: "disciplines" },
  "/bibliotheque/rapports": { space: "bibliotheque", type: "rapport" },
  "/bibliotheque/documents-institutionnels": { space: "bibliotheque", type: "rapport_institutionnel" },
  "/bibliotheque/archives": { space: "bibliotheque", validationStatus: "archive", sortOrder: "oldest" }
};

function applyEditorialSubroute(pathname) {
  const route = EDITORIAL_SUBROUTES[String(pathname || "").replace(/\/$/, "")];
  selectedSinglePoleFilter = route?.pole || "";
  selectedPolesFilter = null;
  activePoleLabel = "";
  selectedTypeFilter = route?.type || "";
  selectedValidationStatusFilter = route?.validationStatus || "";
  selectedDocLangFilter = "";
  sortOrder = route?.sortOrder || "newest";
  scienceAuthorFilter = "";
  scienceDisciplineFilter = "";
  scienceYearFilter = "";
  if (!route) return false;
  if (route.space === "chiffres") {
    statisticsView = route.view || "national";
    statisticsCategory = route.category || "all";
    statisticsPriorityMode = route.category ? "all" : "core";
    statisticsSearch = "";
    statisticsPage = 1;
  }
  return true;
}

function getSpaceFromLocation() {
  const currentPath = window.location.pathname;
  const pathname = currentPath.length > 1 && currentPath.endsWith("/")
    ? currentPath.slice(0, -1)
    : currentPath;
  if (EDITORIAL_SUBROUTES[pathname]) return EDITORIAL_SUBROUTES[pathname].space;
  const match = Object.entries(SPACE_PATHS).find(([, path]) => path === pathname);
  if (match) return match[0];
  const legacyHash = window.location.hash.startsWith("#/")
    ? window.location.hash.slice(2)
    : "";
  return ["all", "veille", "science", "chiffres", "bibliotheque", "academy"].includes(legacyHash)
    ? legacyHash
    : "all";
}
activeSpace = getSpaceFromLocation();
activeArticleId = getArticleIdFromLocation();
activeDossierId = getDossierIdFromLocation();
const initialStatisticsNavigation = getStatisticsNavigationState(window.location.search);
statisticsCategory = initialStatisticsNavigation.category;
statisticsView = initialStatisticsNavigation.view;
if (statisticsCategory !== "all") statisticsPriorityMode = "all";
applyEditorialSubroute(window.location.pathname);
// popstate fires after the browser has already activated the destination entry.
// Keep our own last successfully rendered entry so a failed render can roll back
// to the page the user actually saw, not the already-activated destination.
let lastSuccessfulNavigation = {
  state: window.history.state,
  url: window.location.pathname + window.location.search + window.location.hash
};

function commitStatisticsNavigation() {
  const navigationUrl = buildStatisticsNavigationUrl(SPACE_PATHS.chiffres, {
    category: statisticsCategory,
    view: statisticsView
  });
  const currentUrl = window.location.pathname + window.location.search + window.location.hash;
  if (navigationUrl !== currentUrl) {
    window.history.pushState({ kitnSpace: "chiffres" }, "", navigationUrl);
  }
  lastSuccessfulNavigation = {
    state: window.history.state,
    url: window.location.pathname + window.location.search + window.location.hash
  };
}

window.addEventListener("popstate", () => {
  const previousSpace = activeSpace;
  const previousArticleId = activeArticleId;
  const previousDossierId = activeDossierId;
  const previousStatisticsState = {
    statisticsView,
    statisticsCategory,
    statisticsPriorityMode,
    statisticsSearch,
    statisticsPage
  };
  const previousPoleState = {
    selectedSinglePoleFilter,
    selectedPolesFilter,
    activePoleLabel,
    selectedTypeFilter,
    selectedValidationStatusFilter,
    sortOrder,
    scienceAuthorFilter,
    scienceDisciplineFilter,
    scienceYearFilter
  };
  const previousNavigation = lastSuccessfulNavigation;
  activeSpace = getSpaceFromLocation();
  activeArticleId = getArticleIdFromLocation();
  activeDossierId = getDossierIdFromLocation();
  const nextStatisticsNavigation = getStatisticsNavigationState(window.location.search);
  statisticsCategory = nextStatisticsNavigation.category;
  statisticsView = nextStatisticsNavigation.view;
  statisticsPriorityMode = statisticsCategory === "all" ? "core" : "all";
  statisticsSearch = "";
  statisticsPage = 1;
  applyEditorialSubroute(window.location.pathname);
  try {
    render();
    lastSuccessfulNavigation = {
      state: window.history.state,
      url: window.location.pathname + window.location.search + window.location.hash
    };
    document.querySelectorAll(".navigation-error").forEach((notice) => notice.remove());
  } catch (error) {
    activeSpace = previousSpace;
    activeArticleId = previousArticleId;
    activeDossierId = previousDossierId;
    statisticsView = previousStatisticsState.statisticsView;
    statisticsCategory = previousStatisticsState.statisticsCategory;
    statisticsPriorityMode = previousStatisticsState.statisticsPriorityMode;
    statisticsSearch = previousStatisticsState.statisticsSearch;
    statisticsPage = previousStatisticsState.statisticsPage;
    selectedSinglePoleFilter = previousPoleState.selectedSinglePoleFilter;
    selectedPolesFilter = previousPoleState.selectedPolesFilter;
    activePoleLabel = previousPoleState.activePoleLabel;
    selectedTypeFilter = previousPoleState.selectedTypeFilter;
    selectedValidationStatusFilter = previousPoleState.selectedValidationStatusFilter;
    sortOrder = previousPoleState.sortOrder;
    scienceAuthorFilter = previousPoleState.scienceAuthorFilter;
    scienceDisciplineFilter = previousPoleState.scienceDisciplineFilter;
    scienceYearFilter = previousPoleState.scienceYearFilter;
    console.error("KITN history navigation render failed:", error);
    try { render(); } catch (restoreError) {
      console.error("KITN history navigation rollback render failed:", restoreError);
    }
    window.history.replaceState(previousNavigation.state, "", previousNavigation.url);
    const notice = document.createElement("p");
    notice.className = "navigation-error";
    notice.setAttribute("role", "alert");

    notice.textContent = lang === "ar"
      ? "تعذر عرض هذا الفضاء. يرجى المحاولة مجدداً."
      : "Impossible d'afficher cet espace. Réessayez dans un instant.";
    document.getElementById("app")?.prepend(notice);
  }
});

// Delegate navigation from the stable document root. The app shell is rebuilt on
// every render, so navigation must not depend on listeners attached to old nodes.
document.addEventListener("click", (event) => {
  const btn = event.target?.closest?.("[data-space-id], [data-jump-space], [data-dossier-route]");
  if (!btn) return;
  // Keep first-party space navigation inside the SPA. A full document reload
  // was leaving the URL updated while the dedicated view could remain blank on
  // some Pages preview/cache paths. Modified clicks still retain native behavior.
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  if (btn.tagName === "A" && btn.target && btn.target !== "_self") return;
  event.preventDefault();
  document.querySelectorAll(".navigation-error").forEach((notice) => notice.remove());

  const previousNavigationState = {
    activeSpace,
    activeArticleId,
    activeDossierId,
    statisticsView,
    statisticsCategory,
    statisticsPriorityMode,
    statisticsSearch,
    statisticsPage,
    selectedSinglePoleFilter,
    selectedPolesFilter,
    activePoleLabel,
    selectedTypeFilter,
    selectedValidationStatusFilter,
    sortOrder,
    scienceAuthorFilter,
    scienceDisciplineFilter,
    scienceYearFilter,
    mobileMenuOpen,
    mobileOpenSubmenu
  };
  const jumpTarget = btn.hasAttribute("data-jump-space")
    ? getSpaceNavigationTarget(btn.getAttribute("data-jump-space"), SPACE_PATHS)
    : null;
  const dossierRoutePath = btn.getAttribute("data-dossier-route") || "";
  const statSearchCode = btn.getAttribute("data-stat-search-code") || "";
  if (
    btn.hasAttribute("data-stat-search-code")
    && !(Array.isArray(statisticsData?.indicators) ? statisticsData.indicators : [])
      .some((item) => item.indicator_code === statSearchCode)
  ) return;
  activeSpace = jumpTarget?.space || btn.getAttribute("data-space-id") || "all";
  activeArticleId = null;
  activeDossierId = dossierRoutePath ? getDossierIdFromLocation(dossierRoutePath) : null;
  const editorialRoutePath = btn.getAttribute("data-editorial-route") || "";
  if (editorialRoutePath) applyEditorialSubroute(editorialRoutePath);
  if (btn.hasAttribute("data-stat-search-code")) {
    statisticsView = "national";
    statisticsCategory = "all";
    statisticsPage = 1;
    statisticsSearch = statSearchCode;
  }
  if (activeSpace === "chiffres") {
    if (btn.hasAttribute("data-stat-view-shortcut")) {
      statisticsView = "regional";
      statisticsCategory = "all";
      statisticsPage = 1;
    } else if (btn.hasAttribute("data-stat-category-shortcut")) {
      const nextCategory = btn.getAttribute("data-stat-category-shortcut");
      const navigationState = getStatisticsCategoryNavigationState(statisticsCategory, nextCategory, statisticsPage);
      statisticsView = "national";
      statisticsCategory = navigationState.category;
      statisticsPriorityMode = "all";
      statisticsSearch = "";
      statisticsPage = navigationState.page;
    } else if (!btn.hasAttribute("data-stat-search-code") && !editorialRoutePath) {
      statisticsView = "national";
      statisticsCategory = "all";
      statisticsPriorityMode = "core";
      statisticsSearch = "";
      statisticsPage = 1;
    }
  }
  if (btn.hasAttribute("data-pole-shortcut")) {
    selectedSinglePoleFilter = btn.getAttribute("data-pole-shortcut");
    selectedPolesFilter = null;
    activePoleLabel = "";
  } else if (!editorialRoutePath) {
    selectedSinglePoleFilter = "";
    selectedPolesFilter = null;
    activePoleLabel = "";
    selectedTypeFilter = "";
    selectedValidationStatusFilter = "";
    sortOrder = "newest";
    scienceAuthorFilter = "";
    scienceDisciplineFilter = "";
    scienceYearFilter = "";
  }
  mobileMenuOpen = false;
  mobileOpenSubmenu = "";

  // Render first; only publish the new URL after the destination has rendered.
  // This prevents a failed render from leaving the browser at a misleading route.
  try {
    render();
  } catch (error) {
    activeSpace = previousNavigationState.activeSpace;
    activeArticleId = previousNavigationState.activeArticleId;
    activeDossierId = previousNavigationState.activeDossierId;
    statisticsView = previousNavigationState.statisticsView;
    statisticsCategory = previousNavigationState.statisticsCategory;
    statisticsPriorityMode = previousNavigationState.statisticsPriorityMode;
    statisticsSearch = previousNavigationState.statisticsSearch;
    statisticsPage = previousNavigationState.statisticsPage;
    selectedSinglePoleFilter = previousNavigationState.selectedSinglePoleFilter;
    selectedPolesFilter = previousNavigationState.selectedPolesFilter;
    activePoleLabel = previousNavigationState.activePoleLabel;
    selectedTypeFilter = previousNavigationState.selectedTypeFilter;
    selectedValidationStatusFilter = previousNavigationState.selectedValidationStatusFilter;
    sortOrder = previousNavigationState.sortOrder;
    scienceAuthorFilter = previousNavigationState.scienceAuthorFilter;
    scienceDisciplineFilter = previousNavigationState.scienceDisciplineFilter;
    scienceYearFilter = previousNavigationState.scienceYearFilter;
    mobileMenuOpen = previousNavigationState.mobileMenuOpen;
    mobileOpenSubmenu = previousNavigationState.mobileOpenSubmenu;
    console.error("KITN navigation render failed:", error);
    // Restore the previous view if the destination renderer failed part-way.
    try { render(); } catch (restoreError) {
      console.error("KITN navigation rollback render failed:", restoreError);
    }
    const notice = document.createElement("p");
    notice.className = "navigation-error";
    notice.setAttribute("role", "alert");

    notice.textContent = lang === "ar"
      ? "تعذر عرض هذا الفضاء. يرجى المحاولة مجدداً."
      : "Impossible d'afficher cet espace. Réessayez dans un instant.";
    document.getElementById("app")?.prepend(notice);
    return;
  }

  const navigationPath = dossierRoutePath || editorialRoutePath || jumpTarget?.path || SPACE_PATHS[activeSpace] || "/";
  const navigationUrl = activeSpace === "chiffres"
    ? buildStatisticsNavigationUrl(navigationPath, { category: statisticsCategory, view: statisticsView })
    : navigationPath;
  window.history.pushState({ kitnSpace: activeSpace }, "", navigationUrl);
  lastSuccessfulNavigation = {
    state: window.history.state,
    url: window.location.pathname + window.location.search + window.location.hash
  };
  window.scrollTo({ top: 0, behavior: "smooth" });
});
// Escape closes an open navigation layer and returns focus to its trigger.
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  const focusedGroup = document.activeElement?.closest?.(".nav-group");
  if (focusedGroup && mobileOpenSubmenu) {
    const parentSpace = focusedGroup.querySelector(".nav-parent")?.getAttribute("data-space-id") || "";
    if (!parentSpace) return;
    event.preventDefault();
    mobileOpenSubmenu = "";
    render();
    document.querySelector('#main-nav .nav-parent[data-space-id="' + parentSpace + '"]')?.focus();
    return;
  }
  if (mobileMenuOpen) {
    event.preventDefault();
    mobileMenuOpen = false;
    mobileOpenSubmenu = "";
    render();
    document.getElementById("menu-toggle")?.focus();
  }
});

// Dismiss the compact navigation when the reader clicks outside the header.
document.addEventListener("click", (event) => {
  if (!mobileMenuOpen || event.target?.closest?.(".topbar")) return;
  mobileMenuOpen = false;
  mobileOpenSubmenu = "";
  document.getElementById("main-nav")?.classList.remove("is-open");
  document.getElementById("menu-toggle")?.setAttribute("aria-expanded", "false");
  document.querySelectorAll(".nav-group.is-open").forEach((group) => group.classList.remove("is-open"));
  document.querySelectorAll(".nav-submenu-toggle").forEach((toggle) => toggle.setAttribute("aria-expanded", "false"));
});

render();
// Legacy Academy catalogue is retained in the repository but is no longer loaded in the public UI.
initIndex();