#!/usr/bin/env python3
"""Read-only preview of Veille classification changes using the production classifier.

This script never writes to the search index. It copies each Veille record,
runs the same classifier used by the pipeline, and emits a reviewable JSON
report containing only before/after metadata and marker evidence.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from pipeline.run_pipeline import (
    MOROCCO_MARKERS_AR,
    MOROCCO_MARKERS_FR,
    LIEN_MAROC_MAP,
    _apply_veille_classification,
    _contains_marker_phrase,
    _detect_morocco_link,
    _normalize_arabic,
    _normalize_for_matching,
)

ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = ROOT / "data" / "index" / "search-index.json"
SOURCES_PATH = ROOT / "data" / "sources.json"


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _classify_preview(item: dict, source_by_id: dict, now_iso: str) -> dict:
    before = copy.deepcopy(item)
    source = source_by_id.get(str(item.get("source_id") or ""), {})
    is_manual = str(item.get("origine") or "").strip().lower() == "manuel"
    is_official = bool(source.get("official") or source.get("is_official_morocco"))

    title = str(item.get("titre_original") or "")
    body = str(item.get("resume") or "").strip()
    if not body:
        resume_fr = str(item.get("resume_fr") or "").strip()
        if resume_fr and not re.search(r"[\u0600-\u06FF]", resume_fr):
            body = resume_fr
    lang = str(item.get("langue_originale") or ("ar" if any("\u0600" <= c <= "\u06ff" for c in title + body) else "fr")).lower()
    combined = " ".join(
        part for part in (
            _normalize_for_matching(title, lang),
            _normalize_for_matching(body, lang),
        ) if part
    )

    matched_fr = [m for m in MOROCCO_MARKERS_FR if _contains_marker_phrase(combined, m)]
    matched_ar = [
        m for m in MOROCCO_MARKERS_AR
        if _contains_marker_phrase(combined, _normalize_arabic(m))
    ]
    override = str(item.get("lien_maroc_override") or "").strip()
    title_norm = _normalize_for_matching(title, lang)
    body_norm = _normalize_for_matching(body, lang)
    detected_link = _detect_morocco_link(title_norm, body_norm, is_official)
    if override and override in LIEN_MAROC_MAP:
        link_reason = "override_editorial"
    elif detected_link == "direct":
        link_reason = "marqueur_explicite_dans_le_titre"
    elif detected_link == "indirect_comparatif":
        link_reason = "marqueur_dans_le_corps_ou_contexte_comparatif"
    else:
        link_reason = "aucune_preuve_marocaine_explicite_dans_le_texte_collecte"

    after = copy.deepcopy(item)
    after = _apply_veille_classification(after, is_official=is_official, now_iso=now_iso)

    fields = (
        "espace", "pole", "poles_secondaires", "lien_maroc",
        "confiance_classification", "classification_statut",
        "priorite", "score_pertinence", "resume_traduction_statut",
    )
    changes = {
        field: {"before": before.get(field), "after": after.get(field)}
        for field in fields
        if before.get(field) != after.get(field)
    }
    review_reasons = []
    if "pole" in changes:
        review_reasons.append("pole_principal_modifie")
    if "poles_secondaires" in changes:
        review_reasons.append("poles_secondaires_modifies")
    if "espace" in changes:
        review_reasons.append("espace_documentaire_modifie")
    if changes.get("lien_maroc", {}).get("after") == "aucun":
        review_reasons.append("lien_maroc_reduit_a_aucun")
    confidence_rank = {"faible": 0, "moyen": 1, "eleve": 2}
    confidence_change = changes.get("confiance_classification", {})
    if (
        confidence_change
        and confidence_rank.get(str(confidence_change.get("after")), -1)
        < confidence_rank.get(str(confidence_change.get("before")), -1)
    ):
        review_reasons.append("confiance_reduite")
    status_change = changes.get("classification_statut", {})
    if status_change.get("before") == "classement_etaye" and status_change.get("after") == "a_revoir":
        review_reasons.append("classement_precedemment_etaye_a_revoir")
    if not (matched_fr or matched_ar or is_official or override):
        review_reasons.append("aucune_preuve_marocaine_explicite_dans_le_texte_collecte")

    return {
        "id": str(item.get("id") or ""),
        "title": title,
        "source_id": str(item.get("source_id") or ""),
        "official_source_or_manual": bool(is_official or is_manual),
        "lien_maroc_reason": link_reason,
        "matched_morocco_markers_fr": matched_fr,
        "matched_morocco_markers_ar": matched_ar,
        "changes": changes,
        "review_recommended": bool(changes),
        "review_required": bool(review_reasons),
        "review_reasons": review_reasons,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/tmp/kitn-veille-classification-preview.json"),
        help="Output JSON path (default: outside the repository in /tmp).",
    )
    args = parser.parse_args()

    index = _load_json(INDEX_PATH)
    sources = _load_json(SOURCES_PATH)
    if not isinstance(index, dict) or not isinstance(index.get("items"), list):
        raise SystemExit("Invalid search index: expected an object with an items array.")
    if not isinstance(sources, list):
        raise SystemExit("Invalid source configuration: expected an array.")

    source_by_id = {
        str(source.get("id")): source
        for source in sources
        if isinstance(source, dict) and source.get("id")
    }
    veille = [
        item for item in index["items"]
        if isinstance(item, dict) and item.get("espace") == "veille"
    ]
    now_iso = datetime.now(timezone.utc).isoformat()
    records = [_classify_preview(item, source_by_id, now_iso) for item in veille]

    old_links = Counter(str(x.get("lien_maroc") or "(absent)") for x in veille)
    transitions = Counter()
    for record, original in zip(records, veille):
        before = str(original.get("lien_maroc") or "(absent)")
        after = str(record["changes"].get("lien_maroc", {}).get("after", before) or "(absent)")
        transitions[f"{before} -> {after}"] += 1

    report = {
        "mode": "read_only_preview",
        "generated_at": now_iso,
        "index_total": len(index["items"]),
        "veille_total": len(veille),
        "identifiers_unique": len({str(x.get("id") or "") for x in veille}) == len(veille),
        "old_lien_maroc_counts": dict(old_links),
        "lien_maroc_transitions": dict(transitions),
        "records_with_any_classification_change": sum(bool(x["changes"]) for x in records),
        "records_recommended_for_review": sum(bool(x["review_recommended"]) for x in records),
        "records_requiring_human_review": sum(bool(x["review_required"]) for x in records),
        "records": records,
        "safety": {
            "index_written": False,
            "network_collection_performed": False,
            "external_translation_service_used": False,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "records"}, ensure_ascii=False, indent=2))
    print(f"PREVIEW_REPORT: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
