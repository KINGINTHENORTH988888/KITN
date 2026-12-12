import os
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INDEX_DIR = DATA_DIR / "index"
PUBLIC_DIR = BASE_DIR / "public"
PUBLIC_DATA_DIR = PUBLIC_DIR / "data"

SOURCES_FILE = DATA_DIR / "sources.json"
MANUAL_CONTRIBUTIONS_FILE = DATA_DIR / "manual_contributions.json"
INDEX_FILE = INDEX_DIR / "search-index.json"
SOURCES_HEALTH_FILE = INDEX_DIR / "sources-health.json"
STATISTICS_FILE = INDEX_DIR / "statistics.json"
REGIONAL_STATISTICS_FILE = INDEX_DIR / "regional-statistics.json"

PUBLIC_INDEX_FILE = PUBLIC_DATA_DIR / "index" / "search-index.json"
PUBLIC_STATISTICS_FILE = PUBLIC_DATA_DIR / "index" / "statistics.json"
PUBLIC_REGIONAL_STATISTICS_FILE = PUBLIC_DATA_DIR / "index" / "regional-statistics.json"

REQUEST_TIMEOUT = int(os.environ.get("KITN_REQUEST_TIMEOUT", "15"))
MAX_ITEMS_PER_SOURCE = int(os.environ.get("KITN_MAX_ITEMS_PER_SOURCE", "40"))
USER_AGENT = os.environ.get("KITN_USER_AGENT", "KITN-Observatory/1.0 (+https://kitn.pages.dev)")

DOCUMENT_TYPES: dict[str, dict[str, str]] = {
    "article_presse": {
        "label_fr": "Article de presse",
        "label_ar": "مقال صحفي",
        "espace": "veille",
    },
    "rapport_officiel": {
        "label_fr": "Rapport officiel",
        "label_ar": "تقرير رسمي",
        "espace": "veille",
    },
    "note_analyse": {
        "label_fr": "Note d'analyse",
        "label_ar": "مذكرة تحليلية",
        "espace": "veille",
    },
    "publication_scientifique": {
        "label_fr": "Publication scientifique",
        "label_ar": "منشور علمي",
        "espace": "science",
    },
    "statistique_officielle": {
        "label_fr": "Statistique officielle",
        "label_ar": "إحصاء رسمي",
        "espace": "statistiques",
    },
}

VEILLE_DOMAINS: dict[str, dict[str, str]] = {
    "institutions_gouvernance": {
        "label_fr": "Institutions et gouvernance",
        "label_ar": "المؤسسات والحكامة",
    },
    "economie_finances_publiques": {
        "label_fr": "Économie et finances publiques",
        "label_ar": "الاقتصاد والمالية العمومية",
    },
    "administration_territoriale": {
        "label_fr": "Administration territoriale et développement régional",
        "label_ar": "الإدارة الترابية والتنمية الجهوية",
    },
    "emploi_travail": {
        "label_fr": "Emploi et travail",
        "label_ar": "التشغيل والشغل",
    },
    "interieur_securite": {
        "label_fr": "Intérieur et sécurité",
        "label_ar": "الداخلية والأمن",
    },
    "relations_internationales_diplomatie": {
        "label_fr": "Relations internationales et diplomatie",
        "label_ar": "العلاقات الدولية والدبلوماسية",
    },
    "societe_developpement_humain": {
        "label_fr": "Société et développement humain",
        "label_ar": "المجتمع والتنمية البشرية",
    },
}

VEILLE_LIEN_MAROC_VALUES = ("direct", "indirect_comparatif", "aucun")
VEILLE_WORKFLOW_STATUSES = ("a_verifier", "verifiee", "publiee")
VEILLE_PRIORITIES = ("elevee", "moyenne", "faible")

VEILLE_KEYWORDS_FR: list[str] = [
    "gouvernement",
    "conseil de gouvernement",
    "réforme institutionnelle",
    "politique publique",
    "réforme administrative",
    "décret",
    "projet de loi",
    "adoption d'un projet de loi",
    "conseil des ministres",
    "fonction publique",
    "modernisation de l'administration",
    "gouvernance",
    "stratégie nationale",
    "dialogue social",
    "croissance économique",
    "produit intérieur brut",
    "pib",
    "inflation",
    "pouvoir d'achat",
    "budget de l'état",
    "loi de finances",
    "déficit budgétaire",
    "dette publique",
    "investissement public",
    "investissement privé",
    "fiscalité",
    "taux directeur",
    "commerce extérieur",
    "exportations",
    "importations",
    "régionalisation avancée",
    "décentralisation",
    "déconcentration",
    "collectivités territoriales",
    "conseil régional",
    "conseil communal",
    "développement territorial",
    "développement régional",
    "programme de développement",
    "gouvernance locale",
    "finances locales",
    "emploi",
    "chômage",
    "marché du travail",
    "recrutement public",
    "concours de recrutement",
    "postes budétaires",
    "création d'emplois",
    "formation professionnelle",
    "statut des fonctionnaires",
    "salaire minimum",
    "ministère de l'intérieur",
    "sécurité publique",
    "protection civile",
    "administration territoriale",
    "prévention des risques",
    "gestion des crises",
    "sécurité civile",
    "services déconcentrés",
    "gestion des catastrophes",
    "diplomatie marocaine",
    "relations bilatérales",
    "coopération internationale",
    "accord de coopération",
    "partenariat stratégique",
    "relations maroc-afrique",
    "relations maroc-union européenne",
    "sommet international",
    "diplomatie économique",
    "relations extérieures",
    "éducation nationale",
    "réforme de l'enseignement",
    "enseignement supérieur",
    "santé publique",
    "protection sociale",
    "couverture médicale",
    "démographie",
    "pauvreté",
    "inégalités sociales",
    "développement humain",
    "jeunesse",
    "habitat",
]

VEILLE_KEYWORDS_AR: list[str] = [
    "الحكومة",
    "المجلس الحكومي",
    "إصلاح المؤسسات",
    "السياسات العمومية",
    "الإصلاح الإداري",
    "مرسوم",
    "مشروع قانون",
    "المصادقة على مشروع قانون",
    "المجلس الوزاري",
    "الوظيفة العمومية",
    "تحديث الإدارة",
    "الحكامة",
    "الاستراتيجية الوطنية",
    "الحوار الاجتماعي",
    "النمو الاقتصادي",
    "الناتج الداخلي الإجمالي",
    "التضخم",
    "القدرة الشرائية",
    "ميزانية الدولة",
    "قانون المالية",
    "العجز المالي",
    "الدين العمومي",
    "الاستثمار العمومي",
    "الاستثمار الخاص",
    "الضرائب",
    "سعر الفائدة الرئيسي",
    "التجارة الخارجية",
    "الصادرات",
    "الواردات",
    "الجهوية المتقدمة",
    "اللامركزية",
    "اللاتمركز الإداري",
    "الجماعات الترابية",
    "مجلس الجهة",
    "المجلس الجماعي",
    "التنمية الترابية",
    "التنمية الجهوية",
    "برنامج التنمية",
    "الحكامة المحلية",
    "المالية المحلية",
    "التشغيل",
    "البطالة",
    "سوق الشغل",
    "التوظيف العمومي",
    "مباريات التوظيف",
    "المناصب المالية",
    "إحداث مناصب الشغل",
    "التكوين المهني",
    "النظام الأساسي للموظفين",
    "الحد الأدنى للأجور",
    "وزارة الداخلية",
    "الأمن العمومي",
    "الوقاية المدنية",
    "الإدارة الترابية",
    "الوقاية من المخاطر",
    "تدبير الأزمات",
    "الأمن المدني",
    "المصالح اللاممركزة",
    "تدبير الكوارث",
    "الدبلوماسية المغربية",
    "العلاقات الثنائية",
    "التعاون الدولي",
    "اتفاقية التعاون",
    "الشراكة الاستراتيجية",
    "العلاقات المغربية الإفريقية",
    "العلاقات المغربية الأوروبية",
    "قمة دولية",
    "الدبلوماسية الاقتصادية",
    "العلاقات الخارجية",
    "التعليم الوطني",
    "إصلاح التعليم",
    "التعليم العالي",
    "الصحة العمومية",
    "الحماية الاجتماعية",
    "التغطية الصحية",
    "الديموغرافيا",
    "الفقر",
    "الفوارق الاجتماعية",
    "التنمية البشرية",
    "الشباب",
    "السكن",
]

VEILLE_SUMMARY_CONFIG: dict[str, int] = {
    "short_max_chars": 280,
    "detailed_max_chars": 950,
    "short_max_sentences": 2,
    "detailed_max_sentences": 6,
    "max_key_facts": 4,
    "max_key_figures": 10,
}

VEILLE_DISPLAY_RULES: dict[str, Any] = {
    "card_fields": [
        "id",
        "titre_original",
        "revue_ou_institution",
        "date_publication",
        "langue_originale",
        "pole",
        "pole_label_fr",
        "pole_label_ar",
        "lien_maroc",
        "priorite_veille",
        "statut_workflow",
        "resume_court",
        "doublons_detectes",
        "sources_liees",
    ],
    "detail_fields": [
        "resume_detaille",
        "faits_essentiels",
        "chiffres_cles",
        "institutions_concernees",
        "mots_cles",
        "sources_liees",
        "url_publication",
    ],
    "actions": {
        "verify_label_fr": "Vérifier l'article",
        "consult_label_fr": "Consulter l'article",
        "verify_label_ar": "التحقق من المقال",
        "consult_label_ar": "الاطلاع على المقال",
    },
}
