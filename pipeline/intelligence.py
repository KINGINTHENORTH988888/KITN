"""Conservative, offline documentary enrichment for KITN Veille."""
from __future__ import annotations
import hashlib
import re
import unicodedata
from typing import Any

_SENTENCE_RE = re.compile(r"(?<=[.!?؟؛])\s+")
_NUMBER_RE = re.compile(r"(?<!\w)(?:\d{1,3}(?:[\s\u00a0\u202f.,]\d{3})+|\d+(?:[.,]\d+)?)(?:\s?(?:%|٪|DH|MAD|MMDH|MDH|km|درهم))?(?!\w)", re.IGNORECASE)
_FACT_CUES = (
    "a annoncé", "annonce", "a adopté", "adopte", "a approuvé", "approuve",
    "a signé", "signe", "a lancé", "lance", "a publié", "publie",
    "a décidé", "décide", "a enregistré", "enregistre", "a atteint", "atteint",
    "selon", "prévoit", "قرار", "أعلن", "أعلنت", "صادق", "صادقت",
    "وقع", "وقعت", "أطلق", "أطلقت", "نشر", "نشرت", "قرر", "قررت",
    "سجل", "سجلت", "بلغ", "بلغت", "حسب", "يتوقع",
)
_INSTITUTIONS = (
    ("chef_gouvernement", "Chef du Gouvernement", "رئيس الحكومة", ("chef du gouvernement", "cheffe du gouvernement", "رئيس الحكومة", "رئيسة الحكومة")),
    ("sgg", "Secrétariat général du gouvernement", "الأمانة العامة للحكومة", ("secrétariat général du gouvernement", "sgg", "الأمانة العامة للحكومة")),
    ("hcp", "Haut-Commissariat au Plan", "المندوبية السامية للتخطيط", ("haut commissariat au plan", "haut-commissariat au plan", "hcp", "المندوبية السامية للتخطيط")),
    ("bam", "Bank Al-Maghrib", "بنك المغرب", ("bank al-maghrib", "bank al maghrib", "bam", "بنك المغرب")),
    ("mef", "Ministère de l'Économie et des Finances", "وزارة الاقتصاد والمالية", ("ministère de l'économie et des finances", "ministere de l'economie et des finances", "وزارة الاقتصاد والمالية")),
    ("ministere_interieur", "Ministère de l'Intérieur", "وزارة الداخلية", ("ministère de l'intérieur", "ministere de l'interieur", "وزارة الداخلية")),
    ("ministere_affaires_etrangeres", "Ministère des Affaires étrangères", "وزارة الشؤون الخارجية", ("ministère des affaires étrangères", "ministere des affaires etrangeres", "وزارة الشؤون الخارجية")),
    ("cese", "Conseil économique, social et environnemental", "المجلس الاقتصادي والاجتماعي والبيئي", ("conseil économique, social et environnemental", "cese", "المجلس الاقتصادي والاجتماعي والبيئي")),
    ("cour_comptes", "Cour des comptes", "المجلس الأعلى للحسابات", ("cour des comptes", "المجلس الأعلى للحسابات")),
    ("chambre_representants", "Chambre des représentants", "مجلس النواب", ("chambre des représentants", "chambre des representants", "مجلس النواب")),
    ("chambre_conseillers", "Chambre des conseillers", "مجلس المستشارين", ("chambre des conseillers", "مجلس المستشارين")),
    ("conseil_concurrence", "Conseil de la concurrence", "مجلس المنافسة", ("conseil de la concurrence", "مجلس المنافسة")),
    ("office_changes", "Office des changes", "مكتب الصرف", ("office des changes", "مكتب الصرف")),
    ("ammc", "Autorité marocaine du marché des capitaux", "الهيئة المغربية لسوق الرساميل", ("autorité marocaine du marché des capitaux", "ammc", "الهيئة المغربية لسوق الرساميل")),
    ("map", "Agence Maghreb Arabe Presse", "وكالة المغرب العربي للأنباء", ("maghreb arabe presse", "map", "وكالة المغرب العربي للأنباء")),
)

def _fold(value: str) -> str:
    text = unicodedata.normalize("NFKD", value.casefold())
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ىي]", "ي", text)
    text = re.sub(r"ة", "ه", text)
    return re.sub(r"\s+", " ", text).strip()

def _sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    return [part.strip() for part in _SENTENCE_RE.split(cleaned) if part.strip()]

def _bounded_text(sentences: list[str], count: int, limit: int) -> str:
    selected = " ".join(sentences[:count]).strip()
    if len(selected) <= limit:
        return selected
    clipped = selected[:limit].rsplit(" ", 1)[0].rstrip(" ,;:")
    return (clipped or selected[:limit]).rstrip() + "…"

def _extract_institutions(text: str) -> list[dict[str, str]]:
    normalized = _fold(text)
    found = []
    for code, label_fr, label_ar, aliases in _INSTITUTIONS:
        matched = next((alias for alias in aliases if re.search(
            r"(?<!\w)" + re.escape(_fold(alias)) + r"(?!\w)", normalized
        )), None)
        if matched:
            found.append({
                "id": code, "nom_fr": label_fr, "nom_ar": label_ar,
                "mention_source": matched, "statut": "a_verifier",
            })
    return found

def build_documentary_intelligence(item: dict[str, Any]) -> dict[str, Any]:
    """Extract summaries, candidate facts, figures and institutions from existing text only."""
    original = str(item.get("resume") or "").strip()
    title = str(item.get("titre_original") or "").strip()
    language = str(item.get("langue_originale") or "").lower()[:2] or (
        "ar" if re.search(r"[\u0600-\u06ff]", title + original) else "fr"
    )
    source_hash = hashlib.sha256(original.encode("utf-8")).hexdigest() if original else ""
    provenance = {"champ_source": "resume", "langue_source": language, "methode": "extraction_locale_extractive"}
    if len(original) < 40:
        return {
            "intelligence_methode": "extractive_v1",
            "intelligence_source_sha256": source_hash,
            "intelligence_statut": "texte_insuffisant",
            "intelligence_provenance": provenance,
        }
    sentences = _sentences(original)
    if not sentences:
        return {
            "intelligence_methode": "extractive_v1",
            "intelligence_source_sha256": source_hash,
            "intelligence_statut": "texte_insuffisant",
            "intelligence_provenance": provenance,
        }

    short_summary = _bounded_text(sentences, 2, 360)
    detailed_summary = _bounded_text(sentences, 5, 1200)
    fact_sentences = [sentence for sentence in sentences if any(_fold(cue) in _fold(sentence) for cue in _FACT_CUES)][:5]
    key_facts = [{"extrait": sentence, "statut": "a_verifier", "nature": "fait_candidat"} for sentence in fact_sentences]

    key_numbers = []
    seen_numbers = set()
    for sentence in sentences:
        for match in _NUMBER_RE.finditer(sentence):
            value = match.group(0).strip()
            key = (value, sentence)
            if key in seen_numbers:
                continue
            seen_numbers.add(key)
            key_numbers.append({"valeur_extraite": value, "contexte_source": sentence[:500], "statut": "a_verifier"})
            if len(key_numbers) >= 20:
                break
        if len(key_numbers) >= 20:
            break

    verified_fr = str(item.get("resume_fr") or "").strip()
    translation_status = str(item.get("resume_traduction_statut") or "")
    if language == "fr":
        short_fr = short_summary
    elif translation_status == "verifiee" and verified_fr:
        short_fr = _bounded_text(_sentences(verified_fr), 2, 360)
    else:
        short_fr = ""

    return {
        "resume_court": short_summary,
        "resume_detaille": detailed_summary,
        "resume_court_fr": short_fr,
        "resume_court_langue": language,
        "resume_detaille_langue": language,
        "faits_cles": key_facts,
        "chiffres_cles": key_numbers,
        "institutions_mentionnees": _extract_institutions(title + " " + original),
        "intelligence_methode": "extractive_v1",
        "intelligence_source_sha256": source_hash,
        "intelligence_statut": "a_verifier",
        "intelligence_provenance": {
            **provenance,
            "resume_fr_source": "original" if language == "fr" else (
                "traduction_verifiee" if short_fr else "non_disponible"
            ),
        },
    }
