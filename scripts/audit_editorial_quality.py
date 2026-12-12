#!/usr/bin/env python3
"""Read-only editorial quality audit for the KITN documentary index.

This report does not repair, translate, reclassify, delete, or publish records.
It is intended to establish measurable priorities before any data migration.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INDEX_FILE = ROOT / "data" / "index" / "search-index.json"


def _counts(items: list[dict[str, Any]], field: str) -> dict[str, int]:
    values = Counter(str(item.get(field) or "(vide)") for item in items)
    return dict(sorted(values.items(), key=lambda pair: (-pair[1], pair[0])))


def audit_editorial_quality(index: Any, *, today: date | None = None) -> dict[str, Any]:
    """Summarize editorial gaps without changing the supplied index."""
    if not isinstance(index, dict) or not isinstance(index.get("items"), list):
        raise ValueError("index must be an object containing an items array")

    items = [item for item in index["items"] if isinstance(item, dict)]
    checked_today = today or date.today()
    scientific = [
        item for item in items
        if item.get("type_document") == "publication_scientifique"
        or item.get("espace") == "science"
    ]
    future_dates = [
        item for item in items
        if item.get("date_anomalie") is True
        or item.get("date_statut") == "date_future_a_verifier"
    ]
    missing_dates = [
        item for item in items
        if not str(item.get("date_publication") or "").strip()
    ]
    missing_doi = [
        item for item in scientific
        if not str(item.get("doi") or "").strip()
    ]
    missing_resume_fr = [
        item for item in items
        if not str(item.get("resume_fr") or "").strip()
    ]
    missing_pole = [
        item for item in items
        if not str(item.get("pole") or "").strip()
    ]
    missing_lien = [
        item for item in items
        if not str(item.get("lien_maroc") or "").strip()
    ]

    def sample(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [
            {
                "id": item.get("id"),
                "title": item.get("titre_original") or item.get("titre"),
                "date_publication": item.get("date_publication"),
                "date_statut": item.get("date_statut"),
                "source_id": item.get("source_id"),
                "doi": item.get("doi"),
                "url_publication": item.get("url_publication"),
                "pole": item.get("pole"),
                "lien_maroc": item.get("lien_maroc"),
            }
            for item in records[:20]
        ]

    return {
        "as_of": checked_today.isoformat(),
        "total_items": len(items),
        "scientific_items": len(scientific),
        "date_quality": {
            "future_or_flagged": len(future_dates),
            "missing": len(missing_dates),
            "by_status": _counts(items, "date_statut"),
            "examples": sample(future_dates),
        },
        "doi_quality": {
            "scientific_missing_doi": len(missing_doi),
            "scientific_total": len(scientific),
            "missing_doi_rate_percent": round(100 * len(missing_doi) / len(scientific), 1) if scientific else 0.0,
            "examples": sample(missing_doi),
        },
        "summary_quality": {
            "missing_resume_fr": len(missing_resume_fr),
            "translation_status": _counts(items, "resume_traduction_statut"),
        },
        "classification_quality": {
            "missing_pole": len(missing_pole),
            "missing_lien_maroc": len(missing_lien),
            "pole_distribution": _counts(items, "pole"),
            "lien_maroc_distribution": _counts(items, "lien_maroc"),
            "missing_pole_examples": sample(missing_pole),
            "missing_lien_examples": sample(missing_lien),
        },
        "note": (
            "Read-only diagnostic. Future dates are review candidates, not proven errors; "
            "missing DOI does not prove that a DOI exists. No record was modified."
        ),
    }


def main() -> int:
    try:
        index = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        report = audit_editorial_quality(index)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"EDITORIAL QUALITY AUDIT ERROR: {exc}")
        return 1

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
