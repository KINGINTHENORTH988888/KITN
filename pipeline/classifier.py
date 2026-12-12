from typing import Any, Dict, Tuple

POLE_KEYWORDS: Dict[str, Dict[str, list[str]]] = {
    "economie_finances": {
        "strong": [
            "loi de finances",
            "plf",
            "60.26",
            "budget",
            "bank al-maghrib",
            "bam",
            "hcp",
            "croissance",
            "inflation",
            "fiscalité",
            "hydrogène vert",
            "commande publique",
            "efficacité énergétique",
            "مالية",
            "الميزانية",
            "التضخم",
            "الاستثمار",
            "بنك المغرب",
            "الضرائب",
        ],
        "weak": [
            "économie",
            "économique",
            "marché",
            "entreprise",
            "export",
            "énergie",
            "eau",
            "اقتصاد",
            "اقتصادي",
            "سوق",
            "طاقة",
            "ماء",
        ],
    },
    "institutions_gouvernance": {
        "strong": [
            "conseil de sécurité",
            "résolution",
            "assemblée générale",
            "simplification administrative",
            "loi 55.19",
            "cour des comptes",
            "cese",
            "ires",
            "gouvernance",
            "sécurité",
            "défense",
            "coopération sécuritaire",
            "الأمن",
            "الحكامة",
            "القانون",
            "المجلس",
            "الدفاع",
            "الأمم المتحدة",
        ],
        "weak": [
            "ministère",
            "institution",
            "coopération",
            "partenariat",
            "وزارة",
            "مؤسسة",
            "تعاون",
            "شراكة",
        ],
    },
    "recherche_etudes": {
        "strong": [
            "doi",
            "openalex",
            "hal",
            "zenodo",
            "crossref",
            "imist",
            "étude",
            "rapport",
            "évaluation",
            "indh",
            "méthodologie",
            "دراسة",
            "تقرير",
            "بحث",
            "تقييم",
        ],
        "weak": [
            "analyse",
            "données",
            "indicateur",
            "statistique",
            "تحليل",
            "معطيات",
            "إحصائيات",
        ],
    },
    "concours_formation": {
        "strong": [
            "concours",
            "emploi-public",
            "échelle 10",
            "échelle 11",
            "administrateur",
            "candidature",
            "convocation",
            "épreuve",
            "مباراة",
            "توظيف",
            "ترشيح",
            "متصرف",
        ],
        "weak": [
            "formation",
            "recrutement",
            "poste",
            "diplôme",
            "تكوين",
            "توظيف",
            "منصب",
        ],
    },
}


def classify_item(
    title: str,
    summary: str = "",
    extra_text: str = "",
    default_pole: str = "autre_veille",
) -> Tuple[str, str, int]:
    """
    Retourne (pole, confiance, score).
    confiance : 'elevee' | 'moyenne' | 'faible'
    """
    text = f"{title} {summary} {extra_text}".lower()
    scores: Dict[str, int] = {}

    for pole, groups in POLE_KEYWORDS.items():
        score = 0
        for kw in groups["strong"]:
            if kw in text:
                score += 3
        for kw in groups["weak"]:
            if kw in text:
                score += 1
        scores[pole] = score

    best_pole, best_score = max(scores.items(), key=lambda x: x[1])

    if best_score >= 4:
        return best_pole, "elevee", best_score
    if best_score >= 2:
        return best_pole, "moyenne", best_score
    if best_score == 1:
        return best_pole, "faible", best_score

    return default_pole, "faible", 0


def apply_classification(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Adapte un dictionnaire d'entrée en gérant plusieurs noms de clés possibles.
    Modifie et retourne le dictionnaire.
    """
    title = (
        record.get("title")
        or record.get("titre")
        or ""
    )
    summary = (
        record.get("resume_fr")
        or record.get("summary")
        or record.get("description")
        or ""
    )
    extra = " ".join(
        str(record.get(k, ""))
        for k in ("source", "espace", "section", "categorie", "tags")
        if record.get(k)
    )

    pole, confidence, score = classify_item(title=str(title), summary=str(summary), extra_text=extra)

    record["pole"] = pole
    record["confiance_classification"] = confidence
    record["score_classification"] = score
    return record
