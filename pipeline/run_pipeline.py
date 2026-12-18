import hashlib
import json
import math
import os
import re
import shutil
import time
import traceback
import unicodedata
from datetime import date, datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from pipeline.collectors import collect_crossref_by_doi, collect_crossref_by_title, collect_from_source
from pipeline.config import (
    INDEX_DIR,
    INDEX_FILE,
    MANUAL_CONTRIBUTIONS_FILE,
    DATE_CORRECTIONS_FILE,
    PUBLIC_INDEX_FILE,
    PUBLIC_REGIONAL_STATISTICS_FILE,
    PUBLIC_STATISTICS_FILE,
    REGIONAL_STATISTICS_FILE,
    SOURCES_FILE,
    SOURCES_HEALTH_FILE,
    STATISTICS_FILE,
)
from pipeline.processors import (
    clean_text,
    detect_real_language,
    normalize_doi,
    process_raw_item,
    resolve_space,
    sanitize_url,
    validate_publication_date,
)
from pipeline.veille_bot import clean_rss_text, run_veille_bot

DOMAINS_7: dict[str, dict[str, Any]] = {
    "institutions_gouvernance": {
        "label_fr": "Institutions et gouvernance",
        "weight": 1.15,
        "fr": [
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
            "coopération institutionnelle",
            "gouvernance des données",
            "gouvernance",
            "stratégie nationale",
            "dialogue social",
            "élections législatives",
            "conseil national de la presse",
            "conseil provincial du parti",
            "résultats des élections",
            "résultats électoraux",
            "loi 55.19",
            "simplification des procédures",
            "chambre des représentants",
            "chambre des conseillers",
            "commission parlementaire",
            "adoption parlementaire",
        ],
        "ar": [
            "الحكومة",
            "المجلس الحكومي",
            "اصلاح المؤسسات",
            "السياسات العمومية",
            "الاصلاح الاداري",
            "مرسوم",
            "مشروع قانون",
            "المصادقة على مشروع قانون",
            "المجلس الوزاري",
            "الوظيفة العمومية",
            "تحديث الادارة",
            "الحكامة",
            "الاستراتيجية الوطنية",
            "الحوار الاجتماعي",
            "الانتخابات التشريعية",
            "نتائج الانتخابات",
            "المجلس الوطني للصحافة",
            "القانون 55.19",
            "تبسيط المساطر",
            "المجلس الإقليمي لحزب الاستقلال",
            "حزب الاستقلال",
            "مجلس النواب",
            "مجلس المستشارين",
            "لجنة برلمانية",
            "المصادقة البرلمانية",
        ],
    },
    "economie_finances_publiques": {
        "label_fr": "Économie et finances publiques",
        "weight": 1.15,
        "fr": [
            "croissance économique",
            "produit intérieur brut",
            "pib",
            "inflation",
            "pouvoir d'achat",
            "budget de l'état",
            "loi de finances",
            "projet de loi de finances",
            "plf",
            "commission des finances",
            "développement économique",
            "déficit budgétaire",
            "dette publique",
            "investissement public",
            "investissement privé",
            "fiscalité",
            "taux directeur",
            "commerce extérieur",
            "exportations",
            "importations",
            "tourisme",
            "touristes",
            "visiteurs internationaux",
            "objectif de visiteurs",
            "industries culturelles et créatives",
            "industries culturelles",
            "innovation technologique",
            "intelligence artificielle",
            "entreprises innovantes",
            "restauration",
            "gastronomie",
            "hôtellerie",
            "hospitalité touristique",
            "entrepreneuriat",
            "entrepreneurs",
            "concours panafricain d'entrepreneurs",
            "financement des projets",
            "financement de projets",
            "énergies renouvelables",
            "hydrogène vert",
            "raffinerie",
            "raffinage pétrolier",
            "géants technologiques",
            "entreprises technologiques",
            "acquisition internationale",
            "diagnostic médical",
            "productivité",
            "économie marocaine",
            "levage industriel",
            "logistique industrielle",
            "jeu vidéo",
            "gamification",
            "patrimoine culturel",
            "groupe d'investissement",
            "investissement dans le capital",
        ],
        "ar": [
            "النمو الاقتصادي",
            "الناتج الداخلي الاجمالي",
            "التضخم",
            "القدرة الشرائية",
            "ميزانية الدولة",
            "قانون المالية",
            "مشروع قانون المالية",
            "لجنة المالية والتنمية الاقتصادية",
            "العجز المالي",
            "الدين العمومي",
            "الاستثمار العمومي",
            "الاستثمار الخاص",
            "الضرائب",
            "ضريبة",
            "الضريبة",
            "ضريبة الخمور",
            "الضريبة على الاستهلاك",
            "سعر الفائدة الرئيسي",
            "التجارة الخارجية",
            "الصادرات",
            "الواردات",
            "السياحة",
            "السياح",
            "سائح",
            "زوار دوليون",
            "الصناعات الثقافية والإبداعية",
            "الصناعات الثقافية",
            "الذكاء الاصطناعي",
            "الابتكار التكنولوجي",
            "المطاعم",
            "فن الطبخ",
            "الفندقة",
            "الصناعات الإبداعية",
            "الفنون الحية",
            "التظاهرات الثقافية",
            "ريادة الأعمال",
            "رواد الأعمال",
            "تمويل المشاريع",
            "تمويل مشاريع الماء",
            "شراكات تمويل المياه",
            "الطاقات المتجددة",
            "الهيدروجين الأخضر",
            "مصفاة النفط",
            "تكرير النفط",
            "الشركات التكنولوجية",
            "الاستحواذ الدولي",
            "التشخيص المخبري",
            "آفاق الاقتصاد المغربي",
            "الإنتاجية",
            "المرشدين السياحيين",
            "الاستثمارات الصناعية",
            "الألعاب الإلكترونية",
            "التراث الثقافي",
            "مجموعة استثمارية",
            "مجموعات استثمارية",
            "رأسمال شركة",
            "رأسمال",
            "الاستثمار",
            "استثمارية",
            "رأس مال الشركة",
            "رأسمال الشركة",
        ],
    },
    "administration_territoriale": {
        "label_fr": "Administration territoriale et développement régional",
        "weight": 1.10,
        "fr": [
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
            "urbanisme",
            "aménagement urbain",
            "agence urbaine",
            "aménagement du territoire",
            "loi 34.21",
        ],
        "ar": [
            "الجهوية المتقدمة",
            "اللامركزية",
            "اللاتمركز الاداري",
            "الجماعات الترابية",
            "مجلس الجهة",
            "المجلس الجماعي",
            "التنمية الترابية",
            "التنمية الجهوية",
            "برنامج التنمية",
            "الحكامة المحلية",
            "المالية المحلية",
            "التعمير",
            "الوكالة الحضرية",
            "إعداد التراب",
            "القانون 34.21",
        ],
    },
    "emploi_travail": {
        "label_fr": "Emploi et travail",
        "weight": 1.10,
        "fr": [
            "emploi",
            "chômage",
            "marché du travail",
            "recrutement public",
            "concours de recrutement",
            "fonction publique",
            "postes budétaires",
            "création d'emplois",
            "formation professionnelle",
            "statut des fonctionnaires",
            "dialogue social",
            "salaire minimum",
            "syndicats de l'enseignement",
            "syndicats enseignants",
            "hors échelle",
            "avancement d'échelon",
            "promotion administrative",
            "augmentation salariale",
        ],
        "ar": [
            "التشغيل",
            "البطالة",
            "سوق الشغل",
            "التوظيف العمومي",
            "مباريات التوظيف",
            "الوظيفة العمومية",
            "المناصب المالية",
            "احداث مناصب الشغل",
            "التكوين المهني",
            "النظام الاساسي للموظفين",
            "الحوار الاجتماعي",
            "الحد الادنى للاجور",
            "النقابات التعليمية",
            "نقابات تعليمية",
            "نقابات التعليم",
            "ملف خارج السلم",
            "خارج السلم",
            "الترقية",
            "زيادة الأجور",
            "تعويضات جديدة",
            "الشغيلة التعليمية",
            "مساعدي الصحة",
            "هيئة مساعدي الصحة",
        ],
    },
    "securite_affaires_interieures": {
        "label_fr": "Intérieur et sécurité",
        "weight": 1.15,
        "fr": [
            "ministère de l'intérieur",
            "sécurité publique",
            "sûreté nationale",
            "sécurité régionale",
            "famille de la sûreté nationale",
            "forces de sécurité",
            "gendarmerie royale",
            "police nationale",
            "direction générale de la sûreté nationale",
            "fraude aux documents sécuritaires",
            "documents sécuritaires",
            "sécurité des citoyens",
            "forces armées royales",
            "exercice militaire",
            "entraînement militaire",
            "protection civile",
            "administration territoriale",
            "prévention des risques",
            "gestion des crises",
            "sécurité civile",
            "services déconcentrés",
            "gestion des catastrophes",
        ],
        "ar": [
            "وزارة الداخلية",
            "الامن العمومي",
            "الأمن الوطني",
            "الأمن الجهوي",
            "أسرة الأمن الوطني",
            "مصالح الأمن",
            "الدرك الملكي",
            "الشرطة",
            "المديرية العامة للأمن الوطني",
            "تزوير الوثائق الأمنية",
            "الوثائق الأمنية",
            "عناصر الأمن",
            "القوات المسلحة الملكية",
            "الهندسة الأمنية",
            "تمرين عسكري",
            "تدريبات عسكرية",
            "الوقاية المدنية",
            "الادارة الترابية",
            "الوقاية من المخاطر",
            "تدبير الازمات",
            "الامن المدني",
            "المصالح اللاممركزة",
            "تدبير الكوارث",
        ],
    },
    "relations_internationales_diplomatie": {
        "label_fr": "Relations internationales et diplomatie",
        "weight": 1.05,
        "fr": [
            "diplomatie marocaine",
            "relations bilatérales",
            "coopération internationale",
            "coopération statistique internationale",
            "Statistics Denmark",
            "accord de coopération",
            "partenariat stratégique",
            "relations maroc-afrique",
            "relations maroc-union européenne",
            "sommet international",
            "diplomatie économique",
            "relations extérieures",
            "relations franco-algériennes",
            "relations France-Algérie",
            "diplomatie franco-algérienne",
            "relations algéro-françaises",
            "Marine Le Pen",
            "Tebboune",
            "relations Maroc-Sénégal",
            "relations Maroc-Émirats",
            "diplomatie émiratie",
            "alliance stratégique Maroc-Émirats",
            "politique espagnole",
            "extrême droite en Espagne",
            "coopération militaire",
            "coopération de défense",
            "Assemblée générale des Nations Unies",
            "Conseil de sécurité des Nations Unies",
            "résolution 2797",
            "Sahara marocain",
            "déclaration conjointe",
            "agence de presse algérienne",
            "accusations algériennes",
            "extrême droite espagnole",
            "élections en Espagne",
            "rapatriement de migrants",
            "migration internationale",
            "Tribunal arbitral du sport",
            "tribunal arbitral du sport",
        ],
        "ar": [
            "الدبلوماسية المغربية",
            "العلاقات الثنائية",
            "التعاون الدولي",
            "اتفاقية التعاون",
            "الشراكة الاستراتيجية",
            "العلاقات المغربية الافريقية",
            "العلاقات المغربية الاوروبية",
            "قمة دولية",
            "الدبلوماسية الاقتصادية",
            "العلاقات الخارجية",
            "العلاقات الفرنسية الجزائرية",
            "العلاقات الجزائرية الفرنسية",
            "الدبلوماسية الفرنسية الجزائرية",
            "مارين لوبان",
            "تبون",
            "التعاون العسكري",
            "التعاون الدفاعي",
            "الجمعية العامة للأمم المتحدة",
            "مجلس الأمن الدولي",
            "القرار 2797",
            "الصحراء المغربية",
            "وكالة الأنباء الجزائرية",
            "اتهامات الجزائر",
            "إعادة المهاجرين",
            "إعادة مهاجرين",
            "مهاجرين سنغاليين",
            "الهجرة الدولية",
            "محكمة التحكيم الرياضي",
            "الجامعة الملكية المغربية لكرة القدم",
            "كأس إفريقيا للأمم",
            "الدبلوماسية الإماراتية",
            "المغرب والإمارات",
            "تحالف استراتيجي",
            "اليمين المتطرف في إسبانيا",
            "اليمين المتطرف",
            "حزب فوكس",
            "الحزب الشعبي الإسباني",
            "الانتخابات الإسبانية",
            "الحكومة الإسبانية",
            "إسبانيا",
        ],
    },
    "societe_developpement_humain": {
        "label_fr": "Société et développement humain",
        "weight": 1.05,
        "fr": [
            "éducation nationale",
            "spectacle vivant",
            "arts de la scène",
            "spectacle humoristique",
            "événement culturel",
            "théâtre",
            "arts du spectacle",
            "humoriste",
            "humour",
            "réforme de l'enseignement",
            "enseignement supérieur",
            "santé publique",
            "économie du care",
            "économie de la prise en charge",
            "violence contre les enseignants",
            "violences contre les enseignants",
            "agressions contre les enseignants",
            "école publique",
            "violence dans les établissements scolaires",
            "protection de l'école publique",
            "agressions contre le personnel éducatif",
            "cadres pédagogiques",
            "décrochage scolaire",
            "économie sociale et solidaire",
            "violence scolaire",
            "protection sociale",
            "couverture médicale",
            "démographie",
            "pauvreté",
            "inégalités sociales",
            "développement humain",
            "jeunesse",
            "habitat",
        ],
        "ar": [
            "التعليم الوطني",
            "المسرح",
            "مسرح",
            "عرض فني",
            "عرض كوميدي",
            "كوميديا",
            "فكاهة",
            "فنان",
            "الفنون",
            "اصلاح التعليم",
            "التعليم العالي",
            "الصحة العمومية",
            "اقتصاد الرعاية",
            "اقتصاد الرعاية الاجتماعية",
            "العنف ضد الأساتذة",
            "الاعتداءات على الأطر التعليمية",
            "العنف المدرسي",
            "المدرسة العمومية",
            "العنف داخل المؤسسات التعليمية",
            "الاعتداءات على الأطر التربوية",
            "اعتداء على أطر التعليم",
            "اعتداءات على أطر التعليم",
            "الأطر التعليمية",
            "أطر التعليم",
            "الهدر المدرسي",
            "هدر مدرسي",
            "مدرسة عمومية",
            "صفر انقطاع عن الدراسة",
            "الانقطاع عن الدراسة",
            "العدالة الاجتماعية والمجالية",
            "الحماية الاجتماعية",
            "التغطية الصحية",
            "الديموغرافيا",
            "الفقر",
            "الفوارق الاجتماعية",
            "التنمية البشرية",
            "الشباب",
            "السكن",
        ],
    },
}

POLE_LEGACY_MAP: dict[str, str] = {
    "economie_finances": "economie_finances_publiques",
    "societe": "societe_developpement_humain",
    "administration_territoriale": "administration_territoriale",
    "institutions_gouvernance": "institutions_gouvernance",
    "economie_finances_publiques": "economie_finances_publiques",
    "emploi_travail": "emploi_travail",
    "interieur_securite": "securite_affaires_interieures",
    "securite_affaires_interieures": "securite_affaires_interieures",
    "relations_internationales_diplomatie": "relations_internationales_diplomatie",
    "relations_internationales_geopolitique": "relations_internationales_diplomatie",
    "societe_developpement_humain": "societe_developpement_humain",
}

LIEN_MAROC_MAP: dict[str, str] = {
    "direct": "direct",
    "indirect_comparatif": "indirect_comparatif",
    "indirect_ou_source_nationale": "indirect_comparatif",
    "aucun": "aucun",
}

MOROCCO_MARKERS_FR = (
    "maroc",
    "marocaine",
    "marocain",
    "marocains",
    "rabat",
    "casablanca",
    "marrakech",
    "fes",
    "fès",
    "tanger",
    "tetouan",
    "tétouan",
    "sale",
    "salé",
    "meknes",
    "meknès",
    "oujda",
    "agadir",
    "laayoune",
    "laâyoune",
    "dakhla",
    "safi",
    "kenitra",
    "kénitra",
    "nador",
    "al hoceima",
    "al-hoceima",
    "beni mellal",
    "béni mellal",
    "settat",
    "taza",
    "errachidia",
    "essaouira",
    "taroudant",
    "mre",
    "dirham",
    "hcp",
    "bank al-maghrib",
    "cg.gov.ma",
    "sgg.gov.ma",
)
MOROCCO_MARKERS_AR = (
    "المغرب",
    "المغربي",
    "المغربية",
    "المغاربة",
    "مغربي",
    "مغربية",
    "مغاربة",
    "الرباط",
    "الدار البيضاء",
    "مراكش",
    "فاس",
    "طنجة",
    "تطوان",
    "سلا",
    "مكناس",
    "وجدة",
    "أكادير",
    "العيون",
    "الداخلة",
    "آسفي",
    "القنيطرة",
    "الناظور",
    "الحسيمة",
    "بني ملال",
    "سطات",
    "تازة",
    "الرشيدية",
    "الصويرة",
    "تارودانت",
    "درهم",
    "بنك المغرب",
    "المندوبية السامية للتخطيط",
)

ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")
NON_WORD_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)

_ARGOS_READY: bool | None = None


def _translate_to_french_local(text: str, source_lang: str) -> str:
    """Free, offline translation helper via Argos Translate if installed; never invents content."""
    global _ARGOS_READY
    cleaned = _clean_index_text(text)
    if not cleaned:
        return ""
    src = (source_lang or "").lower()[:2]
    if src in ("", "fr"):
        return cleaned[:450].strip()
    if _ARGOS_READY is None:
        try:
            import argostranslate.translate  # type: ignore

            installed = argostranslate.translate.get_installed_languages()
            codes = {lang.code for lang in installed}
            _ARGOS_READY = "fr" in codes and src in codes
        except Exception:
            _ARGOS_READY = False
    if not _ARGOS_READY:
        return ""
    try:
        import argostranslate.translate  # type: ignore

        translated = argostranslate.translate.translate(cleaned[:900], src, "fr")
        return _clean_index_text(translated)[:450].strip()
    except Exception:
        return ""


def _normalize_arabic(text: str) -> str:
    text = ARABIC_DIACRITICS_RE.sub("", text)
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ىي]", "ي", text)
    text = text.replace("ة", "ه")
    return text


def _normalize_for_matching(text: str, lang: str = "") -> str:
    cleaned = (text or "").lower().strip()
    if lang.lower().startswith("ar") or re.search(r"[\u0600-\u06FF]", cleaned):
        cleaned = _normalize_arabic(cleaned)
    cleaned = NON_WORD_RE.sub(" ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _is_doi_enrichment_candidate(item: dict) -> bool:
    """Only scientific publications are eligible for DOI lookup/enrichment."""
    return str(item.get("type_document") or "").strip() == "publication_scientifique"


def _needs_crossref_enrichment(item: dict) -> bool:
    """Look up a DOI even when the publication's other metadata is already complete."""
    return (
        not normalize_doi(item.get("doi"))
        or not str(item.get("resume") or "").strip()
        or not (item.get("auteurs") or [])
        or not str(item.get("revue_ou_institution") or "").strip()
        or not str(item.get("date_publication") or "").strip()
    )


def _crossref_candidate_matches_item(item: dict, candidate: dict, lang: str = "") -> bool:
    """Require bibliographic identity, not title similarity alone, before enrichment."""
    allowed_types = {"journal-article", "book-chapter", "proceedings-article"}
    if str(candidate.get("work_type") or "").strip().lower() not in allowed_types:
        return False

    source_title = str(item.get("titre_original") or "").strip()
    candidate_title = str(candidate.get("title") or "").strip()
    source_norm = _normalize_for_matching(source_title, lang or str(item.get("langue_originale") or ""))
    candidate_norm = _normalize_for_matching(candidate_title)
    source_tokens = [token for token in source_norm.split() if len(token) > 2]
    if len(source_title) < 30 or len(set(source_tokens)) < 4:
        return False
    if SequenceMatcher(None, source_norm, candidate_norm).ratio() < 0.97:
        return False

    source_authors = item.get("auteurs") or []
    candidate_authors = candidate.get("authors") or []
    if source_authors and candidate_authors:
        def surnames(values):
            result = set()
            for value in values:
                normalized = _normalize_for_matching(str(value))
                parts = normalized.split()
                if parts:
                    result.add(parts[-1])
            return result
        if not (surnames(source_authors) & surnames(candidate_authors)):
            return False

    source_date = str(item.get("date_publication") or "").strip()
    candidate_date = str(candidate.get("published_date") or "").strip()
    source_year = source_date[:4] if re.match(r"^\d{4}", source_date) else ""
    candidate_year = candidate_date[:4] if re.match(r"^\d{4}", candidate_date) else ""
    if source_year and candidate_year and source_year != candidate_year:
        return False
    return True


def _contains_marker_phrase(text: str, phrase: str) -> bool:
    def fold_accents(value: str) -> str:
        decomposed = unicodedata.normalize("NFKD", value.casefold())
        return "".join(char for char in decomposed if not unicodedata.combining(char))

    normalized_text = fold_accents(clean_text(text))
    normalized_phrase = fold_accents(clean_text(phrase))
    if not normalized_text or not normalized_phrase:
        return False
    # Arabic prepositions/conjunctions are commonly attached to the following
    # word (e.g. بالحسيمة, بالرباط, وبالمغرب). Accept up to two common
    # proclitics before an Arabic marker while retaining token boundaries.
    arabic_prefix = r"(?:[وفبكل]{1,2})?" if re.search(r"[\u0600-\u06FF]", normalized_phrase) else ""
    pattern = r"(?<!\w)" + arabic_prefix + r"\s+".join(re.escape(part) for part in normalized_phrase.split()) + r"(?!\w)"
    return re.search(pattern, normalized_text, flags=re.UNICODE) is not None


def _has_morocco_marker(text: str) -> bool:
    return any(_contains_marker_phrase(text, marker) for marker in MOROCCO_MARKERS_FR) or any(
        _contains_marker_phrase(text, _normalize_arabic(marker)) for marker in MOROCCO_MARKERS_AR
    )


def _detect_morocco_link(title_norm: str, body_norm: str = "", is_official_morocco: bool = False) -> str:
    """Classify Morocco relevance from editorial content, never source provenance alone.

    A Morocco marker in the headline is strong evidence of a direct subject.
    A marker found only in the body is retained as a cautious comparative/indirect
    link until an editor or stronger title evidence establishes centrality.
    """
    comparative_terms = ("comparaison", "comparatif", "comparative", "benchmark", "مقارنة")
    has_comparative_context = any(
        _contains_marker_phrase(f"{title_norm} {body_norm}", term) for term in comparative_terms
    )
    title_has_marker = _has_morocco_marker(title_norm)
    body_has_marker = _has_morocco_marker(body_norm)
    # Official Moroccan institutions can establish national context even when
    # the headline omits the country name. Provenance alone is never sufficient:
    # require an explicit institution or constitutional-office marker in title.
    official_institution_markers = (
        "chambre des representants",
        "chambre des conseillers",
        "projet de loi de finances",
        "commission des finances et du developpement economique",
        "chef du gouvernement",
        "cheffe du gouvernement",
        "sa majeste le roi",
        "le roi du maroc",
        "مجلس النواب",
        "مجلس المستشارين",
        "رئيس الحكومة",
        "رئيسة الحكومة",
        "جلالة الملك",
    )
    title_has_official_institution = is_official_morocco and any(
        _contains_marker_phrase(title_norm, marker) for marker in official_institution_markers
    )

    if (title_has_marker or title_has_official_institution) and has_comparative_context:
        return "indirect_comparatif"
    if title_has_marker or title_has_official_institution:
        return "direct"
    if body_has_marker:
        return "indirect_comparatif"
    return "aucun"


def _score_pertinence_0_100(computed_score: float) -> float:
    """Convert the internal 0-10-ish classifier score to the index's 0-100 scale."""
    return round(min(100.0, max(0.0, float(computed_score) * 10.0)), 2)


def _apply_veille_classification(item: dict, is_official: bool, now_iso: str) -> dict:
    """Enrich a veille item with 7-domain classification, lien_maroc, keywords and resume_fr."""
    doc_type = str(item.get("type_document") or "").strip()
    content_nature = str(item.get("nature_contenu") or "").strip()
    if item.get("espace") == "veille" and (
        doc_type == "page_institutionnelle" or content_nature == "page_permanente"
    ):
        # Permanent institutional reference pages belong in the Library, not the
        # current-affairs stream. Preserve the record and its stable identifier.
        item["espace"] = "bibliotheque"
        item["espace_classement_motif"] = "page_institutionnelle_permanente"
        return item
    if item.get("espace") != "veille" and doc_type != "article_presse":
        return item

    title = str(item.get("titre_original") or "").strip()
    body = str(item.get("resume") or "").strip()
    resume_fr_candidate = str(item.get("resume_fr") or "").strip()
    body_from_resume_fr = bool(
        not body
        and resume_fr_candidate
        and not re.search(r"[\u0600-\u06FF]", resume_fr_candidate)
    )
    if body_from_resume_fr:
        # Some official collectors store the usable French abstract only in
        # resume_fr. Use it for classification rather than silently falling
        # back to title-only scoring; translation confidence is handled below.
        body = resume_fr_candidate
    lang = str(item.get("langue_originale") or ("ar" if re.search(r"[\u0600-\u06FF]", title + body) else "fr")).lower()

    norm_title = _normalize_for_matching(title, lang)
    norm_body = _normalize_for_matching(body, lang)
    combined_norm = f"{norm_title} {norm_body}".strip()

    domain_scores: dict[str, float] = {}
    matched_keywords: list[str] = []

    for dom_id, cfg in DOMAINS_7.items():
        score = 0.0
        for kw in cfg["fr"] + cfg["ar"]:
            kw_norm = _normalize_for_matching(kw, lang)
            if not kw_norm:
                continue
            in_title = kw_norm in norm_title
            in_body = kw_norm in norm_body
            if in_title or in_body:
                score += (2.0 if in_title else 1.0) * cfg["weight"]
                matched_keywords.append(kw)
        if score > 0:
            domain_scores[dom_id] = round(score, 2)

    if domain_scores:
        ranked = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
        primary_pole = ranked[0][0]
        secondary_poles = [d for d, _ in ranked[1:3]]
    else:
        raw_pole = str(item.get("pole") or "").strip()
        mapped = POLE_LEGACY_MAP.get(raw_pole)
        if mapped in DOMAINS_7:
            primary_pole = mapped
            secondary_poles = []
        else:
            primary_pole = "institutions_gouvernance"
            secondary_poles = []

    # Recompute derived Morocco relevance on every pass. Previously, a valid
    # legacy value ("indirect_comparatif", "direct", etc.) was treated as a
    # permanent override and prevented improved evidence/markers from taking effect.
    # Only an explicit editorial override is authoritative.
    raw_override = str(item.get("lien_maroc_override") or "").strip()
    lien_maroc = LIEN_MAROC_MAP.get(raw_override) or _detect_morocco_link(norm_title, norm_body, is_official)

    base_score = float(item.get("score_pertinence") or 0)
    computed_score = sum(domain_scores.values()) + (
        2.0 if lien_maroc == "direct" else (0.5 if lien_maroc == "indirect_comparatif" else -1.5)
    ) + (1.5 if is_official else 0.0)
    # score_pertinence is stored on a 0-100 scale across the search index;
    # computed_score is an internal weighted score on an approximately 0-10 scale.
    # Normalize before comparing to avoid writing values such as 3.15 into a
    # field whose existing values are typically 0-100.
    final_score = max(base_score, _score_pertinence_0_100(computed_score))

    if computed_score >= 4.5:
        priorite = "elevee"
    elif computed_score >= 2.0:
        priorite = "moyenne"
    else:
        priorite = "faible"

    fallback_translation_unverified = bool(
        body_from_resume_fr
        and not lang.startswith("fr")
        and str(item.get("resume_traduction_statut") or "").strip() != "verifiee"
    )
    # A national institution in an official source can establish a direct
    # Morocco link, but that provenance signal alone must not inflate thematic
    # classification confidence. High confidence requires explicit Morocco
    # evidence in the collected text (or an editorial override).
    explicit_morocco_evidence = _has_morocco_marker(norm_title) or _has_morocco_marker(norm_body)
    has_editorial_link_override = raw_override in LIEN_MAROC_MAP
    computed_confidence = (
        "eleve"
        if (
            len(matched_keywords) >= 2
            and lien_maroc != "aucun"
            and (explicit_morocco_evidence or has_editorial_link_override)
            and not fallback_translation_unverified
        )
        else ("moyen" if matched_keywords else "faible")
    )
    confidence_rank = {"faible": 0, "moyen": 1, "eleve": 2}
    previous_confidence = str(item.get("confiance_classification") or "").strip()
    previous_status = str(item.get("classification_statut") or "").strip()
    previous_pole = str(item.get("pole") or "").strip()

    # A keyword-only refresh must not revoke a previously evidenced editorial
    # classification when its primary domain remains unchanged. Official
    # Moroccan institutional sources also carry provenance evidence even when
    # their short title/summary contains too few thematic keywords.
    if (
        previous_status == "classement_etaye"
        and previous_pole == primary_pole
        and previous_confidence in confidence_rank
    ):
        confiance = max(
            (computed_confidence, previous_confidence),
            key=lambda value: confidence_rank[value],
        )
    elif is_official:
        confiance = max(
            (computed_confidence, "moyen"),
            key=lambda value: confidence_rank[value],
        )
    else:
        confiance = computed_confidence

    resume_fr = str(item.get("resume_fr") or "").strip()
    translation_status = str(item.get("resume_traduction_statut") or "").strip()
    resume_fr_is_not_french = bool(
        resume_fr
        and (
            re.search(r"[\u0600-\u06FF]", resume_fr)
            or (
                lang.startswith("en")
                and detect_real_language(resume_fr, hint="en") != "fr"
            )
        )
    )
    if resume_fr_is_not_french:
        # A source-language excerpt must never be mislabeled as French.
        if not body:
            body = resume_fr
            item["resume"] = body
        resume_fr = ""
        translation_status = "absente"

    if resume_fr:
        if lang.startswith("fr"):
            translation_status = "original_fr"
        elif not (lang.startswith("en") and translation_status == "verifiee"):
            translation_status = "a_verifier"
    elif body and lang.startswith("fr"):
        resume_fr = body[:450].strip()
        translation_status = "original_fr"
    elif body:
        translated = _translate_to_french_local(body, lang)
        if translated and not re.search(r"[\u0600-\u06FF]", translated):
            resume_fr = translated
            translation_status = "a_verifier"
        else:
            translation_status = "absente"
    else:
        translation_status = "absente"

    merged_keywords = list(dict.fromkeys((item.get("mots_cles") or []) + sorted(set(matched_keywords))))

    item.update({
        "pole": primary_pole,
        "poles_secondaires": secondary_poles,
        "lien_maroc": lien_maroc,
        "score_pertinence": final_score,
        "priorite_veille": priorite,
        "confiance_classification": confiance,
        "classification_statut": "a_revoir" if confiance == "faible" else "classement_etaye",
        "mots_cles": merged_keywords,
        "resume_fr": resume_fr,
        "resume_traduction_statut": translation_status,
        "date_verification_le": now_iso,
    })
    return item


def _deduplicate_veille_items(items: list[dict]) -> int:
    """Link exact-URL duplicates only; title similarity remains a review candidate.

    A similar title is not sufficient evidence that two notices describe the
    same event. In particular, separate stages of a parliamentary process or
    separate activities during one summit must remain independent records.
    """
    leaders_by_url: dict[str, dict[str, Any]] = {}
    duplicates_found = 0

    for it in items:
        if it.get("espace") != "veille":
            continue

        url = str(it.get("url_publication") or "").strip()
        entry = {
            "id": it.get("id"),
            "source": it.get("revue_ou_institution") or it.get("source_id"),
            "url": url,
            "date": it.get("date_publication"),
        }
        leader = leaders_by_url.get(url) if url else None

        if leader is not None:
            sources_liees = list(leader.get("sources_liees") or [])
            if not any(s.get("id") == entry["id"] for s in sources_liees):
                sources_liees.append(entry)
            leader["sources_liees"] = sources_liees
            leader["doublons_detectes"] = max(0, len(sources_liees) - 1)
            it["doublon_de"] = leader.get("id")
            duplicates_found += 1
            continue

        it["sources_liees"] = [entry]
        it["doublons_detectes"] = 0
        if url:
            leaders_by_url[url] = it

    return duplicates_found


def _compact_json(payload: object) -> str:
    """Serialize large public snapshots compactly without changing their data."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def _clean_index_text(val: object) -> str:
    return clean_rss_text(clean_text(val))


def _load_json_list(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return [x for x in data["items"] if isinstance(x, dict)]
    except Exception:
        return []
    return []


def _load_existing_items(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return [x for x in data["items"] if isinstance(x, dict)]
    except Exception:
        return []
    return []


def _apply_date_corrections(
    items: list[dict], corrections_file: Path | None = None
) -> dict[str, int]:
    """Apply explicitly evidenced date corrections without changing editorial status."""
    path = corrections_file or DATE_CORRECTIONS_FILE
    try:
        corrections = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Impossible de charger le manifeste de corrections de dates: {path}") from exc
    if not isinstance(corrections, list):
        raise RuntimeError("Le manifeste de corrections de dates doit être une liste JSON.")

    by_id = {
        str(item.get("id")): item
        for item in items
        if isinstance(item, dict) and item.get("id")
    }
    result = {"applied": 0, "already_applied": 0, "conflicts": 0, "missing": 0}
    for correction in corrections:
        if not isinstance(correction, dict):
            raise RuntimeError("Entrée invalide dans le manifeste de corrections de dates.")
        item_id = str(correction.get("id") or "").strip()
        expected = str(correction.get("expected_date") or "").strip()
        corrected = str(correction.get("corrected_date") or "").strip()
        evidence = str(correction.get("evidence_url") or "").strip()
        if not item_id or not expected or not corrected or not evidence:
            raise RuntimeError("Correction de date incomplète : id, dates et preuve sont obligatoires.")
        for value in (expected, corrected):
            if not re.fullmatch(r"20\d{2}(?:-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01]))?)?", value):
                raise RuntimeError(f"Date de correction invalide pour {item_id}: {value}")
            try:
                parts = [int(part) for part in value.split("-")]
                if len(parts) == 1:
                    if not 2000 <= parts[0] <= 2099:
                        raise ValueError
                elif len(parts) == 2:
                    date(parts[0], parts[1], 1)
                else:
                    date(parts[0], parts[1], parts[2])
            except ValueError as exc:
                raise RuntimeError(f"Date de correction impossible pour {item_id}: {value}") from exc

        item = by_id.get(item_id)
        if item is None:
            result["missing"] += 1
            continue
        current = str(item.get("date_publication") or "").strip()
        if current == expected:
            item["date_publication"] = corrected
            result["applied"] += 1
        elif current == corrected:
            result["already_applied"] += 1
        else:
            result["conflicts"] += 1
    return result


def _refresh_publication_date_status(items: list[dict], reference_date: date | None = None) -> int:
    """Re-evaluate stored publication dates so old future flags do not persist."""
    updated = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        publication_date = item.get("date_publication")
        if not isinstance(publication_date, str) or not publication_date.strip():
            continue
        date_info = validate_publication_date(publication_date, reference_date=reference_date)
        anomaly_reason = date_info["date_statut"] if date_info["date_anomalie"] else None
        changed = False
        if item.get("date_statut") != date_info["date_statut"]:
            item["date_statut"] = date_info["date_statut"]
            changed = True
        if item.get("date_anomalie") != date_info["date_anomalie"]:
            item["date_anomalie"] = date_info["date_anomalie"]
            changed = True
        if anomaly_reason:
            if item.get("date_anomalie_motif") != anomaly_reason:
                item["date_anomalie_motif"] = anomaly_reason
                changed = True
        elif item.get("date_anomalie_motif"):
            item.pop("date_anomalie_motif", None)
            changed = True
        if changed:
            updated += 1
    return updated


def _clear_generic_summary_placeholders(item: dict) -> bool:
    """Remove known collector boilerplate while preserving the notice and its provenance."""
    prefixes = (
        "notice documentaire référencée par ",
        "publication ou donnée statistique du haut-commissariat au plan (hcp):",
    )
    changed = False
    for field in ("resume", "resume_fr", "resume_court", "resume_detaille"):
        value = str(item.get(field) or "").strip()
        if value and value.casefold().startswith(prefixes):
            item[field] = ""
            changed = True
    if changed:
        item["resume_traduction_statut"] = "absente"
        item["resume_qualite_statut"] = "placeholder_rejete"
        item["resume_qualite_motif"] = "texte_generique_collecteur"
    return changed


def _backfill_french_original_summaries(items: list[dict]) -> int:
    """Copy an existing French original abstract into resume_fr; never translate."""
    updated = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        language = str(item.get("langue_originale") or "").strip().lower()
        summary = str(item.get("resume") or "").strip()
        current = str(item.get("resume_fr") or "").strip()
        if language.startswith("fr") and summary and not current:
            item["resume_fr"] = summary
            item["resume_traduction_statut"] = "original_fr"
            updated += 1
    return updated


def _normalize_legacy_editorial_fields(items: list[dict]) -> int:
    """Normalize known legacy taxonomy aliases without changing document identity or content."""
    pole_aliases = {
        "relations_internationales_geopolitique": "relations_internationales_diplomatie",
        "interieur_securite": "securite_affaires_interieures",
    }
    lien_aliases = {
        "indirect_ou_source_nationale": "indirect_comparatif",
    }
    updated = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        pole = str(item.get("pole") or "").strip()
        normalized_pole = pole_aliases.get(pole)
        if normalized_pole and normalized_pole != pole:
            item["pole"] = normalized_pole
            updated += 1
        lien = str(item.get("lien_maroc") or "").strip()
        normalized_lien = lien_aliases.get(lien)
        if normalized_lien and normalized_lien != lien:
            item["lien_maroc"] = normalized_lien
            updated += 1
    return updated


def _title_date_key(item: dict) -> str:
    title = re.sub(r"\s+", " ", _clean_index_text(item.get("titre_original")).lower()).strip()
    dt = str(item.get("date_publication") or "").strip()[:10]
    return f"{title}|{dt}" if title else ""


def _url_key(item: dict) -> str:
    url = sanitize_url(item.get("url_publication"))
    return url.rstrip("/").lower() if url else ""


def _doi_key(item: dict) -> str:
    return normalize_doi(item.get("doi")) or ""


def _extract_domain(source: dict) -> str:
    if source.get("domain"):
        return str(source["domain"]).strip().lower()
    raw_url = str(source.get("url") or "").strip()
    if not raw_url:
        return ""
    try:
        return (urlsplit(raw_url).hostname or "").lower()
    except ValueError:
        return ""


def _statistics_warning_stage(statistics_count: int) -> str:
    """Name a warning stage according to whether any statistical series were collected."""
    return (
        "collecte_statistique_partielle"
        if statistics_count > 0
        else "collecte_statistique_sans_serie"
    )


def _content_fingerprint(item: dict) -> str:
    payload = {
        "id": item.get("id"),
        "titre_original": item.get("titre_original"),
        "auteurs": item.get("auteurs"),
        "revue_ou_institution": item.get("revue_ou_institution"),
        "mots_cles": item.get("mots_cles"),
        "date_publication": item.get("date_publication"),
        "statut_validation": item.get("statut_validation"),
        "langue_originale": item.get("langue_originale"),
        "type_document": item.get("type_document"),
        "espace": item.get("espace"),
        "pole": item.get("pole"),
        "poles_secondaires": item.get("poles_secondaires"),
        "lien_maroc": item.get("lien_maroc"),
        "priorite_veille": item.get("priorite_veille"),
        "confiance_classification": item.get("confiance_classification"),
        "url_publication": item.get("url_publication"),
        "doi": item.get("doi"),
        "doi_statut": item.get("doi_statut"),
        "metadata_enrichissement_tente_le": item.get("metadata_enrichissement_tente_le"),
        "metadata_enrichie_le": item.get("metadata_enrichie_le"),
        "metadata_source_enrichissement": item.get("metadata_source_enrichissement"),
        "pdf_direct": item.get("pdf_direct"),
        "resume": item.get("resume"),
        "resume_fr": item.get("resume_fr"),
        "resume_traduction_statut": item.get("resume_traduction_statut"),
        "analyse_strategique": item.get("analyse_strategique"),
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _merge_preserving_rich_fields(existing: dict, incoming: dict, now_iso: str) -> tuple[dict, bool]:
    merged = dict(existing)
    changed = False

    list_fields = ("auteurs", "mots_cles", "poles_secondaires")
    for lf in list_fields:
        new_list = incoming.get(lf)
        if isinstance(new_list, list) and len(new_list) > len(merged.get(lf) or []):
            merged[lf] = new_list
            changed = True

    scalar_fields = (
        "revue_ou_institution",
        "langue_originale",
        "lien_maroc",
        "priorite_veille",
        "url_publication",
        "pdf_direct",
        "resume",
        "resume_fr",
        "analyse_strategique",
    )
    for sf in scalar_fields:
        if sf == "pdf_direct" and merged.get("pdf_direct_blocked") is True:
            continue
        val = _clean_index_text(incoming.get(sf)) if sf in ("resume", "resume_fr", "analyse_strategique") else incoming.get(sf)
        if sf == "resume_fr" and isinstance(val, str):
            if re.search(r"[\u0600-\u06FF]", val):
                continue
            if str(incoming.get("langue_originale") or "").lower().startswith("en") and detect_real_language(val, hint="en") != "fr":
                continue
        if val is None or (isinstance(val, str) and not val.strip()):
            continue
        cur = merged.get(sf)
        if sf in ("resume", "resume_fr") and isinstance(cur, str) and _clean_index_text(cur) != cur:
            merged[sf] = _clean_index_text(cur)
            changed = True
        if not cur or (sf == "resume" and len(str(val)) > len(str(cur))):
            if cur != val:
                merged[sf] = val
                changed = True

    incoming_translation_status = incoming.get("resume_traduction_statut")
    current_translation_status = merged.get("resume_traduction_statut")
    incoming_french_summary = str(incoming.get("resume_fr") or "").strip()
    incoming_is_verified_french = bool(
        incoming_translation_status == "verifiee"
        and str(incoming.get("langue_originale") or "").lower().startswith("en")
        and incoming_french_summary
        and not re.search(r"[\u0600-\u06FF]", incoming_french_summary)
        and detect_real_language(incoming_french_summary, hint="en") == "fr"
    )
    if incoming_is_verified_french:
        if current_translation_status != "verifiee":
            merged["resume_traduction_statut"] = "verifiee"
            changed = True
    elif current_translation_status != "verifiee" and incoming_translation_status in ("a_verifier", "absente", "original_fr"):
        if not current_translation_status or current_translation_status == "absente" or incoming_translation_status == "original_fr":
            if current_translation_status != incoming_translation_status:
                merged["resume_traduction_statut"] = incoming_translation_status
                changed = True

    incoming_doi = incoming.get("doi")
    incoming_doi_status = incoming.get("doi_statut")
    current_doi_status = merged.get("doi_statut")
    if incoming_doi_status in ("valide", "invalide", "absent"):
        if incoming_doi_status == "valide" and incoming_doi:
            if merged.get("doi") != incoming_doi or current_doi_status != "valide":
                merged["doi"] = incoming_doi
                merged["doi_statut"] = "valide"
                changed = True
        elif not merged.get("doi") and current_doi_status != incoming_doi_status:
            merged["doi_statut"] = incoming_doi_status
            changed = True
    elif merged.get("doi") and not current_doi_status:
        merged["doi_statut"] = "valide"
        changed = True

    old_title = str(merged.get("titre_original") or "")
    new_title = _clean_index_text(incoming.get("titre_original"))
    old_title_is_listing_label = bool(re.match(r"^\d{1,2}\s+[A-Za-zÀ-ÿ.]+\s+20\d{2}\s+-", old_title))
    new_title_is_listing_label = bool(re.match(r"^\d{1,2}\s+[A-Za-zÀ-ÿ.]+\s+20\d{2}\s+-", new_title))
    if (
        new_title
        and incoming.get("source_id") == merged.get("source_id")
        and (old_title_is_listing_label and not new_title_is_listing_label or len(new_title) > len(old_title) and not new_title_is_listing_label)
    ):
        merged["titre_original"] = new_title
        changed = True

    old_date = str(merged.get("date_publication") or "")
    new_date = str(incoming.get("date_publication") or "")
    if new_date and len(new_date) > len(old_date) and not incoming.get("date_anomalie"):
        merged["date_publication"] = new_date
        merged["date_statut"] = incoming.get("date_statut") or merged.get("date_statut")
        changed = True

    confidence_rank = {"faible": 1, "moyen": 2, "eleve": 3}
    old_rank = confidence_rank.get(str(merged.get("confiance_classification") or ""), 0)
    new_rank = confidence_rank.get(str(incoming.get("confiance_classification") or ""), 0)
    if new_rank >= old_rank and new_rank > 0:
        for field in ("type_document", "espace", "pole", "confiance_classification", "classification_statut"):
            value = incoming.get(field)
            if value and merged.get(field) != value:
                merged[field] = value
                changed = True

    incoming_date = str(incoming.get("date_publication") or "").strip()
    merged_date = str(merged.get("date_publication") or "").strip()
    if (
        incoming_date
        and incoming_date == merged_date
        and incoming.get("date_anomalie") is not None
        and merged.get("date_anomalie") != incoming.get("date_anomalie")
    ):
        merged["date_anomalie"] = bool(incoming.get("date_anomalie"))
        merged["date_statut"] = incoming.get("date_statut") or merged.get("date_statut")
        changed = True

    if incoming.get("texte_integral_disponible") and not merged.get("texte_integral_disponible"):
        merged["texte_integral_disponible"] = True
        changed = True

    if isinstance(incoming.get("score_pertinence"), (int, float)):
        new_score = int(incoming["score_pertinence"])
        if new_score > int(merged.get("score_pertinence") or 0):
            merged["score_pertinence"] = new_score
            changed = True

    if not merged.get("collecte_le") and incoming.get("collecte_le"):
        merged["collecte_le"] = incoming["collecte_le"]
        changed = True

    if changed:
        merged["mis_a_jour_le"] = now_iso

    return merged, changed


def _sync_public_index(src_file: Path, dst_file: Path) -> None:
    if not src_file.exists():
        return
    dst_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src_file, dst_file)


def _is_superseded_legacy_bam_series(previous: dict, current_series: dict) -> bool:
    """Drop pre-sheet-ID BAM entries when the same dataset/label now has sheet-specific IDs."""
    code = str(previous.get("indicator_code") or "")
    if not code.startswith("BAM_CKAN_") or previous.get("source_position"):
        return False
    dataset_name = clean_text(previous.get("dataset_name") or "")
    label = clean_text(previous.get("label_fr") or "")
    if not dataset_name or not label:
        return False
    return any(
        str(series.get("indicator_code") or "").startswith("BAM_CKAN_")
        and bool(series.get("sheet_name"))
        and bool(series.get("source_position"))
        and clean_text(series.get("dataset_name") or "") == dataset_name
        and clean_text(series.get("label_fr") or "") == label
        for series in current_series.values()
        if isinstance(series, dict)
    )


def _carry_forward_statistics_series(series: dict, generated_at: str) -> dict | None:
    """Retain a stale series only after sanitizing its published history."""
    if not isinstance(series, dict):
        return None
    last_successful = series.get("last_successful_collection_at")
    carried = _merge_statistics_series(None, series, generated_at)
    carried["collection_status"] = "carried_forward"
    if last_successful is None:
        carried.pop("last_successful_collection_at", None)
    else:
        carried["last_successful_collection_at"] = last_successful
    return carried if _is_valid_statistics_series(carried) else None


def _is_finite_statistics_value(value: object) -> bool:
    """Accept explicit missing values and finite numeric observations, never booleans."""
    if value is None:
        return True
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, TypeError, ValueError):
        return False


def _is_valid_statistics_series(series: dict) -> bool:
    """Validate observation shapes and numeric values for every source, plus BAM metadata."""
    if not isinstance(series, dict):
        return False

    history = series.get("history", [])
    if history is None:
        history = []
    if not isinstance(history, list):
        return False

    points = list(history)
    for field in ("previous", "latest"):
        point = series.get(field)
        if point is not None:
            if not isinstance(point, dict):
                return False
            points.append(point)

    if not points:
        return False

    has_numeric_observation = False
    for point in points:
        if not isinstance(point, dict):
            return False
        period_value = point.get("year")
        if (
            isinstance(period_value, bool)
            or not isinstance(period_value, (str, int))
            or not str(period_value).strip()
        ):
            return False
        value = point.get("value")
        if not _is_finite_statistics_value(value):
            return False
        if value is not None:
            has_numeric_observation = True

    if not has_numeric_observation:
        return False

    code = str(series.get("indicator_code") or "")
    if not code.startswith("BAM_CKAN_"):
        return True

    unit = clean_text(series.get("unit_fr") or series.get("unit_ar") or "")
    if unit in {"", "*", "**", "Unité publiée par BAM", "Unité non précisée"}:
        return False

    current_year = datetime.now(timezone.utc).year
    valid_periods = set()
    for point in points:
        period = str(point.get("year") or "").strip()
        year_match = re.match(r"^(20\d{2}|19\d{2})", period)
        if not year_match or int(year_match.group(1)) > current_year or point.get("value") is None:
            return False

        if re.fullmatch(r"(?:19|20)\d{2}", period):
            pass
        elif re.fullmatch(r"(?:19|20)\d{2}-(?:0[1-9]|1[0-2])", period):
            pass
        elif re.fullmatch(r"(?:19|20)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])", period):
            try:
                datetime.strptime(period, "%Y-%m-%d")
            except ValueError:
                return False
        elif re.fullmatch(r"(?:19|20)\d{2}-T[1-4]", period, re.IGNORECASE):
            pass
        elif re.fullmatch(r"(?:19|20)\d{2}-S[12]", period, re.IGNORECASE):
            pass
        else:
            return False

        valid_periods.add(period)

    return len(valid_periods) >= 2


def _statistics_period_sort_key(period: str, collected_at: str) -> tuple:
    """Return a chronological key for the period formats used by KITN collectors."""
    raw = str(period or "").strip()
    parsed = None

    for pattern, fmt in (
        (r"(?:19|20)\d{2}-\d{2}-\d{2}", "%Y-%m-%d"),
        (r"(?:19|20)\d{2}-\d{2}", "%Y-%m"),
        (r"(?:19|20)\d{2}", "%Y"),
    ):
        if re.fullmatch(pattern, raw):
            try:
                parsed = datetime.strptime(raw, fmt)
            except ValueError:
                parsed = None
            break

    semester = re.fullmatch(r"((?:19|20)\d{2})-S([12])", raw, re.IGNORECASE)
    if semester:
        parsed = datetime(int(semester.group(1)), 1 if semester.group(2) == "1" else 7, 1)

    quarter = re.fullmatch(r"((?:19|20)\d{2})-T([1-4])", raw, re.IGNORECASE)
    if quarter:
        parsed = datetime(int(quarter.group(1)), (int(quarter.group(2)) - 1) * 3 + 1, 1)
    else:
        quarter = re.fullmatch(r"T([1-4])[-/]((?:19|20)\d{2})", raw, re.IGNORECASE)
        if quarter:
            parsed = datetime(int(quarter.group(2)), (int(quarter.group(1)) - 1) * 3 + 1, 1)

    normalized = raw.casefold().replace("’", "'")
    try:
        anchor = datetime.strptime(str(collected_at)[:10], "%Y-%m-%d")
    except ValueError:
        anchor = datetime.now(timezone.utc).replace(tzinfo=None)
    if normalized in ("aujourd'hui", "aujourdhui", "today"):
        parsed = anchor
    elif normalized in ("veille", "hier", "yesterday"):
        parsed = anchor - timedelta(days=1)

    if parsed is not None:
        return (0, parsed.strftime("%Y-%m-%d"), raw)
    return (1, raw, raw)


def _merge_statistics_series(existing: dict | None, incoming: dict, collected_at: str) -> dict:
    """Merge a newly collected series with its history without losing older observations."""
    merged = dict(existing) if isinstance(existing, dict) else {}
    incoming = dict(incoming) if isinstance(incoming, dict) else {}

    for key, value in incoming.items():
        if key in ("history", "latest", "previous"):
            continue
        if value is not None and value != "":
            merged[key] = value

    old_history = merged.get("history") if isinstance(merged.get("history"), list) else []
    new_history = incoming.get("history") if isinstance(incoming.get("history"), list) else []
    points_by_period: dict[str, dict] = {}
    for point in old_history + new_history:
        raw_period = point.get("year") if isinstance(point, dict) else None
        if (
            not isinstance(point, dict)
            or isinstance(raw_period, bool)
            or not isinstance(raw_period, (str, int))
            or not str(raw_period).strip()
            or not _is_finite_statistics_value(point.get("value"))
        ):
            continue
        normalized_point = dict(point)
        normalized_point["year"] = str(raw_period).strip()
        points_by_period[normalized_point["year"]] = normalized_point

    incoming_periods = {
        str(point.get("year")).strip()
        for point in new_history
        if isinstance(point, dict)
        and point.get("year") is not None
        and str(point.get("year")).strip()
    }
    for field in ("previous", "latest"):
        point = incoming.get(field)
        raw_period = point.get("year") if isinstance(point, dict) else None
        if (
            not isinstance(point, dict)
            or isinstance(raw_period, bool)
            or not isinstance(raw_period, (str, int))
            or not str(raw_period).strip()
            or not _is_finite_statistics_value(point.get("value"))
        ):
            continue

        period = str(raw_period).strip()
        if period in incoming_periods:
            continue
        if new_history:
            if field != "previous" or len(incoming_periods) != 1:
                continue
            latest_period = next(iter(incoming_periods))
            if _statistics_period_sort_key(period, collected_at) >= _statistics_period_sort_key(latest_period, collected_at):
                continue
        points_by_period[period] = dict(point)

    if points_by_period:
        merged["history"] = [
            points_by_period[key]
            for key in sorted(points_by_period, key=lambda period: _statistics_period_sort_key(period, collected_at))
        ]
        merged["latest"] = merged["history"][-1]
        if len(merged["history"]) > 1:
            merged["previous"] = merged["history"][-2]
        else:
            merged.pop("previous", None)
    elif old_history or new_history:
        merged.pop("history", None)
        merged.pop("latest", None)
        merged.pop("previous", None)
    else:
        if isinstance(incoming.get("latest"), dict):
            merged["latest"] = incoming["latest"]
        if isinstance(incoming.get("previous"), dict):
            merged["previous"] = incoming["previous"]

    merged["last_successful_collection_at"] = collected_at
    merged["collection_status"] = "collected"
    return merged


def _merge_valid_statistics_series(existing: dict | None, incoming: dict, collected_at: str) -> dict | None:
    """Merge a candidate series only when its new data and resulting history pass quality checks."""
    if not _is_valid_statistics_series(incoming):
        return None
    merged = _merge_statistics_series(existing, incoming, collected_at)
    if not _is_valid_statistics_series(merged):
        return None
    return merged


def _merge_regional_statistics_series(
    existing: dict | None,
    incoming: dict,
    collected_at: str,
) -> dict | None:
    """Merge one regional indicator while preserving earlier annual or quarterly observations."""
    key = str(incoming.get("series_key") or incoming.get("id") or "").strip()
    history = incoming.get("history")
    if not key or not isinstance(history, list) or not history:
        return None

    if isinstance(existing, dict):
        compatibility_fields = (
            "unit_fr",
            "unit_ar",
            "frequency",
            "geography_level",
            "geography_code",
            "residence_scope",
            "comparability_group",
        )
        for field in compatibility_fields:
            old_value = existing.get(field)
            new_value = incoming.get(field)
            if old_value not in (None, "") and new_value not in (None, ""):
                if str(old_value).strip().casefold() != str(new_value).strip().casefold():
                    return None

    merged = dict(existing or {})
    for field, value in incoming.items():
        if field != "history" and value is not None and value != "":
            merged[field] = value

    points_by_period: dict[str, dict] = {}
    existing_history = (existing or {}).get("history")
    if isinstance(existing_history, list):
        for point in existing_history:
            if not isinstance(point, dict):
                continue
            raw_period = point.get("year")
            if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
                continue
            period = str(raw_period).strip()
            if not period:
                continue
            value = point.get("value")
            if not _is_finite_statistics_value(value):
                continue
            normalized = dict(point)
            normalized["year"] = period
            points_by_period[period] = normalized
    incoming_valid_count = 0
    incoming_numeric_count = 0
    for point in history:
        if not isinstance(point, dict):
            return None
        raw_period = point.get("year")
        if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
            return None
        period = str(raw_period).strip()
        if not period:
            return None
        value = point.get("value")
        if not _is_finite_statistics_value(value):
            return None
        normalized = dict(point)
        normalized["year"] = period
        points_by_period[period] = normalized
        incoming_valid_count += 1
        if value is not None:
            incoming_numeric_count += 1

    hcp_suppressed_series = (
        str(incoming.get("indicator_code") or "").startswith("HCP_EMO_REGIONAL_")
        and incoming_valid_count > 0
        and incoming_numeric_count == 0
        and all(
            isinstance(point, dict)
            and point.get("value") is None
            and point.get("quality_flag") in {"not_available", "insufficient_significance"}
            for point in history
        )
    )

    if (
        incoming_valid_count == 0
        or (incoming_numeric_count == 0 and not hcp_suppressed_series)
        or not points_by_period
    ):
        return None
    merged_history = sorted(
        points_by_period.values(),
        key=lambda point: _statistics_period_sort_key(point.get("year"), collected_at),
    )
    merged["history"] = merged_history
    merged["latest"] = merged_history[-1]
    if len(merged_history) > 1:
        merged["previous"] = merged_history[-2]
    else:
        merged.pop("previous", None)
    merged["last_successful_collection_at"] = collected_at
    merged["collection_status"] = "collected"
    return merged


def _regional_previous_numeric_point(point: object) -> dict | None:
    """Return the immediate previous point only when it is a real numeric observation."""
    if not isinstance(point, dict):
        return None
    if not _is_finite_statistics_value(point.get("value")) or point.get("value") is None:
        return None
    period = point.get("year")
    if isinstance(period, bool) or not isinstance(period, (str, int)) or not str(period).strip():
        return None
    return dict(point)


def _carry_forward_regional_statistics_series(series: dict, generated_at: str) -> dict | None:
    """Sanitize a stale regional series without pretending it was freshly collected."""
    if not isinstance(series, dict):
        return None
    history = series.get("history")
    if not isinstance(history, list):
        return None

    points_by_period: dict[str, dict] = {}
    candidates = list(history)
    for field in ("previous", "latest"):
        point = series.get(field)
        if isinstance(point, dict):
            candidates.append(point)

    for point in candidates:
        if not isinstance(point, dict):
            continue
        raw_period = point.get("year")
        if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
            continue
        period = str(raw_period).strip()
        if not period or not _is_finite_statistics_value(point.get("value")):
            continue
        normalized = dict(point)
        normalized["year"] = period
        points_by_period[period] = normalized

    has_numeric_observation = any(
        point.get("value") is not None for point in points_by_period.values()
    )
    hcp_suppressed_series = (
        str(series.get("indicator_code") or "").startswith("HCP_EMO_REGIONAL_")
        and bool(points_by_period)
        and all(
            point.get("value") is None
            and point.get("quality_flag") in {"not_available", "insufficient_significance"}
            for point in points_by_period.values()
        )
    )
    if not has_numeric_observation and not hcp_suppressed_series:
        return None

    carried = dict(series)
    carried_history = sorted(
        points_by_period.values(),
        key=lambda point: _statistics_period_sort_key(point["year"], generated_at),
    )
    carried["history"] = carried_history
    carried["latest"] = carried_history[-1]
    if len(carried_history) > 1:
        carried["previous"] = carried_history[-2]
    else:
        carried.pop("previous", None)
    carried["collection_status"] = "carried_forward"
    return carried


def _select_active_sources(sources: list[dict]) -> list[dict]:
    """Validate source identity and enabled flags before any collection starts."""
    active_sources: list[dict] = []
    seen_ids: set[str] = set()
    for index, source in enumerate(sources):
        if "enabled" in source and not isinstance(source["enabled"], bool):
            raise ValueError(
                f"Source #{index + 1}: le champ 'enabled' doit être un booléen JSON."
            )
        if source.get("enabled", True) is False:
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError(
                f"Source #{index + 1}: identifiant 'id' obligatoire pour toute source activée."
            )
        normalized_id = source_id.strip()
        if normalized_id in seen_ids:
            raise ValueError(f"Identifiant de source activée dupliqué : {normalized_id}.")
        seen_ids.add(normalized_id)
        active_sources.append(source)
    return active_sources


def _alert_to_index_item(alert: dict, now_iso: str) -> dict | None:
    """Convert a veille_bot alert dict into a KITN index item compatible with run_pipeline."""
    if not isinstance(alert, dict):
        return None
    title = _clean_index_text(alert.get("titre") or "")
    url = sanitize_url(alert.get("url") or "")
    if not title or not url:
        return None
    pub_date = str(alert.get("date_publication") or "").strip()[:10] or None
    date_info = validate_publication_date(pub_date)
    domaine = str(alert.get("domaine") or "institutions_gouvernance").strip()
    source_id = str(alert.get("source_id") or "veille_bot").strip()
    source_nom = _clean_index_text(alert.get("source_nom") or source_id or "Veille Maroc")
    if not source_nom:
        source_nom = "Veille Maroc"
    langue = str(alert.get("langue") or "fr").strip()
    summary = _clean_index_text(alert.get("resume") or "")
    item = {
        "id": str(alert.get("id") or f"veille_{hashlib.sha256(url.encode('utf-8')).hexdigest()[:14]}"),
        "titre_original": title,
        "auteurs": [],
        "revue_ou_institution": source_nom,
        "source_nom": source_nom,
        "source_name": source_nom,
        "mots_cles": ["Veille", "Maroc", domaine],
        "date_publication": pub_date,
        "date_statut": date_info["date_statut"],
        "date_anomalie": date_info["date_anomalie"],
        "statut_validation": "a_verifier",
        "langue_originale": langue,
        "type_document": "article_presse",
        "espace": "veille",
        "pole": domaine,
        "poles_secondaires": [],
        "confiance_classification": "eleve",
        "url_publication": url,
        "pdf_direct": None,
        "texte_integral_disponible": False,
        "resume": summary,
        "resume_fr": summary if langue == "fr" else "",
        "resume_traduction_statut": "original_fr" if langue.startswith("fr") else "absente",
        "analyse_strategique": "",
        "origine": "veille_bot",
        "source_id": source_id,
        "collecte_le": str(alert.get("detecte_le") or now_iso),
        "mis_a_jour_le": now_iso,
    }
    return _apply_veille_classification(item, is_official=False, now_iso=now_iso)


def _veille_bot_options_from_env() -> tuple[int, bool]:
    """Return bounded legacy RSS-bot limits; defaults preserve production behaviour."""
    try:
        requested_items = int(os.environ.get("KITN_VEILLE_BOT_MAX_ITEMS_PER_FEED", "25"))
    except (TypeError, ValueError):
        requested_items = 25
    max_items_per_feed = max(0, min(25, requested_items))
    enrich_value = os.environ.get("KITN_VEILLE_BOT_ENRICH_HTML", "1").strip().lower()
    enrich_html = enrich_value not in {"0", "false", "no", "off"}
    return max_items_per_feed, enrich_html


def run() -> dict:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sources = _load_json_list(SOURCES_FILE)
    active_sources = _select_active_sources(sources)

    existing_items = _load_existing_items(INDEX_FILE)
    by_id: dict[str, dict] = {}
    td_to_id: dict[str, str] = {}
    url_to_id: dict[str, str] = {}
    doi_to_id: dict[str, str] = {}
    order_ids: list[str] = []

    for item in existing_items:
        iid = str(item.get("id") or "").strip()
        if not iid:
            continue
        normalized = dict(item)
        _clear_generic_summary_placeholders(normalized)
        normalized["titre_original"] = _clean_index_text(normalized.get("titre_original"))
        normalized["resume"] = _clean_index_text(normalized.get("resume"))
        normalized["resume_fr"] = _clean_index_text(normalized.get("resume_fr"))
        normalized["url_publication"] = sanitize_url(normalized.get("url_publication"))
        normalized["pdf_direct"] = sanitize_url(normalized.get("pdf_direct"))
        if not _clean_index_text(normalized.get("revue_ou_institution")):
            fallback_src = _clean_index_text(
                normalized.get("source_nom")
                or normalized.get("source_name")
                or normalized.get("source_id")
                or "Veille Maroc"
            )
            normalized["revue_ou_institution"] = fallback_src or "Veille Maroc"
        if not normalized.get("espace"):
            normalized["espace"] = resolve_space(
                str(normalized.get("type_document") or ""),
                str(normalized.get("pole") or ""),
            )
        normalized = _apply_veille_classification(normalized, is_official=False, now_iso=now_iso)
        td = _title_date_key(normalized)
        url_key = _url_key(normalized)
        doi_key = _doi_key(normalized)
        existing_id = doi_to_id.get(doi_key) if doi_key else None
        existing_id = existing_id or (td_to_id.get(td) if td else None)
        existing_id = existing_id or (url_to_id.get(url_key) if url_key else None)
        if existing_id:
            by_id[existing_id], _ = _merge_preserving_rich_fields(by_id[existing_id], normalized, now_iso)
            if td:
                td_to_id.setdefault(td, existing_id)
            if url_key:
                url_to_id[url_key] = existing_id
            if doi_key:
                doi_to_id[doi_key] = existing_id
            continue
        by_id[iid] = normalized
        if td:
            td_to_id[td] = iid
        if url_key:
            url_to_id[url_key] = iid
        if doi_key:
            doi_to_id[doi_key] = iid
        order_ids.append(iid)

    manual_raw = _load_json_list(MANUAL_CONTRIBUTIONS_FILE)
    for m_entry in manual_raw:
        proc = process_raw_item(
            m_entry,
            {"id": "manual_studio", "name": "Contribution manuelle KITN", "enabled": True},
            now_iso=now_iso,
            bypass_relevance=True,
        )
        if not proc:
            continue
        proc["origine"] = "manuel"
        proc = _apply_veille_classification(proc, is_official=False, now_iso=now_iso)
        iid = proc["id"]
        td = _title_date_key(proc)
        url_key = _url_key(proc)
        doi_key = _doi_key(proc)
        target_id = iid if iid in by_id else (doi_to_id.get(doi_key) if doi_key else None)
        target_id = target_id or td_to_id.get(td) or (url_to_id.get(url_key) if url_key else None)
        if target_id:
            by_id[target_id], _ = _merge_preserving_rich_fields(by_id[target_id], proc, now_iso)
            if td:
                td_to_id.setdefault(td, target_id)
            if url_key:
                url_to_id[url_key] = target_id
            if doi_key:
                doi_to_id[doi_key] = target_id
        else:
            by_id[iid] = proc
            if td:
                td_to_id[td] = iid
            if url_key:
                url_to_id[url_key] = iid
            if doi_key:
                doi_to_id[doi_key] = iid
            order_ids.append(iid)

    total_fetched = 0
    total_processed = 0
    total_added = 0
    total_updated = 0
    health_records: list[dict] = []
    statistics_series: dict[str, dict] = {}
    regional_statistics: dict[str, dict] = {}

    for src in active_sources:
        sid = str(src.get("id") or "unknown")
        src_started = time.monotonic()
        fetched_count = 0
        accepted_count = 0
        statistics_count = 0
        regional_statistics_count = 0
        statistics_codes: list[str] = []
        statistics_warnings: list[str] = []
        configured_statistics_codes: list[str] = []
        missing_statistics_codes: list[str] = []
        status = "ok"
        stage = "collecte_effectuee"
        error_msg = None
        error_type = None
        is_official_src = bool(src.get("official") or src.get("is_official_morocco"))

        try:
            fetch_started = time.monotonic()
            raw_items = collect_from_source(src)
            fetch_duration_ms = int((time.monotonic() - fetch_started) * 1000)
            proc_started = time.monotonic()

            fetched_count = len(raw_items)
            total_fetched += fetched_count
            for raw in raw_items:
                if isinstance(raw, dict):
                    warnings = raw.get("statistics_collection_warnings")
                    if isinstance(warnings, list):
                        statistics_warnings.extend(str(warning) for warning in warnings if warning)
                regional_items = raw.get("regional_statistics") if isinstance(raw, dict) else None
                if isinstance(regional_items, list):
                    for regional in regional_items:
                        if not isinstance(regional, dict):
                            continue
                        regional_key = str(regional.get("series_key") or regional.get("id") or "").strip()
                        merged_regional = _merge_regional_statistics_series(
                            regional_statistics.get(regional_key), regional, now_iso
                        )
                        if merged_regional is None:
                            statistics_warnings.append(
                                f"Série régionale HCP rejetée : {regional_key or 'identifiant absent'}."
                            )
                            continue
                        regional_statistics[regional_key] = merged_regional
                        regional_statistics_count += 1

                series = raw.get("statistics_series") if isinstance(raw, dict) else None
                if isinstance(series, dict) and series.get("indicator_code"):
                    code = str(series["indicator_code"])
                    merged_series = _merge_valid_statistics_series(
                        statistics_series.get(code), series, now_iso
                    )
                    if merged_series is None:
                        statistics_warnings.append(
                            f"Série statistique {code} rejetée : unité, période ou observations non conformes."
                        )
                        continue
                    statistics_series[code] = merged_series
                    statistics_count += 1
                    statistics_codes.append(code)
            configured_statistics_codes = sorted({
                str(indicator.get("code") or "").strip()
                for indicator in (src.get("indicators") or [])
                if isinstance(indicator, dict) and str(indicator.get("code") or "").strip()
            })
            missing_statistics_codes = sorted(set(configured_statistics_codes) - set(statistics_codes))
            for missing_code in missing_statistics_codes:
                statistics_warnings.append(
                    f"{missing_code} : indicateur configuré mais aucune série collectée lors de cette exécution."
                )
            statistics_warnings = sorted(set(statistics_warnings))
            if not raw_items:
                status = "warning"
                stage = "aucun_contenu"
                error_msg = "Aucun document exploitable détecté par le collecteur."

            for raw in raw_items:
                proc = process_raw_item(raw, src, now_iso=now_iso)
                if not proc:
                    continue
                proc["titre_original"] = _clean_index_text(proc.get("titre_original"))
                proc["resume"] = _clean_index_text(proc.get("resume"))
                proc["resume_fr"] = _clean_index_text(proc.get("resume_fr"))
                proc = _apply_veille_classification(proc, is_official=is_official_src, now_iso=now_iso)
                accepted_count += 1
                total_processed += 1
                iid = proc["id"]
                td = _title_date_key(proc)
                url_key = _url_key(proc)
                doi_key = _doi_key(proc)
                target_id = iid if iid in by_id else (doi_to_id.get(doi_key) if doi_key else None)
                target_id = target_id or td_to_id.get(td) or (url_to_id.get(url_key) if url_key else None)
                if target_id:
                    before_fp = _content_fingerprint(by_id[target_id])
                    by_id[target_id], _ = _merge_preserving_rich_fields(by_id[target_id], proc, now_iso)
                    if td:
                        td_to_id.setdefault(td, target_id)
                    if url_key:
                        url_to_id[url_key] = target_id
                    if doi_key:
                        doi_to_id[doi_key] = target_id
                    after_fp = _content_fingerprint(by_id[target_id])
                    if before_fp != after_fp:
                        total_updated += 1
                else:
                    by_id[iid] = proc
                    if td:
                        td_to_id[td] = iid
                    if url_key:
                        url_to_id[url_key] = iid
                    if doi_key:
                        doi_to_id[doi_key] = iid
                    order_ids.append(iid)
                    total_added += 1

            processing_duration_ms = int((time.monotonic() - proc_started) * 1000)

            is_statistics_source = bool(
                configured_statistics_codes
                or statistics_count
                or src.get("statistics_pages")
                or src.get("statistics_url")
                or src.get("indicators")
            )

            if fetched_count > 0 and accepted_count == 0:
                if statistics_count > 0 or statistics_warnings:
                    status = "warning" if statistics_warnings else "ok"
                    stage = (
                        (
                            _statistics_warning_stage(statistics_count)
                            if is_statistics_source
                            else "collecte_partielle"
                        )
                        if statistics_warnings
                        else "series_statistiques_collectees"
                    )
                    error_msg = "; ".join(statistics_warnings[:3]) if statistics_warnings else None
                else:
                    status = "warning"
                    stage = "aucun_document_pertinent"
                    error_msg = "Des éléments ont été collectés, mais aucun n'a passé les contrôles de pertinence."

            if statistics_warnings and status == "ok":
                status = "warning"
                stage = (
                    _statistics_warning_stage(statistics_count)
                    if is_statistics_source
                    else "collecte_partielle"
                )
                error_msg = "; ".join(statistics_warnings[:3])

        except Exception as exc:
            fetch_duration_ms = int((time.monotonic() - src_started) * 1000)
            processing_duration_ms = 0
            error_type = type(exc).__name__
            frames = traceback.extract_tb(exc.__traceback__)
            if frames:
                frame = frames[-1]
                error_location = f"{Path(frame.filename).name}:{frame.lineno}:{frame.name}"
            else:
                error_location = "unknown"
            status = "error"
            stage = "erreur_collecte"
            error_msg = str(exc)

        duration_ms = int((time.monotonic() - src_started) * 1000)
        health_records.append({
            "source_id": sid,
            "source_name": src.get("name") or sid,
            "domain": _extract_domain(src),
            "target_space": src.get("target_space") or src.get("space") or resolve_space(str(src.get("default_doc_type") or ""), ""),
            "type": src.get("type") or "",
            "enabled": True,
            "status": status,
            "stage": stage,
            "duration_ms": duration_ms,
            "fetch_duration_ms": fetch_duration_ms,
            "processing_duration_ms": processing_duration_ms,
            "fetched": fetched_count,
            "accepted": accepted_count,
            "statistics_configured": len(configured_statistics_codes),
            "statistics_configured_indicators": configured_statistics_codes,
            "statistics_collected": statistics_count,
            "regional_statistics_collected": regional_statistics_count,
            "statistics_indicators": sorted(set(statistics_codes)),
            "statistics_missing_indicators": missing_statistics_codes,
            "statistics_warnings": statistics_warnings,
            "error": error_msg,
            "error_type": error_type,
            "error_location": error_location if status == "error" else "",
            "checked_at": now_iso,
        })

    has_enabled_veille_source = any(
        (str(s.get("target_space") or s.get("space") or "").lower() == "veille")
        for s in active_sources
    )
    if has_enabled_veille_source:
        veille_feed_diagnostics: list[dict[str, Any]] = []
        try:
            bot_max_items, bot_enrich_html = _veille_bot_options_from_env()
            veille_alerts = run_veille_bot(
                include_disabled_hespress=False,
                enrich_html=bot_enrich_html,
                max_items_per_feed=bot_max_items,
                diagnostics=veille_feed_diagnostics,
            )
        except Exception as exc:
            veille_alerts = []
            print(
                "KITN_RSS_PIPELINE_DIAGNOSTIC "
                + json.dumps({"status": "error", "error_type": type(exc).__name__}, sort_keys=True),
                flush=True,
            )

        feed_metrics = {str(metric["feed_id"]): metric for metric in veille_feed_diagnostics}
        for alert in veille_alerts:
            feed_metric = feed_metrics.get(str(alert.get("source_id") or ""))
            proc = _alert_to_index_item(alert, now_iso)
            if not proc:
                if feed_metric is not None:
                    feed_metric["rejected_by_pipeline"] = feed_metric.get("rejected_by_pipeline", 0) + 1
                continue
            if feed_metric is not None:
                feed_metric["processed_by_pipeline"] = feed_metric.get("processed_by_pipeline", 0) + 1
            iid = proc["id"]
            td = _title_date_key(proc)
            url_key = _url_key(proc)
            target_id = iid if iid in by_id else (td_to_id.get(td) if td else None)
            target_id = target_id or (url_to_id.get(url_key) if url_key else None)
            if target_id:
                before_fp = _content_fingerprint(by_id[target_id])
                by_id[target_id], _ = _merge_preserving_rich_fields(by_id[target_id], proc, now_iso)
                if td:
                    td_to_id.setdefault(td, target_id)
                if url_key:
                    url_to_id[url_key] = target_id
                if before_fp != _content_fingerprint(by_id[target_id]):
                    total_updated += 1
            else:
                by_id[iid] = proc
                if td:
                    td_to_id[td] = iid
                if url_key:
                    url_to_id[url_key] = iid
                order_ids.append(iid)
                total_added += 1

        for metric in veille_feed_diagnostics:
            print(
                "KITN_RSS_PIPELINE_DIAGNOSTIC "
                + json.dumps(metric, ensure_ascii=False, sort_keys=True),
                flush=True,
            )

    try:
        requested_enrichment_limit = int(os.environ.get("KITN_DOI_ENRICHMENT_LIMIT", "30"))
    except (TypeError, ValueError):
        requested_enrichment_limit = 30
    enrichment_limit = max(0, min(30, requested_enrichment_limit))
    enrichment_attempted = 0
    doi_enrichment_attempted = 0
    title_lookup_attempted = 0
    enrichment_updated = 0
    for iid in order_ids:
        if enrichment_attempted >= enrichment_limit:
            break
        item = by_id.get(iid)
        if not item:
            continue
        is_scientific_publication = _is_doi_enrichment_candidate(item)
        doi = normalize_doi(item.get("doi"))
        if not is_scientific_publication:
            continue
        needs_metadata = _needs_crossref_enrichment(item)
        if not needs_metadata:
            continue

        last_attempt = str(item.get("metadata_enrichissement_tente_le") or "").strip()
        if last_attempt:
            try:
                last_attempt_dt = datetime.fromisoformat(last_attempt.replace("Z", "+00:00"))
                current_dt = datetime.fromisoformat(now_iso.replace("Z", "+00:00"))
                if current_dt - last_attempt_dt < timedelta(days=1 if not doi else 7):
                    continue
            except ValueError:
                pass

        enrichment_attempted += 1
        if doi:
            doi_enrichment_attempted += 1
        else:
            title_lookup_attempted += 1
        item["metadata_enrichissement_tente_le"] = now_iso
        try:
            if doi:
                raw_enrichment = collect_crossref_by_doi(doi)
            else:
                title = str(item.get("titre_original") or "").strip()
                normalized_title = _normalize_for_matching(title, str(item.get("langue_originale") or ""))
                candidates = collect_crossref_by_title(title)
                ranked_candidates = sorted(
                    candidates,
                    key=lambda candidate: SequenceMatcher(
                        None,
                        normalized_title,
                        _normalize_for_matching(str(candidate.get("title") or "")),
                    ).ratio(),
                    reverse=True,
                )
                raw_enrichment = next(
                    (
                        candidate for candidate in ranked_candidates
                        if _crossref_candidate_matches_item(item, candidate)
                    ),
                    None,
                )
            if not raw_enrichment:
                continue
            if not doi and not _crossref_candidate_matches_item(item, raw_enrichment):
                continue
            if doi and not _crossref_candidate_matches_item(item, raw_enrichment):
                continue
            enrichment_source = {
                "id": "crossref_doi_enrichment",
                "name": "Crossref — enrichissement par DOI",
                "target_space": "science",
                "default_doc_type": "publication_scientifique",
                "lang_hint": item.get("langue_originale") or "en",
            }
            enriched = process_raw_item(
                raw_enrichment,
                enrichment_source,
                now_iso=now_iso,
                bypass_relevance=True,
            )
            if not enriched:
                continue
            before_fp = _content_fingerprint(item)
            merged, changed = _merge_preserving_rich_fields(item, enriched, now_iso)
            if changed:
                merged["metadata_enrichie_le"] = now_iso
                merged["metadata_source_enrichissement"] = "Crossref"
                by_id[iid] = merged
                if before_fp != _content_fingerprint(merged):
                    enrichment_updated += 1
        except Exception:
            continue

    final_items = [by_id[iid] for iid in order_ids if iid in by_id]
    veille_duplicates_grouped = _deduplicate_veille_items(final_items)
    _apply_date_corrections(final_items)
    _refresh_publication_date_status(final_items)
    _normalize_legacy_editorial_fields(final_items)
    _backfill_french_original_summaries(final_items)
    final_items.sort(key=lambda it: str(it.get("date_publication") or ""), reverse=True)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    index_payload = {
        "generated_at": now_iso,
        "total": len(final_items),
        "active_sources": len(active_sources),
        "fetched_in_run": total_fetched,
        "processed_in_run": total_processed,
        "added_in_run": total_added,
        "updated_in_run": total_updated,
        "veille_duplicates_grouped": veille_duplicates_grouped,
        "doi_enrichment_attempted": doi_enrichment_attempted,
        "crossref_title_lookup_attempted": title_lookup_attempted,
        "crossref_enrichment_attempted": enrichment_attempted,
        "doi_enrichment_updated": enrichment_updated,
        "items": final_items,
    }
    INDEX_FILE.write_text(_compact_json(index_payload) + "\n", encoding="utf-8")

    health_payload = {
        "updated_at": now_iso,
        "active_sources": len(active_sources),
        "total_fetched": total_fetched,
        "total_accepted": total_processed,
        "sources": health_records,
    }
    SOURCES_HEALTH_FILE.write_text(json.dumps(health_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _sync_public_index(INDEX_FILE, PUBLIC_INDEX_FILE)
    if STATISTICS_FILE.exists():
        try:
            previous_statistics = json.loads(STATISTICS_FILE.read_text(encoding="utf-8"))
            for previous in previous_statistics.get("indicators", []):
                if not isinstance(previous, dict) or not previous.get("indicator_code"):
                    continue
                code = str(previous["indicator_code"])
                if _is_superseded_legacy_bam_series(previous, statistics_series):
                    continue
                if code in statistics_series:
                    statistics_series[code] = _merge_statistics_series(
                        previous, statistics_series[code], now_iso
                    )
                else:
                    carried = _carry_forward_statistics_series(previous, now_iso)
                    if carried is not None:
                        statistics_series[code] = carried
        except (OSError, json.JSONDecodeError, AttributeError):
            pass
    statistics_series = {
        code: series for code, series in statistics_series.items()
        if _is_valid_statistics_series(series)
    }
    statistics_sources = sorted({
        str(item.get("source_name") or "")
        for item in statistics_series.values()
        if item.get("source_name")
    })
    statistics_payload = {
        "generated_at": now_iso,
        "source": "Sources officielles — " + " et ".join(statistics_sources) if statistics_sources else "Aucune source statistique disponible",
        "sources": statistics_sources,
        "indicator_count": len(statistics_series),
        "indicators": list(statistics_series.values()),
    }
    STATISTICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATISTICS_FILE.write_text(_compact_json(statistics_payload) + "\n", encoding="utf-8")
    _sync_public_index(STATISTICS_FILE, PUBLIC_STATISTICS_FILE)

    previous_regional: list[dict] = []
    if REGIONAL_STATISTICS_FILE.exists():
        try:
            previous_payload = json.loads(REGIONAL_STATISTICS_FILE.read_text(encoding="utf-8"))
            previous_regional = previous_payload.get("series", []) if isinstance(previous_payload, dict) else []
        except (OSError, json.JSONDecodeError, AttributeError):
            previous_regional = []

    for previous in previous_regional:
        if not isinstance(previous, dict):
            continue
        key = str(previous.get("series_key") or previous.get("id") or "").strip()
        if not key:
            continue
        if key in regional_statistics:
            merged = _merge_regional_statistics_series(previous, regional_statistics[key], now_iso)
            if merged is not None:
                regional_statistics[key] = merged
        else:
            carried = _carry_forward_regional_statistics_series(previous, now_iso)
            if carried is not None:
                regional_statistics[key] = carried

    regional_series = sorted(
        regional_statistics.values(),
        key=lambda item: (
            str(item.get("indicator_code") or ""),
            str(item.get("residence_scope") or ""),
            str(item.get("geography_code") or ""),
        ),
    )
    regional_payload = {
        "generated_at": now_iso,
        "source": "Sources officielles du HCP — EMO et indicateurs sociaux du Maroc, édition 2026",
        "series_count": len(regional_series),
        "series": regional_series,
    }
    REGIONAL_STATISTICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    REGIONAL_STATISTICS_FILE.write_text(
        _compact_json(regional_payload) + "\n",
        encoding="utf-8",
    )
    _sync_public_index(REGIONAL_STATISTICS_FILE, PUBLIC_REGIONAL_STATISTICS_FILE)

    promoted_hcp_count = 0
    for regional in regional_series:
        if (
            regional.get("geography_code") != "MAR"
            or regional.get("residence_scope") != "all"
        ):
            continue
        code = str(regional.get("indicator_code") or "").strip()
        raw_history = regional.get("history")
        if not code or not isinstance(raw_history, list) or not raw_history:
            continue
        history = [
            dict(point) for point in raw_history
            if isinstance(point, dict)
            and point.get("year") is not None
            and point.get("value") is not None
        ]
        if not history:
            continue
        latest = regional.get("latest") if isinstance(regional.get("latest"), dict) else history[-1]
        if latest.get("value") is None:
            continue
        numeric_history = [
            point for point in history
            if isinstance(point.get("value"), (int, float))
            and math.isfinite(float(point["value"]))
        ]
        if not numeric_history:
            continue
        latest = dict(latest)
        previous = _regional_previous_numeric_point(regional.get("previous"))
        projected = {
            "id": code,
            "indicator_code": code,
            "label_fr": regional.get("label_fr") or code,
            "label_ar": regional.get("label_ar") or regional.get("label_fr") or code,
            "description_fr": (
                f"{regional.get('label_fr') or code} — valeur nationale (ensemble), "
                "issue de l’Enquête sur la main-d’œuvre 2026 du HCP."
            ),
            "description_ar": (
                f"{regional.get('label_ar') or regional.get('label_fr') or code} — "
                "القيمة الوطنية (المجموع)، وفق بحث اليد العاملة 2026 للمندوبية السامية للتخطيط."
            ),
            "unit_fr": regional.get("unit_fr") or "%",
            "unit_ar": regional.get("unit_ar") or "%",
            "scale_divisor": 1,
            "precision": 1,
            "category": "societe_developpement_humain",
            "pole": "societe_developpement_humain",
            "frequency": regional.get("frequency") or "quarterly",
            "latest": latest,
            "previous": previous,
            "history": numeric_history,
            "source_name": regional.get("source_name") or "Haut-Commissariat au Plan — Enquête sur la main-d’œuvre",
            "source_name_ar": regional.get("source_name_ar") or "المندوبية السامية للتخطيط — بحث اليد العاملة",
            "source_url": regional.get("source_url") or "",
            "last_updated": regional.get("last_updated") or latest.get("year"),
            "last_successful_collection_at": regional.get("last_successful_collection_at") or "",
            "collection_status": regional.get("collection_status") or "carried_forward",
            "comparability_group": regional.get("comparability_group") or "HCP_EMO_2026",
            "methodology_break": bool(regional.get("methodology_break", True)),
            "methodology_note_fr": regional.get("methodology_note_fr") or "",
            "methodology_note_ar": regional.get("methodology_note_ar") or "",
        }
        statistics_series[code] = projected
        promoted_hcp_count += 1

    if promoted_hcp_count:
        statistics_sources = sorted({
            str(item.get("source_name") or "")
            for item in statistics_series.values()
            if item.get("source_name")
        })
        statistics_payload = {
            "generated_at": now_iso,
            "source": "Sources officielles — " + " et ".join(statistics_sources) if statistics_sources else "Aucune source statistique disponible",
            "sources": statistics_sources,
            "indicator_count": len(statistics_series),
            "indicators": list(statistics_series.values()),
        }
        STATISTICS_FILE.write_text(
            _compact_json(statistics_payload) + "\n",
            encoding="utf-8",
        )
        _sync_public_index(STATISTICS_FILE, PUBLIC_STATISTICS_FILE)

    return index_payload


if __name__ == "__main__":
    run()
