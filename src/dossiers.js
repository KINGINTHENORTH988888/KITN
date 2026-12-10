const DOSSIERS = [
  {
    id: "marche-du-travail",
    path: "/dossiers/marche-du-travail",
    number: "01",
    title: { fr: "Marché du travail", ar: "سوق الشغل" },
    eyebrow: { fr: "ÉCONOMIE · EMPLOI · CAPITAL HUMAIN", ar: "الاقتصاد · التشغيل · الرأسمال البشري" },
    deck: {
      fr: "Comprendre l’emploi au-delà du seul taux de chômage : participation, sous-utilisation de la main-d’œuvre, jeunesse et disparités territoriales.",
      ar: "فهم التشغيل بما يتجاوز معدل البطالة وحده: المشاركة، وعدم الاستغلال الأمثل لليد العاملة، والشباب، والفوارق المجالية."
    },
    synthesis: {
      fr: "Le marché du travail se lit à travers plusieurs dimensions complémentaires. Les indicateurs du HCP permettent de suivre l’emploi, le chômage et la sous-utilisation de la main-d’œuvre ; les séries internationales apportent un recul historique. Les rapports et travaux de recherche éclairent les transformations de l’emploi, l’informalité et les écarts entre catégories de population.",
      ar: "تتطلب قراءة سوق الشغل الجمع بين أبعاد متعددة. تتيح مؤشرات المندوبية السامية للتخطيط تتبع التشغيل والبطالة وعدم الاستغلال الأمثل لليد العاملة، بينما توفر السلاسل الدولية منظوراً تاريخياً. وتساعد التقارير والأبحاث على فهم تحولات التشغيل والعمل غير المهيكل والفوارق بين فئات السكان."
    },
    question: {
      fr: "La baisse du chômage suffit-elle à décrire l’amélioration du marché du travail ?",
      ar: "هل يكفي انخفاض البطالة لوصف تحسن سوق الشغل؟"
    },
    keywords: ["marché du travail", "main-d’œuvre", "main d’œuvre", "chômage", "sous-emploi", "emploi contre revenu", "taux d’activité", "taux d'emploi", "labour market", "unemployment", "employment", "workforce", "informalité"],
    indicatorCodes: ["HCP_EMO_UNEMPLOYMENT", "HCP_EMO_YOUTH_UNEMPLOYMENT", "HCP_EMO_WOMEN_UNEMPLOYMENT", "HCP_EMO_UNDERUTILIZATION", "HCP_EMO_EMPLOYMENT", "HCP_SOCIAL_UNEMPLOYMENT", "HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT", "HCP_EMO_REGIONAL_COMBINED_UNEMPLOYMENT_UNDEREMPLOYMENT", "HCP_EMO_REGIONAL_COMBINED_UNEMPLOYMENT_POTENTIAL", "HCP_EMO_REGIONAL_EMPLOYMENT_RATE", "SL.TLF.CACT.ZS", "SL.UEM.TOTL.ZS", "SL.UEM.1524.ZS", "SL.EMP.TOTL.SP.ZS"],
    regionalCodes: ["HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT", "HCP_EMO_REGIONAL_COMBINED_UNEMPLOYMENT_UNDEREMPLOYMENT", "HCP_EMO_REGIONAL_COMBINED_UNEMPLOYMENT_POTENTIAL", "HCP_EMO_REGIONAL_EMPLOYMENT_RATE"]
  },
  {
    id: "finances-publiques",
    path: "/dossiers/finances-publiques",
    number: "02",
    title: { fr: "Finances publiques", ar: "المالية العمومية" },
    eyebrow: { fr: "BUDGET · DETTE · POLITIQUE ÉCONOMIQUE", ar: "الميزانية · الدين · السياسة الاقتصادية" },
    deck: {
      fr: "Relier les choix budgétaires, les recettes, la dette et les grands équilibres économiques aux documents de suivi et d’évaluation.",
      ar: "ربط الاختيارات الميزانياتية والمداخيل والدين والتوازنات الاقتصادية الكبرى بوثائق التتبع والتقييم."
    },
    synthesis: {
      fr: "La lecture des finances publiques combine les agrégats macroéconomiques, les données de dette et les documents d’exécution budgétaire. Les séries disponibles ne couvrent pas toutes les dimensions de la dépense et des recettes : KITN distingue donc les indicateurs observés des rapports qui apportent le détail institutionnel.",
      ar: "تجمع قراءة المالية العمومية بين المؤشرات الاقتصادية الكلية وبيانات الدين ووثائق تنفيذ الميزانية. ولا تغطي السلاسل المتاحة جميع أبعاد النفقات والمداخيل؛ لذلك تميز KITN بين المؤشرات المرصودة والتقارير التي توفر التفاصيل المؤسساتية."
    },
    question: {
      fr: "Comment les recettes, les dépenses et la dette structurent-elles les marges de l’action publique ?",
      ar: "كيف تشكل المداخيل والنفقات والدين هوامش العمل العمومي؟"
    },
    keywords: ["finances publiques", "loi de finances", "dette publique", "exécution de la loi de finances", "budget", "fiscalité", "recettes publiques", "dépenses publiques", "public finance", "public debt", "fiscal policy"],
    indicatorCodes: ["MEF_TOTAL_CENTRAL_GOV_DEBT", "MEF_ORDINARY_REVENUES", "NY.GDP.MKTP.CD", "NY.GDP.MKTP.KD.ZG", "FP.CPI.TOTL.ZG"],
    regionalCodes: []
  },
  {
    id: "regionalisation-avancee",
    path: "/dossiers/regionalisation-avancee",
    number: "03",
    title: { fr: "Régionalisation avancée", ar: "الجهوية المتقدمة" },
    eyebrow: { fr: "TERRITOIRES · COMPÉTENCES · DÉVELOPPEMENT", ar: "المجالات · الاختصاصات · التنمية" },
    deck: {
      fr: "Suivre la mise en œuvre de la régionalisation à travers les compétences, les ressources, les écarts territoriaux et les mécanismes de coordination.",
      ar: "تتبع تنزيل الجهوية من خلال الاختصاصات والموارد والفوارق المجالية وآليات التنسيق."
    },
    synthesis: {
      fr: "La régionalisation avancée ne se résume pas à un découpage territorial. Elle interroge la répartition des compétences, les capacités financières, la coordination entre niveaux de gouvernement et la réduction des disparités. Les séries régionales du HCP offrent un socle de comparaison, à lire avec leurs définitions et limites méthodologiques.",
      ar: "لا تقتصر الجهوية المتقدمة على التقسيم الترابي، بل تطرح أسئلة توزيع الاختصاصات والقدرات المالية والتنسيق بين مستويات الحكامة وتقليص الفوارق. وتوفر السلاسل الجهوية للمندوبية السامية للتخطيط قاعدة للمقارنة، مع ضرورة مراعاة تعريفاتها وحدودها المنهجية."
    },
    question: {
      fr: "Les compétences transférées s’accompagnent-elles de ressources et de capacités territoriales suffisantes ?",
      ar: "هل يواكب نقل الاختصاصات توفير الموارد والقدرات الترابية الكافية؟"
    },
    keywords: ["régionalisation avancée", "développement territorial", "collectivités territoriales", "décentralisation", "déconcentration", "local finance", "regionalization", "regional development"],
    indicatorCodes: [],
    regionalCodes: ["HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT", "HCP_EMO_REGIONAL_EMPLOYMENT_RATE", "HCP_EMO_REGIONAL_COMBINED_UNEMPLOYMENT_UNDEREMPLOYMENT"]
  },
  {
    id: "gouvernance-territoriale",
    path: "/dossiers/gouvernance-territoriale",
    number: "04",
    title: { fr: "Gouvernance territoriale", ar: "الحكامة الترابية" },
    eyebrow: { fr: "ADMINISTRATION · DÉCONCENTRATION · POLITIQUES PUBLIQUES", ar: "الإدارة · اللاتمركز · السياسات العمومية" },
    deck: {
      fr: "Explorer les relations entre administration centrale, services déconcentrés, collectivités territoriales et conduite des politiques publiques.",
      ar: "استكشاف العلاقات بين الإدارة المركزية والمصالح اللاممركزة والجماعات الترابية وتدبير السياسات العمومية."
    },
    synthesis: {
      fr: "La gouvernance territoriale se joue dans l’articulation des institutions, la coordination administrative et la capacité à adapter l’action publique aux réalités locales. KITN rapproche les rapports de contrôle, les publications de recherche et la veille institutionnelle afin de documenter ces mécanismes sans confondre annonces, règles et résultats.",
      ar: "تتحدد الحكامة الترابية من خلال ترابط المؤسسات والتنسيق الإداري والقدرة على تكييف العمل العمومي مع الواقع المحلي. تجمع KITN تقارير الرقابة والأبحاث والرصد المؤسساتي لتوثيق هذه الآليات دون الخلط بين الإعلانات والقواعد والنتائج."
    },
    question: {
      fr: "Comment mieux articuler décision centrale, coordination territoriale et responsabilité publique ?",
      ar: "كيف يمكن تحسين التنسيق بين القرار المركزي والتدبير الترابي والمساءلة العمومية؟"
    },
    keywords: ["gouvernance territoriale", "déconcentration", "décentralisation", "administration publique", "politiques publiques", "réforme administrative", "collectivités territoriales", "gouvernance locale", "public administration", "public governance", "territorial governance"],
    indicatorCodes: [],
    regionalCodes: []
  },
  {
    id: "securite-prevention",
    path: "/dossiers/securite-prevention",
    number: "05",
    title: { fr: "Sécurité & prévention", ar: "الأمن والوقاية" },
    eyebrow: { fr: "SÛRETÉ PUBLIQUE · PRÉVENTION · RÉSILIENCE", ar: "الأمن العام · الوقاية · المرونة" },
    deck: {
      fr: "Documenter les enjeux de sécurité intérieure, de prévention, de gestion des risques et d’évolution des services publics concernés.",
      ar: "توثيق قضايا الأمن الداخلي والوقاية وتدبير المخاطر وتطور الخدمات العمومية المعنية."
    },
    synthesis: {
      fr: "Ce dossier rassemble les ressources explicitement consacrées à la sécurité publique, à la prévention et à la résilience. Les contenus sont présentés selon leur nature — veille, recherche ou document — et ne constituent pas une évaluation exhaustive de la situation sécuritaire.",
      ar: "يجمع هذا الملف الموارد التي تتناول صراحة الأمن العام والوقاية والمرونة. وتعرض المحتويات حسب طبيعتها، من رصد وأبحاث ووثائق، ولا تمثل تقييماً شاملاً للوضع الأمني."
    },
    question: {
      fr: "Quels leviers institutionnels, préventifs et territoriaux contribuent à la sécurité publique ?",
      ar: "ما الآليات المؤسساتية والوقائية والترابية التي تساهم في الأمن العام؟"
    },
    keywords: ["sécurité publique", "sûreté publique", "sécurité intérieure", "prévention de proximité", "cyberdéfense", "cybersécurité", "gestion de crise", "résilience", "policing", "public security", "security strategy"],
    indicatorCodes: [],
    regionalCodes: []
  }
];

function normalizeDossierText(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[’‘]/g, "'")
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
}

function dossierSearchableItem(item) {
  return {
    title: normalizeDossierText([
      item?.titre_original,
      ...(Array.isArray(item?.mots_cles) ? item.mots_cles : [])
    ].filter(Boolean).join(" ")),
    body: normalizeDossierText([item?.resume, item?.resume_fr].filter(Boolean).join(" "))
  };
}

function getDossierMatches(dossierOrId, items = []) {
  const dossier = typeof dossierOrId === "string"
    ? DOSSIERS.find((entry) => entry.id === dossierOrId)
    : dossierOrId;
  if (!dossier || !Array.isArray(items)) return [];
  const keywords = dossier.keywords.map(normalizeDossierText).filter(Boolean);
  return items.filter((item) => {
    if (dossier.id === "securite-prevention" && item?.type_document === "concours") return false;
    const searchable = dossierSearchableItem(item);
    const titleMatch = keywords.some((keyword) => keyword && searchable.title.includes(keyword));
    const contextualMatch = keywords.some((keyword) => keyword.length >= 12 && searchable.body.includes(keyword));
    return titleMatch || contextualMatch;
  });
}

function getDossierIndicatorMatches(dossierOrId, indicators = []) {
  const dossier = typeof dossierOrId === "string"
    ? DOSSIERS.find((entry) => entry.id === dossierOrId)
    : dossierOrId;
  if (!dossier || !Array.isArray(indicators)) return [];
  const codes = new Set(dossier.indicatorCodes || []);
  return indicators.filter((indicator) => codes.has(indicator.indicator_code));
}

function getDossierRegionalMatches(dossierOrId, series = []) {
  const dossier = typeof dossierOrId === "string"
    ? DOSSIERS.find((entry) => entry.id === dossierOrId)
    : dossierOrId;
  if (!dossier || !Array.isArray(series)) return [];
  const codes = new Set(dossier.regionalCodes || []);
  return series.filter((entry) => codes.has(entry.indicator_code));
}

function findDossierByPath(pathname = "") {
  const normalizedPath = String(pathname).replace(/\/$/, "") || "/";
  if (normalizedPath === "/dossiers") return "index";
  return DOSSIERS.find((dossier) => dossier.path === normalizedPath)?.id || null;
}

function findDossierById(id = "") {
  return DOSSIERS.find((dossier) => dossier.id === id) || null;
}

function matchDossiersQuery(query = "") {
  const normalizedQuery = normalizeDossierText(query);
  if (!normalizedQuery) return [];
  return DOSSIERS.filter((dossier) => {
    const searchable = normalizeDossierText([
      dossier.title.fr,
      dossier.title.ar,
      dossier.deck.fr,
      dossier.deck.ar,
      ...dossier.keywords
    ].join(" "));
    return searchable.includes(normalizedQuery) || normalizedQuery.split(" ").some((term) => term.length > 2 && searchable.includes(term));
  });
}

export {
  DOSSIERS,
  findDossierByPath,
  findDossierById,
  getDossierMatches,
  getDossierIndicatorMatches,
  getDossierRegionalMatches,
  matchDossiersQuery
};
