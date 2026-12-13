import hashlib
import html
import re
import unicodedata
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pipeline.config import (
    DOCUMENT_TYPES,
    MOROCCO_STRONG_SIGNALS,
    POLES,
    POLE_KEYWORDS,
    SPACES,
    SUPPORTED_LANGUAGES,
)

_TRACKING_PARAMS = {
    "error",
    "code",
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
}

_LIGATURES = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\u201c": '"',
    "\u201d": '"',
    "\u2018": "'",
    "\u2019": "'",
    "\u2013": "-",
    "\u2014": "-",
}

_INVISIBLE_CONTROL_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"
)

_EXTRA_POLE_KEYWORDS_EN: dict[str, tuple[str, ...]] = {
    "institutions_gouvernance": (
        "governance",
        "public administration",
        "public policy",
        "institutional reform",
        "administrative reform",
    ),
    "economie_finances_publiques": (
        "public finance",
        "fiscal policy",
        "economic growth",
        "gdp",
        "inflation",
        "budget",
        "public debt",
    ),
    "administration_territoriale": (
        "regionalization",
        "decentralization",
        "local governance",
        "territorial development",
    ),
    "emploi_travail": (
        "employment",
        "unemployment",
        "labor market",
        "labour market",
    ),
    "interieur_securite": (
        "public security",
        "internal security",
        "police",
        "law enforcement",
        "public order",
        "civil protection",
    ),
    "relations_internationales_diplomatie": (
        "diplomacy",
        "bilateral relations",
        "international cooperation",
        "foreign policy",
    ),
    "societe_developpement_humain": (
        "education",
        "public health",
        "social protection",
        "poverty",
        "human development",
    ),
}

_ARABIC_PUBLIC_AFFAIRS_SIGNALS: tuple[str, ...] = (
    "الداخلية",
    "الأمن الوطني",
    "الشرطة المغربية",
    "الانتخابات",
    "القدرة الشرائية",
    "الأجور",
    "الأسعار",
    "الشغل",
)

_FOREIGN_INSTITUTION_EXCLUSIONS: tuple[str, ...] = (
    "الداخلية الفرنسية",
    "باريس",
)


def clean_text(raw: str | None) -> str:
    if not raw:
        return ""
    text = html.unescape(str(raw))
    text = _INVISIBLE_CONTROL_RE.sub("", text)
    for k, v in _LIGATURES.items():
        text = text.replace(k, v)
    text = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<style\b[^>]*>.*?</style>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\s+([,.;:!?…»)\]\}])", r"\1", text)
    text = re.sub(r"([«(\[\{])\s+", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def sanitize_url(url: str | None) -> str | None:
    if not url or not isinstance(url, str):
        return None
    candidate = url.strip()
    if not candidate:
        return None
    try:
        parsed = urlsplit(candidate)
    except ValueError:
        return None
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        return None
    kept_query = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if k.lower() not in _TRACKING_PARAMS
    ]
    clean_query = urlencode(kept_query)
    return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path, clean_query, ""))


def detect_real_language(text: str, hint: str | None = None) -> str:
    sample = (text or "").strip()
    if re.search(r"[\u0600-\u06FF]", sample):
        return "ar"

    lower = f" {sample.lower()} "
    fr_hits = sum(
        1
        for tok in (
            " le ", " la ", " les ", " des ", " du ", " au ", " aux ",
            " politique ", " gouvernance ", " économie ", " maroc ", " sécurité ", " rapport "
        )
        if tok in lower
    )
    en_hits = sum(
        1
        for tok in (
            " the ", " and ", " of ", " in ", " for ", " to ", " with ",
            " policy ", " economic ", " morocco ", " security ", " analysis "
        )
        if tok in lower
    )

    if fr_hits > en_hits and fr_hits > 0:
        return "fr"
    if en_hits > fr_hits and en_hits > 0:
        return "en"

    if hint:
        h = str(hint).strip().lower()[:2]
        if h in SUPPORTED_LANGUAGES:
            return h
    return "fr"


def validate_publication_date(raw_date: str | None, reference_date: date | None = None) -> dict:
    ref = reference_date or date.today()
    if not raw_date or not str(raw_date).strip():
        return {"date_statut": "date_manquante", "date_anomalie": False}

    s = str(raw_date).strip()
    m_full = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m_full:
        y, mo, d = int(m_full.group(1)), int(m_full.group(2)), int(m_full.group(3))
        try:
            parsed_d = date(y, mo, d)
        except ValueError:
            return {"date_statut": "date_invalide", "date_anomalie": True}
        if parsed_d > ref:
            return {"date_statut": "date_future_a_verifier", "date_anomalie": True}
        return {"date_statut": "date_confirmee", "date_anomalie": False}

    m_ym = re.match(r"^(\d{4})-(\d{2})$", s)
    if m_ym:
        y, mo = int(m_ym.group(1)), int(m_ym.group(2))
        if not (1 <= mo <= 12):
            return {"date_statut": "date_invalide", "date_anomalie": True}
        ref_ym = (ref.year, ref.month)
        if (y, mo) > ref_ym:
            return {"date_statut": "date_future_a_verifier", "date_anomalie": True}
        return {"date_statut": "date_partielle", "date_anomalie": False}

    m_y = re.match(r"^(\d{4})$", s)
    if m_y:
        y = int(m_y.group(1))
        if y > ref.year:
            return {"date_statut": "date_future_a_verifier", "date_anomalie": True}
        return {"date_statut": "date_partielle", "date_anomalie": False}

    return {"date_statut": "date_invalide", "date_anomalie": True}


def _contains_phrase(text: str, phrase: str) -> bool:
    """Match a complete word or phrase, avoiding accidental hits such as MAD in 'made'."""
    normalized_text = clean_text(text).casefold()
    normalized_phrase = clean_text(phrase).casefold()
    if not normalized_text or not normalized_phrase:
        return False
    pattern = r"(?<!\w)" + r"\s+".join(re.escape(part) for part in normalized_phrase.split()) + r"(?!\w)"
    return re.search(pattern, normalized_text, flags=re.UNICODE) is not None


def _all_pole_keywords(pole: str) -> list[str]:
    base = list(POLE_KEYWORDS.get(pole) or [])
    extra = list(_EXTRA_POLE_KEYWORDS_EN.get(pole) or ())
    seen: set[str] = set()
    merged: list[str] = []
    for kw in base + extra:
        key = kw.casefold()
        if key not in seen:
            seen.add(key)
            merged.append(kw)
    return merged


def evaluate_morocco_relevance(title: str, abstract: str = "", source: dict | None = None) -> dict:
    clean_t = clean_text(title).casefold()
    clean_a = clean_text(abstract).casefold()
    combined = f"{clean_t} {clean_a}".strip()

    strong_matches = [sig for sig in MOROCCO_STRONG_SIGNALS if _contains_phrase(combined, sig)]
    title_matches = [sig for sig in MOROCCO_STRONG_SIGNALS if _contains_phrase(clean_t, sig)]

    # Official institutions may publish highly relevant national notices without
    # repeating "Maroc" in every headline. Their curated title allowlist is an
    # explicit thematic signal, not a blanket relevance bypass.
    source_config = source or {}
    configured_title_matches = []
    if source_config.get("official") is True:
        configured_title_matches = [
            clean_text(token).casefold()
            for token in (source_config.get("include_title_tokens") or [])
            if clean_text(token) and _contains_phrase(clean_t, clean_text(token))
        ]

    pole_hits = 0
    for pole in POLE_KEYWORDS:
        if pole == "recherche_scientifique":
            continue
        if any(_contains_phrase(combined, kw) for kw in _all_pole_keywords(pole)):
            pole_hits += 1

    source_id = str((source or {}).get("id") or "").lower()
    is_research_aggregator = any(
        token in source_id
        for token in ("openalex", "crossref", "hal_", "arxiv", "semantic_scholar")
    )
    is_national_source = not is_research_aggregator and (
        source_config.get("official") is True
        or any(
            k in source_id
            for k in (
                "maroc", "hcp", "bam", "bkam", "bank_al_maghrib", "finances", "tgr",
                "cour_des_comptes", "cese", "sgg", "interieur",
                "emploi_public", "prsm", "imist", "map", "hespress", "alalam", "medias24"
            )
        )
    )

    has_foreign_exclusion = any(_contains_phrase(combined, excl) for excl in _FOREIGN_INSTITUTION_EXCLUSIONS)
    arabic_public_matches = [
        sig for sig in _ARABIC_PUBLIC_AFFAIRS_SIGNALS if _contains_phrase(combined, sig)
    ]

    effective_signals = list(dict.fromkeys(strong_matches + configured_title_matches))
    if not effective_signals and not has_foreign_exclusion and arabic_public_matches and (
        "alalam" in source_id or is_national_source or pole_hits >= 1
    ):
        effective_signals = arabic_public_matches

    score = 0
    if effective_signals:
        has_title_signal = bool(title_matches) or any(
            _contains_phrase(clean_t, sig) for sig in effective_signals
        )
        score += 35 if has_title_signal else 25
        score += min(20, 10 * max(0, len(effective_signals) - 1))
    if pole_hits >= 1:
        score += min(30, 15 * pole_hits)
    if is_national_source and (effective_signals or pole_hits >= 1) and not has_foreign_exclusion:
        score += 15

    score = min(100, score)

    has_thematic_context = pole_hits >= 1 or is_national_source
    is_relevant = (
        not has_foreign_exclusion
        and score >= 40
        and len(effective_signals) >= 1
        and has_thematic_context
    )

    if (title_matches or any(_contains_phrase(clean_t, sig) for sig in effective_signals)) and pole_hits >= 1:
        lien_maroc = "direct"
    elif len(effective_signals) >= 2 and pole_hits >= 1:
        lien_maroc = "direct"
    elif is_relevant:
        lien_maroc = "indirect_comparatif"
    else:
        lien_maroc = "aucun"

    return {
        "is_relevant": is_relevant,
        "score": score,
        "lien_maroc": lien_maroc,
        "signals": effective_signals,
    }


def _canonical_pole(pole: str | None) -> str | None:
    if not pole:
        return None
    if pole in POLES:
        return pole
    if pole == "securite_affaires_interieures" and "interieur_securite" in POLES:
        return "securite_affaires_interieures"
    if pole == "interieur_securite":
        return "securite_affaires_interieures"
    return None


def resolve_space(doc_type: str, pole: str, explicit_space: str | None = None) -> str:
    allowed_spaces = set(SPACES.keys()) | {"chiffres", "statistiques", "bibliotheque"}
    if explicit_space in allowed_spaces:
        return explicit_space
    if doc_type == "ressource_pedagogique":
        return "bibliotheque"
    if doc_type == "publication_scientifique" or pole == "recherche_scientifique":
        return "science"
    if doc_type in ("statistique", "statistique_officielle"):
        return "chiffres" if "chiffres" in allowed_spaces else "statistiques"
    if doc_type in ("rapport", "rapport_institutionnel", "rapport_officiel", "document_juridique"):
        return "bibliotheque"
    return "veille"


def classify_document(
    title: str,
    abstract: str = "",
    default_doc_type: str | None = None,
    explicit_pole: str | None = None,
    explicit_space: str | None = None,
) -> dict:
    clean_t = clean_text(title)
    clean_a = clean_text(abstract)
    scores: dict[str, int] = {}

    for pole in POLE_KEYWORDS:
        pole_score = 0
        for kw in _all_pole_keywords(pole):
            in_title = _contains_phrase(clean_t, kw)
            in_abstract = _contains_phrase(clean_a, kw)
            if in_title:
                pole_score += 3
            if in_abstract:
                pole_score += 1
        if pole_score > 0:
            scores[pole] = pole_score

    canonical_explicit = _canonical_pole(explicit_pole)
    if canonical_explicit is not None:
        primary_pole = canonical_explicit
        secondary_poles = [
            p for p, _ in sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
            if _canonical_pole(p) != primary_pole
        ][:2]
        confidence = "eleve"
    elif scores:
        ordered = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        raw_top_pole, top_score = ordered[0]
        primary_pole = _canonical_pole(raw_top_pole) or raw_top_pole
        secondary_poles = [
            (_canonical_pole(p) or p) for p, s in ordered[1:] if s >= 2
        ][:2]
        if top_score >= 4:
            confidence = "eleve"
        elif top_score >= 2:
            confidence = "moyen"
        else:
            confidence = "faible"
    else:
        if default_doc_type == "publication_scientifique" and "recherche_scientifique" in POLES:
            primary_pole = "recherche_scientifique"
        elif "autre_veille" in POLES:
            primary_pole = "autre_veille"
        else:
            primary_pole = "institutions_gouvernance"
        secondary_poles = []
        confidence = "faible"

    doc_type = default_doc_type if default_doc_type in DOCUMENT_TYPES or default_doc_type in ("statistique", "rapport", "rapport_institutionnel") else "rapport_institutionnel"
    space = resolve_space(doc_type, primary_pole, explicit_space)

    return {
        "pole": primary_pole,
        "poles_secondaires": secondary_poles,
        "type_document": doc_type,
        "espace": space,
        "confiance_classification": confidence,
    }


def normalize_doi(raw_doi: str | None) -> str | None:
    """Return a canonical DOI only when the identifier passes a conservative syntax check."""
    if not raw_doi or not isinstance(raw_doi, str):
        return None
    value = clean_text(raw_doi).strip()
    value = re.sub(r"^(?:doi:\s*)", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value, flags=re.IGNORECASE)
    value = value.strip().rstrip(".,;)")
    if not re.fullmatch(r"10\.\d{4,9}/\S+", value, flags=re.IGNORECASE):
        return None
    return value.lower()


def build_stable_id(doi: str | None, url: str | None, title: str, pub_date: str | None = None) -> str:
    normalized_doi = normalize_doi(doi)
    if normalized_doi:
        digest = hashlib.sha256(f"doi:{normalized_doi}".encode("utf-8")).hexdigest()[:16]
        return f"kitn_{digest}"

    norm_title = re.sub(r"\s+", " ", clean_text(title).lower()).strip()
    norm_date = str(pub_date or "").strip()[:10]
    if norm_title:
        digest = hashlib.sha256(f"title:{norm_title}|date:{norm_date}".encode("utf-8")).hexdigest()[:16]
        return f"kitn_{digest}"

    norm_url = (sanitize_url(url) or str(url or "")).strip().lower()
    digest = hashlib.sha256(f"url:{norm_url}".encode("utf-8")).hexdigest()[:16]
    return f"kitn_{digest}"


def process_raw_item(raw: dict, source: dict, now_iso: str | None = None, bypass_relevance: bool = False) -> dict | None:
    if not isinstance(raw, dict):
        return None

    title = clean_text(raw.get("title"))
    if not title or len(title) < 4:
        return None

    abstract = clean_text(raw.get("abstract"))
    relevance = evaluate_morocco_relevance(title, abstract, source)
    if not bypass_relevance and not relevance["is_relevant"]:
        return None

    url_pub = sanitize_url(raw.get("url"))
    pdf_url = sanitize_url(raw.get("pdf_url"))
    doi_raw = clean_text(raw.get("doi")) or None
    normalized_doi = normalize_doi(doi_raw)
    doi_status = "absent" if not doi_raw else ("valide" if normalized_doi else "invalide")
    pub_date_raw = clean_text(raw.get("published_date")) or None
    date_info = validate_publication_date(pub_date_raw)

    lang_code = detect_real_language(
        f"{title} {abstract}",
        hint=raw.get("source_lang_hint") or source.get("lang_hint"),
    )

    source_space = source.get("target_space") or source.get("space")
    if str(source.get("id") or "").lower() == "hcp_maroc":
        incoming_type = raw.get("default_doc_type") or source.get("default_doc_type")
        if incoming_type != "statistique":
            source_space = None

    classification = classify_document(
        title,
        abstract,
        default_doc_type=raw.get("default_doc_type") or source.get("default_doc_type"),
        explicit_pole=raw.get("pole"),
        explicit_space=raw.get("espace") or source_space,
    )

    authors_raw = raw.get("authors")
    authors = (
        [clean_text(a) for a in authors_raw if isinstance(a, str) and clean_text(a)]
        if isinstance(authors_raw, list)
        else []
    )

    keywords_raw = raw.get("keywords")
    keywords = (
        [clean_text(k) for k in keywords_raw if isinstance(k, str) and clean_text(k)]
        if isinstance(keywords_raw, list)
        else []
    )

    has_anomaly = bool(date_info["date_anomalie"]) or classification["confiance_classification"] == "faible"
    explicit_status = raw.get("statut_validation")
    if explicit_status in ("valide", "a_verifier", "archive"):
        statut_validation = explicit_status
    elif has_anomaly or classification["espace"] == "veille" or classification["type_document"] == "article_presse":
        # Technical acceptance is not editorial approval. Newly collected press/Veille
        # records stay in review until a human explicitly validates them.
        statut_validation = "a_verifier"
    else:
        statut_validation = "valide"

    resume_fr_raw = clean_text(
        raw.get("resume_fr") or (abstract if lang_code.startswith("fr") else "")
    )
    resume_fr_is_arabic = bool(re.search(r"[\u0600-\u06FF]", resume_fr_raw))
    resume_fr_is_not_french = bool(
        resume_fr_raw
        and lang_code.startswith("en")
        and detect_real_language(resume_fr_raw, hint="en") != "fr"
    )
    resume_fr = "" if resume_fr_is_arabic or resume_fr_is_not_french else resume_fr_raw
    explicit_translation_status = raw.get("resume_traduction_statut")
    if resume_fr_is_arabic or resume_fr_is_not_french or not resume_fr:
        resume_traduction_statut = "absente"
    elif lang_code.startswith("fr"):
        resume_traduction_statut = "original_fr"
    elif explicit_translation_status == "verifiee" and lang_code.startswith("en"):
        resume_traduction_statut = "verifiee"
    else:
        resume_traduction_statut = "a_verifier"

    item_id = clean_text(raw.get("id")) or build_stable_id(normalized_doi, url_pub, title, pub_date_raw)
    stamp = now_iso or ""

    return {
        "id": item_id,
        "titre_original": title,
        "auteurs": authors,
        "revue_ou_institution": clean_text(raw.get("venue") or raw.get("source_name") or source.get("name") or source.get("id")),
        "mots_cles": keywords,
        "date_publication": pub_date_raw,
        "collecte_le": clean_text(raw.get("collecte_le")) or stamp,
        "mis_a_jour_le": stamp,
        "date_statut": date_info["date_statut"],
        "date_anomalie": date_info["date_anomalie"],
        "statut_validation": statut_validation,
        "langue_originale": lang_code,
        "source_id": str(source.get("id") or ""),
        "source_nom": clean_text(raw.get("source_name") or source.get("name") or source.get("id")),
        "type_document": classification["type_document"],
        "espace": classification["espace"],
        "pole": classification["pole"],
        "poles_secondaires": classification["poles_secondaires"],
        "confiance_classification": classification["confiance_classification"],
        "classification_statut": "a_revoir" if classification["confiance_classification"] == "faible" else "classement_etaye",
        "lien_maroc": "direct" if bypass_relevance else relevance["lien_maroc"],
        "score_pertinence": int(raw["score_pertinence"]) if isinstance(raw.get("score_pertinence"), (int, float)) else (90 if bypass_relevance else relevance["score"]),
        "url_publication": url_pub,
        "doi": normalized_doi or doi_raw,
        "doi_statut": doi_status,
        "pdf_direct": pdf_url,
        "texte_integral_disponible": bool(pdf_url or raw.get("texte_integral_disponible")),
        "resume": abstract,
        "resume_fr": resume_fr,
        "resume_traduction_statut": resume_traduction_statut,
        "analyse_strategique": clean_text(raw.get("analyse_strategique")),
        **({
            "hal_metadata": {
                key: value
                for key, value in {
                    "publication_date_calculated": clean_text(raw.get("hal_publication_date")),
                    "produced_date": clean_text(raw.get("hal_produced_date")),
                    "submitted_date": clean_text(raw.get("hal_submitted_date")),
                    "released_date": clean_text(raw.get("hal_released_date")),
                    "document_type": clean_text(raw.get("hal_doc_type")),
                    "journal_title": clean_text(raw.get("hal_journal_title")),
                }.items()
                if value
            }
        } if any(raw.get(key) for key in (
            "hal_publication_date", "hal_produced_date", "hal_submitted_date",
            "hal_released_date", "hal_doc_type", "hal_journal_title"
        )) else {}),
        "origine": clean_text(raw.get("origine")) or "automatique",
    }
