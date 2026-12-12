export const VEILLE_DOMAINS_7 = [
  {
    id: "institutions_gouvernance",
    labelFr: "Institutions et gouvernance",
    labelAr: "المؤسسات والحكامة",
    description: "Réformes institutionnelles, décisions gouvernementales, textes législatifs et dialogue social.",
  },
  {
    id: "economie_finances_publiques",
    labelFr: "Économie et finances publiques",
    labelAr: "الاقتصاد والمالية العمومية",
    description: "Croissance, loi de finances, fiscalité, politique monétaire, dette et échanges extérieurs.",
  },
  {
    id: "administration_territoriale",
    labelFr: "Administration territoriale et développement régional",
    labelAr: "الإدارة الترابية والتنمية الجهوية",
    description: "Régionalisation avancée, collectivités territoriales, gouvernance locale et projets territoriaux.",
  },
  {
    id: "emploi_travail",
    labelFr: "Emploi et travail",
    labelAr: "التشغيل والشغل",
    description: "Marché du travail, recrutement public, concours, formation professionnelle et rémunérations.",
  },
  {
    id: "interieur_securite",
    labelFr: "Intérieur et sécurité",
    labelAr: "الداخلية والأمن",
    description: "Administration intérieure, sécurité publique, protection civile et gestion des crises.",
  },
  {
    id: "relations_internationales_diplomatie",
    labelFr: "Relations internationales et diplomatie",
    labelAr: "العلاقات الدولية والدبلوماسية",
    description: "Diplomatie marocaine, accords bilatéraux, coopération régionale et internationale.",
  },
  {
    id: "societe_developpement_humain",
    labelFr: "Société et développement humain",
    labelAr: "المجتمع والتنمية البشرية",
    description: "Éducation, enseignement supérieur, santé, protection sociale, démographie et habitat.",
  },
];

export const LEGACY_DOMAIN_MAP = Object.freeze({
  institutions_gouvernance: "institutions_gouvernance",
  economie_finances_publiques: "economie_finances_publiques",
  economie_finances: "economie_finances_publiques",
  administration_territoriale: "administration_territoriale",
  emploi_travail: "emploi_travail",
  interieur_securite: "interieur_securite",
  securite_affaires_interieures: "interieur_securite",
  relations_internationales_diplomatie: "relations_internationales_diplomatie",
  relations_internationales_geopolitique: "relations_internationales_diplomatie",
  societe_developpement_humain: "societe_developpement_humain",
  societe: "societe_developpement_humain",
});

export function isVeilleItem(item) {
  return Boolean(item && typeof item === "object" && item.espace === "veille");
}

export function canonicalVeilleDomain(value) {
  const key = String(value ?? "").trim();
  return LEGACY_DOMAIN_MAP[key] || null;
}

export function getVeilleDomainId(item) {
  if (!item || typeof item !== "object") return null;
  const primary = canonicalVeilleDomain(item.pole);
  if (primary) return primary;
  for (const value of Array.isArray(item.poles_secondaires) ? item.poles_secondaires : []) {
    const secondary = canonicalVeilleDomain(value);
    if (secondary) return secondary;
  }
  return null;
}

export function getVeilleSummary(item, language = "fr") {
  if (!item || typeof item !== "object") return "";
  const uiLanguage = language === "ar" ? "ar" : "fr";
  const originalLanguage = String(item.langue_originale || "").trim().toLowerCase();
  const translationStatus = String(item.resume_traduction_statut || "").trim().toLowerCase();

  if (uiLanguage === "ar") {
    if (typeof item.resume_ar === "string" && item.resume_ar.trim()) return item.resume_ar.trim();
    if (originalLanguage.startsWith("ar")) {
      const original = item.resume_court || item.resume;
      return typeof original === "string" ? original.trim() : "";
    }
    return "";
  }

  if (originalLanguage.startsWith("fr")) {
    const french = item.resume_fr || item.resume_court || item.resume;
    return typeof french === "string" ? french.trim() : "";
  }

  if (
    typeof item.resume_fr === "string" &&
    item.resume_fr.trim() &&
    ["verifiee", "original_fr"].includes(translationStatus)
  ) {
    return item.resume_fr.trim();
  }

  return "";
}
