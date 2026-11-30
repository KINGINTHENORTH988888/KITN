#!/usr/bin/env python3
"""Read-only semantic audit for the national KITN indicator snapshot.

This report deliberately separates measurable quality gaps from review
candidates. It never edits, drops, rescales, or imputes published values.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import unicodedata
from datetime import date
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "statistics.json"


def _normalise_label(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    ascii_text = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", ascii_text).strip()


def _quantile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def _is_finite_number(value: Any) -> bool:
    """Accept finite JSON numbers only; booleans and infinities are not data values."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except (OverflowError, TypeError, ValueError):
        return False


def _period_kind(value: Any) -> str:
    """Classify a period only when its calendar components are valid."""
    period = str(value if value is not None else "").strip()
    if re.fullmatch(r"\d{4}", period):
        return "annual" if 1 <= int(period) <= 9999 else "other"
    school_year = re.fullmatch(r"(\d{4})/(\d{2})", period)
    if school_year:
        start_year, end_year = map(int, school_year.groups())
        return "school_year" if 1 <= start_year < 9999 and end_year == (start_year + 1) % 100 else "other"
    quarter = re.fullmatch(r"(\d{4})-[TQ]([1-4])", period, re.IGNORECASE)
    if quarter:
        return "quarterly" if 1 <= int(quarter.group(1)) <= 9999 else "other"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", period):
        try:
            date.fromisoformat(period)
            return "daily"
        except ValueError:
            return "other"
    month = re.fullmatch(r"(\d{4})-(\d{2})", period)
    if month:
        year, month_number = map(int, month.groups())
        return "monthly" if 1 <= year <= 9999 and 1 <= month_number <= 12 else "other"
    return "other"


def audit_statistics_semantics(dataset: Any, *, max_candidates: int = 100) -> dict[str, Any]:
    """Return a deterministic, read-only profile of coverage and review risks."""
    if not isinstance(dataset, dict) or not isinstance(dataset.get("indicators"), list):
        raise ValueError("dataset must be an object containing an indicators list")
    if isinstance(max_candidates, bool) or not isinstance(max_candidates, int) or max_candidates < 1:
        raise ValueError("max_candidates must be a positive integer")

    indicators = dataset["indicators"]
    field_names = (
        "description_fr", "description_ar", "methodology_note_fr",
        "methodology_note_ar", "frequency", "reference_period",
        "last_updated", "source_name", "source_url", "unit_fr",
    )
    missing = {
        field: sum(
            not isinstance(item, dict)
            or item.get(field) is None
            or item.get(field) == ""
            for item in indicators
        )
        for field in field_names
    }

    by_label: dict[str, list[dict[str, Any]]] = defaultdict(list)
    poles: Counter[str] = Counter()
    sources: Counter[str] = Counter()
    units: Counter[str] = Counter()
    domains: Counter[str] = Counter()
    period_kinds: Counter[str] = Counter()
    numeric_points = 0
    null_points = 0
    invalid_value_points = 0
    invalid_history_rows = 0
    invalid_period_points = 0
    zero_points = 0
    negative_points = 0
    outlier_candidates: list[dict[str, Any]] = []
    series_without_numeric_values = 0

    for item in indicators:
        if not isinstance(item, dict):
            continue
        label = _normalise_label(item.get("label_fr"))
        if label:
            by_label[label].append(item)
        poles[str(item.get("pole") or "(missing)")] += 1
        sources[str(item.get("source_name") or "(missing)")] += 1
        units[str(item.get("unit_fr") or "(missing)")] += 1
        source_url = item.get("source_url")
        try:
            domain = urlparse(source_url).hostname if isinstance(source_url, str) else None
        except ValueError:
            domain = None
        domains[str(domain or "(invalid_or_missing)")] += 1

        history = item.get("history") if isinstance(item.get("history"), list) else []
        values: list[float] = []
        for point in history:
            if not isinstance(point, dict):
                invalid_history_rows += 1
                continue
            period_kind = _period_kind(point.get("year"))
            period_kinds[period_kind] += 1
            if period_kind == "other":
                invalid_period_points += 1
            value = point.get("value")
            if value is None:
                null_points += 1
            elif not _is_finite_number(value):
                invalid_value_points += 1
                continue
            else:
                numeric_points += 1
                values.append(float(value))
                if value == 0:
                    zero_points += 1
                if value < 0:
                    negative_points += 1

        if not values:
            series_without_numeric_values += 1
            continue
        # Tukey's 3-IQR fence is a conservative review signal, not a validity
        # rule. It is intentionally not applied to short histories.
        if len(values) >= 8:
            q1 = _quantile(values, 0.25)
            q3 = _quantile(values, 0.75)
            iqr = q3 - q1
            if iqr > 0:
                low, high = q1 - 3 * iqr, q3 + 3 * iqr
                flagged = [
                    {"year": point.get("year"), "value": point.get("value")}
                    for point in history
                    if isinstance(point, dict)
                    and _is_finite_number(point.get("value"))
                    and (point["value"] < low or point["value"] > high)
                ]
                if flagged:
                    outlier_candidates.append({
                        "indicator_code": item.get("indicator_code") or item.get("id"),
                        "label_fr": item.get("label_fr"),
                        "unit_fr": item.get("unit_fr"),
                        "method": "3xIQR",
                        "candidate_count": len(flagged),
                        "candidates": flagged[:10],
                        "action": "manual_review_only",
                    })

    duplicate_groups = [
        {
            "normalised_label": label,
            "count": len(items),
            "series": [
                {
                    "indicator_code": item.get("indicator_code") or item.get("id"),
                    "label_fr": item.get("label_fr"),
                    "unit_fr": item.get("unit_fr"),
                    "source_name": item.get("source_name"),
                }
                for item in items
            ],
            "action": "manual_semantic_review_only",
        }
        for label, items in by_label.items()
        if len(items) > 1
    ]
    duplicate_groups.sort(key=lambda row: (-row["count"], row["normalised_label"]))
    outlier_candidates.sort(key=lambda row: (-row["candidate_count"], str(row["indicator_code"])))

    return {
        "generated_at": dataset.get("generated_at"),
        "indicator_count_declared": dataset.get("indicator_count"),
        "indicator_count_actual": len(indicators),
        "observation_count_numeric": numeric_points,
        "coverage_gaps": missing,
        "distributions": {
            "poles": dict(sorted(poles.items())),
            "sources": dict(sorted(sources.items())),
            "units": dict(sorted(units.items())),
            "source_domains": dict(sorted(domains.items())),
            "period_kinds": dict(sorted(period_kinds.items())),
        },
        "observations": {
            "numeric": numeric_points,
            "null": null_points,
            "invalid_value": invalid_value_points,
            "invalid_history_rows": invalid_history_rows,
            "invalid_period": invalid_period_points,
            "zero": zero_points,
            "negative": negative_points,
            "series_without_numeric_values": series_without_numeric_values,
        },
        "duplicate_label_review": {
            "group_count": len(duplicate_groups),
            "series_count": sum(row["count"] for row in duplicate_groups),
            "groups": duplicate_groups[:max_candidates],
            "truncated": len(duplicate_groups) > max_candidates,
            "note": "Identical labels are not proof of duplicate indicators; context, scope, source and unit must be compared.",
        },
        "outlier_review": {
            "series_with_candidates": len(outlier_candidates),
            "candidate_observation_count": sum(row["candidate_count"] for row in outlier_candidates),
            "series": outlier_candidates[:max_candidates],
            "truncated": len(outlier_candidates) > max_candidates,
            "note": "3-IQR flags are review candidates only; no observation is removed or corrected.",
        },
        "safety": {
            "data_mutated": False,
            "automatic_deduplication": False,
            "automatic_outlier_removal": False,
            "automatic_imputation": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit sémantique en lecture seule des indicateurs nationaux KITN.")
    parser.add_argument("--max-candidates", type=int, default=100)
    parser.add_argument("--json", action="store_true", help="Écrit le rapport JSON complet sur stdout.")
    args = parser.parse_args()
    try:
        dataset = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        report = audit_statistics_semantics(dataset, max_candidates=args.max_candidates)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"STATISTICS SEMANTIC AUDIT ERROR: {exc}")
        return 1
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print("STATISTICS SEMANTIC AUDIT")
        print("Indicators:", report["indicator_count_actual"])
        print("Numeric observations:", report["observations"]["numeric"])
        print("Coverage gaps:", json.dumps(report["coverage_gaps"], ensure_ascii=False, sort_keys=True))
        print("Sources:", json.dumps(report["distributions"]["sources"], ensure_ascii=False, sort_keys=True))
        print("Units:", json.dumps(report["distributions"]["units"], ensure_ascii=False, sort_keys=True))
        print("Duplicate-label groups (manual review):", report["duplicate_label_review"]["group_count"])
        print("Outlier series (manual review):", report["outlier_review"]["series_with_candidates"])
        print("Outlier observations (manual review):", report["outlier_review"]["candidate_observation_count"])
        print("Read-only: no values changed, deduplicated, removed or imputed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
