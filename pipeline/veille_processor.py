import hashlib
import re
from datetime import datetime, timezone
from difflib import SequenceMatcher
from typing import Any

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
            "gouvernance",
            "stratégie nationale",
            "dialogue social",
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
            "déficit budgétaire",
            "dette publique",
            "investissement public",
            "investissement privé",
            "fiscalité",
            "taux directeur",
            "commerce extérieur",
            "exportations",
            "importations",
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
            "postes budgétaires",
            "création d'emplois",
            "formation professionnelle",
            "statut des fonctionnaires",
            "dialogue social",
            "salaire minimum",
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
        ],
    },
    "relations_internationales_diplomatie": {
        "label_fr": "Relations internationales et diplomatie",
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
        ],
    },
    "societe_developpement_humain": {
        "label_fr": "Société et développement humain",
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

MOROCCO_MARKERS_FR = (
    "maroc", "marocaine", "marocain", "marocains", "rabat", "casablanca",
    "mre", "dirham", "mad", "hcp", "bank al-maghrib", "cg.gov.ma", "sgg.gov.ma",
)
MOROCCO_MARKERS_AR = (
    "المغرب", "المغربي", "المغربية", "المغاربة", "الرباط", "الدار البيضاء",
    "درهم", "بنك المغرب", "المندوبية السامية للتخطيط",
)

ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")
NON_WORD_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)


def normalize_arabic(text: str) -> str:
    text = ARABIC_DIACRITICS_RE.sub("", text)
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ىي]", "ي", text)
    text = text.replace("ة", "ه")
    return text


def normalize_for_matching(text: str, lang: str = "") -> str:
    cleaned = (text or "").lower().strip()
    if lang.lower().startswith("ar") or re.search(r"[\u0600-\u06FF]", cleaned):
        cleaned = normalize_arabic(cleaned)
    cleaned = NON_WORD_RE.sub(" ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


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


def classify_and_score(article: dict[str, Any], translator_fn=None) -> dict[str, Any]:
    now_iso = datetime.now(timezone.utc).isoformat()
    title = (article.get("titre") or article.get("title") or "").strip()
    body = (article.get("texte") or article.get("resume") or article.get("content") or "").strip()
    lang = (article.get("langue") or article.get("lang") or ("ar" if re.search(r"[\u0600-\u06FF]", title + body) else "fr")).lower()
    is_official = bool(article.get("is_official_morocco", False))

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

    if domain_scores:
        ranked = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
        primary_pole = ranked[0][0]
        secondary_poles = [d for d, _ in ranked[1:3]]
    else:
        raw_pole = article.get("pole", "")
        mapped = POLE_LEGACY_MAP.get(raw_pole)
        if mapped in DOMAINS_7:
            primary_pole = mapped
            secondary_poles = []
        else:
            primary_pole = "institutions_gouvernance"
            secondary_poles = []
            article["statut_validation"] = "a_verifier"

    lien_maroc = LIEN_MAROC_MAP.get(
        article.get("lien_maroc", ""),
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

    if raw_relevance >= 4.5:
        priorite = "elevee"
    elif raw_relevance >= 2.0:
        priorite = "moyenne"
    else:
        priorite = "faible"

    confiance = "elevee" if len(matched_keywords) >= 2 and lien_maroc != "aucun" else (
        "moyenne" if matched_keywords else "faible"
    )

    resume_fr = (article.get("resume_fr") or "").strip()
    if not resume_fr:
        if lang.startswith("fr") and body:
            resume_fr = body[:450].strip()
        elif body and callable(translator_fn):
            translated = (translator_fn(body[:800], source_lang=lang, target_lang="fr") or "").strip()
            if translated:
                resume_fr = translated
            else:
                article["statut_validation"] = "a_verifier"
        else:
            article["statut_validation"] = "a_verifier"

    if not article.get("statut_validation"):
        article["statut_validation"] = "valide" if (is_official and confiance != "faible") else "a_verifier"

    article.update({
        "pole": primary_pole,
        "poles_secondaires": secondary_poles,
        "lien_maroc": lien_maroc,
        "score_pertinence": round(max(0.0, raw_relevance), 2),
        "priorite_veille": priorite,
        "confiance_classification": confiance,
        "mots_cles_detectes": sorted(set(matched_keywords)),
        "resume_fr": resume_fr,
        "date_verification_le": now_iso,
    })
    return article


def deduplicate_articles(articles: list[dict[str, Any]], title_threshold: float = 0.86) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    seen_urls: dict[str, int] = {}

    for art in articles:
        url = (art.get("url") or "").strip()
        title = art.get("titre") or art.get("title") or ""
        norm_t = normalize_for_matching(title)
        sig = hashlib.sha256(norm_t.encode("utf-8")).hexdigest()[:16]

        matched_idx = None
        if url and url in seen_urls:
            matched_idx = seen_urls[url]
        else:
            for idx, cl in enumerate(clusters):
                if cl["sig"] == sig:
                    matched_idx = idx
                    break
                ratio = SequenceMatcher(None, cl["norm_title"], norm_t).ratio()
                if ratio >= title_threshold:
                    matched_idx = idx
                    break

        source_entry = {
            "source": art.get("source"),
            "url": url,
            "date": art.get("date_publication") or art.get("date"),
        }

        if matched_idx is not None:
            cl = clusters[matched_idx]
            cl["sources_liees"].append(source_entry)
            cl["doublons_detectes"] += 1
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
