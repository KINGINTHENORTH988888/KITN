#!/usr/bin/env python3
"""Read-only audit of Veille taxonomy and relevance-score consistency.

The report re-runs the production classifier on deep copies. It never writes
search-index.json, performs collection, or calls an external translation API.
"""
from __future__ import annotations

import argparse
import copy
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pipeline.run_pipeline import _apply_veille_classification
from pipeline.intelligence import build_documentary_intelligence, link_similar_veille_publications

ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = ROOT / "data" / "index" / "search-index.json"
SOURCES_PATH = ROOT / "data" / "sources.json"


def _counts(items: list[dict[str, Any]], field: str) -> dict[str, int]:
    return dict(sorted(Counter(str(item.get(field) or "(absent)") for item in items).items()))


def audit_veille_taxonomy(
    index: dict[str, Any],
    sources: list[dict[str, Any]],
    *,
    now_iso: str,
) -> dict[str, Any]:
    """Return a deterministic diagnostic without mutating index or source data."""
    source_by_id = {
        str(source.get("id")): source
        for source in sources
        if isinstance(source, dict) and source.get("id")
    }
    originals = [
        item for item in index.get("items", [])
        if isinstance(item, dict) and item.get("espace") == "veille"
    ]
    before_items = copy.deepcopy(originals)
    intelligence_rows = [
        build_documentary_intelligence(copy.deepcopy(item))
        for item in originals
    ]
    intelligence_status_counts = _counts(intelligence_rows, "intelligence_statut")
    source_language_counts = _counts(
        [{"langue_originale": str(item.get("langue_originale") or "(absent)").lower()[:2]} for item in originals],
        "langue_originale",
    )
    similarity_items = copy.deepcopy(originals)
    for item, intelligence in zip(similarity_items, intelligence_rows):
        item.update(intelligence)
    similarity_link_count = link_similar_veille_publications(similarity_items)
    similarity_pairs = {
        tuple(sorted((str(item.get("id") or ""), str(candidate.get("id") or ""))))
        for item in similarity_items
        for candidate in (item.get("publications_similaires_auto") or [])
        if item.get("id") and candidate.get("id") and item.get("id") != candidate.get("id")
    }
    similarity_metrics = {
        "records_with_candidates": sum(bool(item.get("publications_similaires_auto")) for item in similarity_items),
        "candidate_links_total": similarity_link_count,
        "unique_candidate_pairs": len(similarity_pairs),
        "records_marked_for_review": sum(
            item.get("similarite_evenement_statut") == "candidats_a_verifier"
            for item in similarity_items
        ),
    }
    intelligence_metrics = {
        "records_with_sufficient_source_text": sum(
            row.get("intelligence_statut") == "a_verifier" for row in intelligence_rows
        ),
        "records_using_french_original_fallback": sum(
            row.get("intelligence_provenance", {}).get("champ_source") == "resume_fr"
            for row in intelligence_rows
        ),
        "records_with_insufficient_source_text": sum(
            row.get("intelligence_statut") == "texte_insuffisant" for row in intelligence_rows
        ),
        "short_summaries_generated": sum(bool(row.get("resume_court")) for row in intelligence_rows),
        "detailed_summaries_generated": sum(bool(row.get("resume_detaille")) for row in intelligence_rows),
        "records_with_candidate_facts": sum(bool(row.get("faits_cles")) for row in intelligence_rows),
        "candidate_facts_total": sum(len(row.get("faits_cles") or []) for row in intelligence_rows),
        "records_with_key_numbers": sum(bool(row.get("chiffres_cles")) for row in intelligence_rows),
        "key_numbers_total": sum(len(row.get("chiffres_cles") or []) for row in intelligence_rows),
        "records_with_institutions": sum(bool(row.get("institutions_mentionnees")) for row in intelligence_rows),
        "institution_mentions_total": sum(len(row.get("institutions_mentionnees") or []) for row in intelligence_rows),
        "unverified_translations_not_used_as_french": sum(
            str(item.get("langue_originale") or "").lower()[:2] not in ("", "fr")
            and str(item.get("resume_traduction_statut") or "") != "verifiee"
            and not row.get("resume_court_fr")
            for item, row in zip(originals, intelligence_rows)
        ),
        "status_distribution": intelligence_status_counts,
        "source_language_distribution": source_language_counts,
    }
    after_items = []
    changes = []
    for before in before_items:
        source = source_by_id.get(str(before.get("source_id") or ""), {})
        official = bool(source.get("official") or source.get("is_official_morocco"))
        audit_input = copy.deepcopy(before)
        # Rebuild classifier outputs from source evidence only. Historical tags,
        # pole, confidence, status and score must not bias this diagnostic copy.
        # Explicit editorial overrides (for example lien_maroc_override) remain.
        audit_input["mots_cles"] = []
        audit_input["pole"] = ""
        audit_input["score_pertinence"] = 0
        audit_input["confiance_classification"] = ""
        audit_input["classification_statut"] = ""
        after = _apply_veille_classification(
            audit_input, is_official=official, now_iso=now_iso
        )
        after_items.append(after)
        classifier_keywords = sorted(set(after.get("mots_cles") or []))
        changed_fields = [
            field for field in (
                "pole", "poles_secondaires", "lien_maroc",
                "score_pertinence", "priorite_veille",
                "confiance_classification", "classification_statut",
            )
            if before.get(field) != after.get(field)
        ]
        score = after.get("score_pertinence")
        weak = after.get("confiance_classification") == "faible"
        expected_priority = (
            "elevee" if isinstance(score, (int, float)) and score >= 45
            else ("moyenne" if isinstance(score, (int, float)) and score >= 20 else "faible")
        )
        score_priority_mismatch = (
            isinstance(score, (int, float))
            and after.get("priorite_veille") != expected_priority
        )
        legacy_score = before.get("score_pertinence")
        legacy_priority = str(before.get("priorite_veille") or "")
        expected_legacy_priority = (
            "elevee" if isinstance(legacy_score, (int, float)) and legacy_score >= 45
            else ("moyenne" if isinstance(legacy_score, (int, float)) and legacy_score >= 20 else "faible")
        )
        legacy_score_priority_mismatch = (
            isinstance(legacy_score, (int, float))
            and legacy_priority != expected_legacy_priority
        )
        legacy_score_gap = (
            round(float(legacy_score) - float(score), 2)
            if isinstance(legacy_score, (int, float)) and isinstance(score, (int, float))
            else 0.0
        )
        no_classifier_keyword_match = not classifier_keywords
        attention_reasons = []
        if no_classifier_keyword_match:
            attention_reasons.append("no_classifier_keyword_match")
        if weak:
            attention_reasons.append("low_confidence")
        if before.get("pole") and before.get("pole") != after.get("pole"):
            attention_reasons.append("primary_domain_changed")
        if before.get("lien_maroc") and before.get("lien_maroc") != after.get("lien_maroc"):
            attention_reasons.append("morocco_link_changed")
        if score_priority_mismatch:
            attention_reasons.append("score_priority_mismatch_after")
        if legacy_score_priority_mismatch:
            attention_reasons.append("score_priority_mismatch_before")
        if legacy_score_gap >= 5:
            attention_reasons.append("legacy_score_exceeds_recomputed")
        elif legacy_score_gap <= -5:
            attention_reasons.append("legacy_score_below_recomputed")
        if attention_reasons:
            changes.append({
                "attention_reasons": attention_reasons,
                "id": str(before.get("id") or ""),
                "title": str(before.get("titre_original") or ""),
                "source": str(before.get("source_nom") or before.get("source_id") or ""),
                "language": str(before.get("langue_originale") or ""),
                "pole_before": before.get("pole"),
                "pole_after": after.get("pole"),
                "secondary_after": after.get("poles_secondaires") or [],
                "lien_maroc_before": before.get("lien_maroc"),
                "lien_maroc_after": after.get("lien_maroc"),
                "score_before": legacy_score,
                "priority_before": legacy_priority,
                "score_priority_mismatch_before": legacy_score_priority_mismatch,
                "score_after": score,
                "legacy_score_gap": legacy_score_gap,
                "priority_after": after.get("priorite_veille"),
                "confidence_before": before.get("confiance_classification"),
                "confidence_after": after.get("confiance_classification"),
                "classifier_keywords": classifier_keywords,
                "no_classifier_keyword_match": no_classifier_keyword_match,
                "score_priority_mismatch": score_priority_mismatch,
                "changed_fields": changed_fields,
            })

    high_score_weak = [
        row for row in changes
        if isinstance(row.get("score_after"), (int, float))
        and row["score_after"] >= 40
        and row.get("confidence_after") == "faible"
    ]
    return {
        "mode": "read_only_taxonomy_audit",
        "generated_at": now_iso,
        "index_generated_at": index.get("generated_at"),
        "index_total": len(index.get("items", [])),
        "veille_total": len(originals),
        "domain_distribution_before": _counts(before_items, "pole"),
        "domain_distribution_after": _counts(after_items, "pole"),
        "confidence_distribution_before": _counts(before_items, "confiance_classification"),
        "confidence_distribution_after": _counts(after_items, "confiance_classification"),
        "classification_status_after": _counts(after_items, "classification_statut"),
        "documentary_intelligence": intelligence_metrics,
        "similarity_audit": similarity_metrics,
        "records_requiring_attention": len(changes),
        "records_without_classifier_keyword_match": sum(bool(x["no_classifier_keyword_match"]) for x in changes),
        "high_score_low_confidence": len(high_score_weak),
        "score_priority_mismatch_before": sum(bool(x["score_priority_mismatch_before"]) for x in changes),
        "score_priority_mismatch_after": sum(bool(x["score_priority_mismatch"]) for x in changes),
        "records": changes,
        "safety": {
            "index_mutated": False,
            "sources_mutated": False,
            "network_collection_performed": False,
            "external_translation_service_used": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=Path("/tmp/kitn-veille-taxonomy-audit.json"),
        help="Output report path; defaults outside the repository.",
    )
    parser.add_argument("--details", action="store_true", help="Print the review queue (public index metadata only).")
    args = parser.parse_args()
    index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    sources = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    report = audit_veille_taxonomy(
        index, sources, now_iso=datetime.now(timezone.utc).isoformat()
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    summary = {key: value for key, value in report.items() if key != "records"}
    reason_counts = Counter(
        reason for row in report["records"]
        for reason in row.get("attention_reasons", [])
    )
    summary["attention_reason_counts"] = dict(sorted(reason_counts.items()))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.details:
        print("TAXONOMY_REVIEW_QUEUE:")
        print(json.dumps(report["records"], ensure_ascii=False, indent=2))
    print(f"TAXONOMY_AUDIT_REPORT: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
