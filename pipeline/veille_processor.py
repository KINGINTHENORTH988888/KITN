import hashlib
import math
import re
from datetime import datetime, timezone
from difflib import SequenceMatcher
from typing import Any
from urllib.parse import urlparse

DOMAINS_7: dict[str, dict[str, Any]] = {
    "institutions_gouvernance": {
        "label_fr": "Institutions et gouvernance",
        "label_ar": "المؤسسات والحكامة",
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
            "gouvernance",
            "stratégie nationale",
            "dialogue social",
            "bulletin officiel",
            "chef du gouvernement",
            "parlement",
            "chambre des représentants",
            "chambre des conseillers",
            "secrétariat général du gouvernement",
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
            "رئيس الحكومة",
            "البرلمان",
            "الامانة العامة للحكومة",
        ],
    },
    "economie_finances_publiques": {
        "label_fr": "Économie et finances publiques",
        "label_ar": "الاقتصاد والمالية العمومية",
        "weight": 1.15,
        "fr": [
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
            "bank al-maghrib",
            "finances publiques",
            "trésor",
            "impôt",
        ],
        "ar": [
            "النمو الاقتصادي",
            "الناتج الداخلي الاجمالي",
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
            "بنك المغرب",
            "المالية العمومية",
        ],
    },
    "administration_territoriale": {
        "label_fr": "Administration territoriale et développement régional",
        "label_ar": "الإدارة الترابية والتنمية الجهوية",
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
            "aménagement du territoire",
            "wilaya",
            "préfecture",
            "province",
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
            "اعداد التراب",
            "الولاية",
            "العمالة",
        ],
    },
    "emploi_travail": {
        "label_fr": "Emploi et travail",
        "label_ar": "التشغيل والشغل",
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
            "smig",
            "anapec",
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
        ],
    },
    "interieur_securite": {
        "label_fr": "Intérieur et sécurité",
        "label_ar": "الداخلية والأمن",
        "weight": 1.15,
        "fr": [
            "ministère de l'intérieur",
            "sécurité publique",
            "protection civile",
            "administration territoriale",
            "prévention des risques",
            "gestion des crises",
            "sécurité civile",
            "services déconcentrés",
            "gestion des catastrophes",
            "sûreté nationale",
            "gendarmerie royale",
            "sécurité routière",
        ],
        "ar": [
            "وزارة الداخلية",
            "الامن العمومي",
            "الوقاية المدنية",
            "الادارة الترابية",
            "الوقاية من المخاطر",
            "تدبير الازمات",
            "الامن المدني",
            "المصالح اللاممركزة",
            "تدبير الكوارث",
            "الامن الوطني",
            "الدرك الملكي",
        ],
    },
    "relations_internationales_diplomatie": {
        "label_fr": "Relations internationales et diplomatie",
        "label_ar": "العلاقات الدولية والدبلوماسية",
        "weight": 1.05,
        "fr": [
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
            "sahara marocain",
            "conseil de sécurité",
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
            "الصحراء المغربية",
            "مجلس الامن",
        ],
    },
    "societe_developpement_humain": {
        "label_fr": "Société et développement humain",
        "label_ar": "المجتمع والتنمية البشرية",
        "weight": 1.05,
        "fr": [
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
            "indh",
            "amo",
        ],
        "ar": [
            "التعليم الوطني",
            "اصلاح التعليم",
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
    "interieur_securite": "interieur_securite",
    "securite_affaires_interieures": "interieur_securite",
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

OFFICIAL_MOROCCO_DOMAINS = (
    ".gov.ma",
    "hcp.ma",
    "bkam.ma",
    "sgg.gov.ma",
    "cg.gov.ma",
    "parlement.ma",
    "mapnews.ma",
    "cese.ma",
    "oc.gov.ma",
    "ammc.ma",
)

MOROCCO_MARKERS_FR = (
    "maroc",
    "marocaine",
    "marocain",
    "marocains",
    "rabat",
    "casablanca",
    "marrakech",
    "fès",
    "fes",
    "tanger",
    "agadir",
    "oujda",
    "laâyoune",
    "dakhla",
    "mre",
    "dirham",
    "mad",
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
    "الرباط",
    "الدار البيضاء",
    "مراكش",
    "فاس",
    "طنجة",
    "اكادير",
    "العيون",
    "الداخلة",
    "درهم",
    "بنك المغرب",
    "المندوبية السامية للتخطيط",
)

INSTITUTIONS_MAROC = [
    "Chef du Gouvernement",
    "Secrétariat général du gouvernement",
    "Ministère de l'Économie et des Finances",
    "Haut-Commissariat au Plan",
    "Bank Al-Maghrib",
    "Ministère de l'Intérieur",
    "Ministère des Affaires étrangères",
    "Conseil économique, social et environnemental",
    "Parlement",
    "Chambre des représentants",
    "Chambre des conseillers",
    "Conseil de la concurrence",
    "Office des changes",
    "AMMC",
    "رئاسة الحكومة",
    "الأمانة العامة للحكومة",
    "وزارة الاقتصاد والمالية",
    "المندوبية السامية للتخطيط",
    "بنك المغرب",
    "وزارة الداخلية",
    "وزارة الشؤون الخارجية",
    "المجلس الاقتصادي والاجتماعي والبيئي",
]

ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")
NON_WORD_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)
SPACE_RE = re.compile(r"\s+")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?؟])\s+")
FIGURES_RE = re.compile(
    r"\b\d+(?:[.,\s]\d+)*(?:\s?(?:%|milliards?|millions?|mdh|mad|dh|مليار|مليون|درهم))?\b",
    re.IGNORECASE,
)


def normalize_arabic(text: str) -> str:
    """Normalize Arabic letters/diacritics for matching without altering original display text."""
    cleaned = ARABIC_DIACRITICS_RE.sub("", text or "")
    cleaned = re.sub(r"[إأآا]", "ا", cleaned)
    cleaned = re.sub(r"[ىي]", "ي", cleaned)
    cleaned = cleaned.replace("ة", "ه")
    return cleaned


def normalize_for_matching(text: str, lang: str = "") -> str:
    cleaned = (text or "").lower().strip()
    if (lang or "").lower().startswith("ar") or re.search(r"[\u0600-\u06FF]", cleaned):
        cleaned = normalize_arabic(cleaned)
    cleaned = NON_WORD_RE.sub(" ", cleaned)
    return SPACE_RE.sub(" ", cleaned).strip()


def is_official_morocco_source(article: dict[str, Any]) -> bool:
    if bool(article.get("is_official_morocco") or article.get("officiel")):
        return True
    raw_url = str(article.get("url_publication") or article.get("url") or "").strip().lower()
    host = urlparse(raw_url).hostname or ""
    if any(host == d.lstrip(".") or host.endswith(d) for d in OFFICIAL_MOROCCO_DOMAINS):
        return True
    inst = normalize_for_matching(str(article.get("revue_ou_institution") or article.get("source_nom") or ""))
    return any(
        normalize_for_matching(name) in inst
        for name in (
            "chef du gouvernement",
            "secrétariat général du gouvernement",
            "haut-commissariat au plan",
            "bank al-maghrib",
            "ministère de l'intérieur",
            "ministère de l'économie et des finances",
            "رئاسة الحكومة",
            "المندوبية السامية للتخطيط",
            "بنك المغرب",
            "وزارة الداخلية",
        )
    )


def detect_morocco_link(full_text_norm: str, is_official_morocco: bool) -> str:
    if is_official_morocco:
        return "direct"
    has_marker = any(m in full_text_norm for m in MOROCCO_MARKERS_FR) or any(
        normalize_arabic(m) in full_text_norm for m in MOROCCO_MARKERS_AR
    )
    if has_marker:
        return "direct"
    if any(k in full_text_norm for k in ("comparaison", "international", "مقارنة", "دولي")):
        return "indirect_comparatif"
    return "aucun"


def extract_institutions(text: str, lang: str = "") -> list[str]:
    norm = normalize_for_matching(text, lang)
    found: list[str] = []
    for inst in INSTITUTIONS_MAROC:
        if normalize_for_matching(inst, lang) in norm:
            found.append(inst)
    return list(dict.fromkeys(found))


def extract_key_figures(text: str) -> list[str]:
    matches = FIGURES_RE.findall(text or "")
    cleaned = [SPACE_RE.sub(" ", m).strip() for m in matches if SPACE_RE.sub(" ", m).strip()]
    filtered = [c for c in cleaned if not re.fullmatch(r"(?:19|20)\d{2}", c)]
    return list(dict.fromkeys(filtered))[:10]


def build_structured_summary(title: str, body: str, lang: str = "") -> dict[str, Any]:
    raw_base = SPACE_RE.sub(" ", (body or title or "")).strip()
    if not raw_base:
        return {
            "resume_court": "",
            "resume_detaille": "",
            "faits_essentiels": [],
            "chiffres_cles": [],
            "institutions_concernees": [],
        }

    sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(raw_base) if len(s.strip()) > 12]
    if not sentences:
        sentences = [raw_base]

    resume_court = " ".join(sentences[:2])[:280].strip()
    resume_detaille = " ".join(sentences[:6])[:950].strip()
    faits_essentiels = sentences[:4]
    chiffres_cles = extract_key_figures(raw_base)
    institutions = extract_institutions(f"{title} {raw_base}", lang)

    return {
        "resume_court": resume_court,
        "resume_detaille": resume_detaille,
        "faits_essentiels": faits_essentiels,
        "chiffres_cles": chiffres_cles,
        "institutions_concernees": institutions,
    }


def classify_and_score(article: dict[str, Any], translator_fn=None) -> dict[str, Any]:
    now_iso = datetime.now(timezone.utc).isoformat()
    title = SPACE_RE.sub(" ", str(article.get("titre_original") or article.get("titre") or article.get("title") or "")).strip()
    body = SPACE_RE.sub(
        " ",
        str(
            article.get("texte_extrait")
            or article.get("texte")
            or article.get("resume")
            or article.get("content")
            or ""
        ),
    ).strip()
    lang = str(
        article.get("langue_originale")
        or article.get("langue")
        or article.get("lang")
        or ("ar" if re.search(r"[\u0600-\u06FF]", title + body) else "fr")
    ).lower()
    is_official = is_official_morocco_source(article)

    norm_title = normalize_for_matching(title, lang)
    norm_body = normalize_for_matching(body, lang)
    combined_norm = f"{norm_title} {norm_body}".strip()

    domain_scores: dict[str, float] = {}
    matched_keywords: list[str] = []

    for dom_id, cfg in DOMAINS_7.items():
        score = 0.0
        for kw in cfg["fr"] + cfg["ar"]:
            kw_norm = normalize_for_matching(kw, lang)
            if not kw_norm:
                continue
            in_title = kw_norm in norm_title
            in_body = kw_norm in norm_body
            if in_title or in_body:
                score += (2.0 if in_title else 1.0) * cfg["weight"]
                matched_keywords.append(kw)
        if score > 0:
            domain_scores[dom_id] = round(score, 2)

    statut_validation = str(article.get("statut_validation") or "").strip()
    if domain_scores:
        ranked = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
        primary_pole = ranked[0][0]
        secondary_poles = [d for d, _ in ranked[1:3]]
    else:
        raw_pole = str(article.get("pole") or article.get("domaine") or "").strip()
        mapped = POLE_LEGACY_MAP.get(raw_pole)
        if mapped in DOMAINS_7:
            primary_pole = mapped
            secondary_poles = []
        else:
            primary_pole = "institutions_gouvernance"
            secondary_poles = []
            statut_validation = "a_verifier"

    lien_maroc = LIEN_MAROC_MAP.get(
        str(article.get("lien_maroc") or "").strip(),
        detect_morocco_link(combined_norm, is_official),
    )

    raw_relevance = sum(domain_scores.values())
    if lien_maroc == "direct":
        raw_relevance += 2.0
    elif lien_maroc == "indirect_comparatif":
        raw_relevance += 0.5
    else:
        raw_relevance -= 1.5

    if is_official:
        raw_relevance += 1.5

    safe_score = round(max(0.0, raw_relevance if math.isfinite(raw_relevance) else 0.0), 2)

    if raw_relevance >= 4.5:
        priorite = "elevee"
    elif raw_relevance >= 2.0:
        priorite = "moyenne"
    else:
        priorite = "faible"

    confiance = (
        "elevee"
        if len(matched_keywords) >= 2 and lien_maroc != "aucun"
        else ("moyenne" if matched_keywords else "faible")
    )

    resume_fr = str(article.get("resume_fr") or "").strip()
    if not resume_fr:
        if lang.startswith("fr") and body:
            resume_fr = body[:450].strip()
        elif body and callable(translator_fn):
            translated = SPACE_RE.sub(" ", str(translator_fn(body[:800], source_lang=lang, target_lang="fr") or "")).strip()
            if translated:
                resume_fr = translated
            else:
                statut_validation = "a_verifier"
        else:
            statut_validation = "a_verifier"

    if not statut_validation:
        statut_validation = "valide" if (is_official and confiance != "faible") else "a_verifier"

    structured = build_structured_summary(title, resume_fr or body or title, lang)
    merged_keywords = list(dict.fromkeys(list(article.get("mots_cles") or []) + sorted(set(matched_keywords))))

    updated = dict(article)
    updated.update({
        "pole": primary_pole,
        "pole_label_fr": DOMAINS_7[primary_pole]["label_fr"],
        "pole_label_ar": DOMAINS_7[primary_pole]["label_ar"],
        "poles_secondaires": secondary_poles,
        "lien_maroc": lien_maroc,
        "score_pertinence": safe_score,
        "priorite_veille": priorite,
        "confiance_classification": confiance,
        "statut_validation": statut_validation,
        "mots_cles": merged_keywords,
        "mots_cles_detectes": sorted(set(matched_keywords)),
        "resume_fr": resume_fr,
        "resume_court": str(article.get("resume_court") or resume_fr or structured["resume_court"]).strip(),
        "resume_detaille": str(article.get("resume_detaille") or structured["resume_detaille"]).strip(),
        "faits_essentiels": list(article.get("faits_essentiels") or structured["faits_essentiels"]),
        "chiffres_cles": list(article.get("chiffres_cles") or structured["chiffres_cles"]),
        "institutions_concernees": list(
            article.get("institutions_concernees") or structured["institutions_concernees"]
        ),
        "date_verification_le": now_iso,
    })
    return updated


def deduplicate_articles(articles: list[dict[str, Any]], title_threshold: float = 0.86) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    seen_urls: dict[str, int] = {}

    for art in articles:
        url = str(art.get("url_publication") or art.get("url") or "").strip()
        title = str(art.get("titre_original") or art.get("titre") or art.get("title") or "").strip()
        norm_t = normalize_for_matching(title)
        sig = hashlib.sha256(norm_t.encode("utf-8")).hexdigest()[:16]

        matched_idx = None
        if url and url in seen_urls:
            matched_idx = seen_urls[url]
        elif norm_t:
            for idx, cl in enumerate(clusters):
                if cl["sig"] == sig:
                    matched_idx = idx
                    break
                ratio = SequenceMatcher(None, cl["norm_title"], norm_t).ratio()
                if ratio >= title_threshold:
                    matched_idx = idx
                    break

        source_entry = {
            "id": art.get("id"),
            "source": art.get("revue_ou_institution") or art.get("source_nom") or art.get("source"),
            "url": url,
            "date": art.get("date_publication") or art.get("date"),
        }

        if matched_idx is not None:
            cl = clusters[matched_idx]
            existing_sources = list(cl.get("sources_liees") or [])
            if not any(s.get("url") == url and s.get("source") == source_entry["source"] for s in existing_sources):
                existing_sources.append(source_entry)
            cl["sources_liees"] = existing_sources
            cl["doublons_detectes"] = max(0, len(existing_sources) - 1)
        else:
            art_copy = dict(art)
            art_copy["sig"] = sig
            art_copy["norm_title"] = norm_t
            art_copy["sources_liees"] = [source_entry]
            art_copy["doublons_detectes"] = 0
            clusters.append(art_copy)
            if url:
                seen_urls[url] = len(clusters) - 1

    return clusters
