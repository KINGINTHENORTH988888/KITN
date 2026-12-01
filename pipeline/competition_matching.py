"""Profile-aware qualification of Moroccan public-service recruitment notices.

The matcher is deliberately conservative: it ranks notices, it never certifies
legal eligibility. Missing essential diploma/speciality data goes to review.
"""
from __future__ import annotations

import re
import unicodedata


PROFILE = {
    "degrees": ("master", "licence", "ماستر", "الماستر", "الإجازة", "اجازة"),
    "specialities": (
        "gestion", "marketing", "management", "commerce",
        "sciences de gestion", "administration des entreprises",
        "administration d entreprise", "gestion des entreprises",
        "التسيير", "التدبير", "التسويق", "التجارة", "علوم التسيير",
        "علوم التدبير", "إدارة المقاولات", "تسيير المقاولات",
    ),
}
REVIEW_SPECIALITIES = ("economie", "sciences economiques", "gestion publique", "متصرفين", "متصرفون")

ADMIN_GRADE_TOKENS = (
    "administrateur 2e grade", "administrateur deuxième grade",
    "administrateur de 2eme grade", "administrateur 2ème grade",
    "متصرف من الدرجة الثانية", "متصرف الدرجة الثانية",
    "متصرف من الدرجة 2", "متصرف الدرجة 2",
)
ADMIN_FIRST_GRADE_TOKENS = (
    "administrateur 1er grade", "administrateur 1ere grade",
    "administrateur de 1er grade", "administrateur du 1er grade",
    "administrateur premier grade", "administrateur de premier grade",
    "administrateur du premier grade",
    "متصرف من الدرجة الأولى", "متصرف الدرجة الأولى",
    "متصرف من الدرجة الاولى", "متصرف الدرجة الاولى",
)

IRAT_TOKENS = ("institut royal de l'administration territoriale", "irat", "المعهد الملكي للإدارة الترابية", "المعهد الملكي للادارة الترابية")
DGSN_TOKENS = ("direction generale de la surete nationale", "dgsn", "المديرية العامة للأمن الوطني", "المديرية العامة للامن الوطني")
GENERIC_ADMIN_TOKENS = ("administrateur", "administration", "cadre administratif", "متصرف", "إدارة")


def _norm(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or "").casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي"}))
    text = text.replace("ـ", "")
    text = re.sub(r"[^a-z0-9\u0600-\u06FF]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _has_meaningful_value(value: object) -> bool:
    normalized = _norm(value)
    missing_values = {
        "n a", "na", "nd", "nc", "non renseigne", "non precise",
        "non communique", "non disponible", "a confirmer", "a definir",
        "inconnu", "inconnue", "غير محدد", "غير متوفر", "غير مذكور",
        "غير معروف", "لم يحدد",
    }
    return bool(normalized) and normalized not in missing_values


def _contains(text: str, tokens: tuple[str, ...]) -> list[str]:
    return [token for token in tokens if _norm(token) and re.search(r"(?<![a-z0-9\u0600-\u06FF])" + re.escape(_norm(token)) + r"(?![a-z0-9\u0600-\u06FF])", text)]


def classify_competition_notice(notice: dict) -> dict:
    """Return a transparent match class and reasons for an official notice."""
    title = _norm(notice.get("title"))
    grade = _norm(notice.get("grade"))
    administration = _norm(notice.get("administration"))
    diploma = _norm(notice.get("diploma"))
    specialty = _norm(notice.get("specialty"))
    combined = " ".join((title, grade, administration))

    categories = []
    has_admin_second_grade = bool(_contains(combined, tuple(_norm(x) for x in ADMIN_GRADE_TOKENS)))
    has_admin_first_grade = bool(_contains(combined, tuple(_norm(x) for x in ADMIN_FIRST_GRADE_TOKENS)))
    # Parse explicit scales in French and Arabic, including Arabic-Indic digits.
    # Conflicting scale metadata must never be guessed as scale 11.
    scale_matches = re.findall(
        r"(?:\bechelle\b|السلم|سلم)\s*([0-9٠-٩۰-۹]+)", combined
    )
    digit_translation = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
    explicit_scales = {int(value.translate(digit_translation)) for value in scale_matches}
    has_scale_11 = explicit_scales == {11}
    explicit_scale_conflict = len(explicit_scales) > 1
    second_grade_is_target_scale = (
        has_admin_second_grade
        and not explicit_scale_conflict
        and (not explicit_scales or explicit_scales == {11})
    )
    has_administrator_role = (
        "administrateur" in combined
        or bool(_contains(combined, ("متصرف", "المتصرف")))
    )
    if not has_admin_first_grade and (
        second_grade_is_target_scale
        or (has_scale_11 and has_administrator_role and not explicit_scale_conflict)
    ):
        categories.append("administrateur_echelle_11")
    if _contains(combined, tuple(_norm(x) for x in IRAT_TOKENS)):
        categories.append("irat")
    has_commissaire = "commissaire" in combined or bool(_contains(combined, ("عميد شرطة", "محافظ شرطة")))
    has_dgsn = bool(_contains(combined, tuple(_norm(x) for x in DGSN_TOKENS)))
    if has_commissaire and has_dgsn:
        categories.append("commissaire_dgsn")
    if not categories and _contains(combined, tuple(_norm(x) for x in GENERIC_ADMIN_TOKENS)):
        categories.append("administrateur_autre")

    degree_present = bool(_contains(diploma, tuple(_norm(x) for x in PROFILE["degrees"] + ("bac 5", "bac 3"))))
    # Match the explicit specialty field only: a keyword in generic conditions
    # must never be mistaken for the candidate's required academic speciality.
    specialty_hits = _contains(specialty, tuple(_norm(x) for x in PROFILE["specialities"]))
    review_specialty_hits = _contains(specialty, tuple(_norm(x) for x in REVIEW_SPECIALITIES))
    profile_match = bool(specialty_hits)
    diploma_missing = not _has_meaningful_value(notice.get("diploma"))
    specialty_missing = not _has_meaningful_value(notice.get("specialty"))
    grade_missing = not _has_meaningful_value(notice.get("grade"))
    administration_missing = not _has_meaningful_value(notice.get("administration"))
    reasons = []
    if categories:
        reasons.append("Catégorie ciblée : " + ", ".join(categories))
    if not degree_present and not diploma_missing:
        reasons.append("Niveau de diplôme extrait non confirmé comme compatible avec le profil")
    if diploma_missing or specialty_missing:
        reasons.append("Diplôme et/ou spécialité non renseignés ou non extraits")
    elif profile_match:
        reasons.append("Spécialité compatible détectée : " + ", ".join(specialty_hits))
    elif review_specialty_hits:
        reasons.append("Spécialité proche à confirmer : " + ", ".join(review_specialty_hits))
    else:
        reasons.append("Aucune spécialité compatible confirmée dans le champ de spécialité officiel")

    priority_categories = {"administrateur_echelle_11", "irat", "commissaire_dgsn"}
    # Missing evidence is not evidence of ineligibility. Route every notice with
    # incomplete essential fields to manual review before evaluating profile fit.
    essential_metadata_missing = (
        grade_missing
        or administration_missing
        or diploma_missing
        or specialty_missing
    )
    if essential_metadata_missing:
        status = "a_verifier"
        score = 45
        reasons.append("Une ou plusieurs informations essentielles (grade, administration, diplôme, spécialité) sont absentes ou non extraites")
    elif not priority_categories.intersection(categories):
        status = "hors_profil"
        score = 0
        if categories:
            reasons.append("Concours administratif générique hors des catégories prioritaires")
    elif not degree_present:
        status = "hors_profil"
        score = 20
    elif profile_match:
        status = "correspondance_forte"
        score = 90 if "administrateur_echelle_11" in categories else 80
    elif review_specialty_hits:
        status = "a_verifier"
        score = 45
    else:
        status = "hors_profil"
        score = 20

    return {
        "status": status,
        "score": score,
        "categories": categories,
        "reasons": reasons,
        "profile": "master_msmce_licence_gestion",
        "eligibility_certified": False,
    }
