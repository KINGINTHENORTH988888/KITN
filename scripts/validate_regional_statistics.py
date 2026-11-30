#!/usr/bin/env python3
"""Validate published HCP regional statistics and their public mirror."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "regional-statistics.json"
PUBLIC_FILE = ROOT / "public" / "data" / "regional-statistics.json"

REQUIRED_SERIES_FIELDS = (
    "id", "series_key", "indicator_code", "label_fr", "label_ar",
    "unit_fr", "frequency", "geography_level", "geography_code",
    "geography_name_fr", "residence_scope", "source_name", "source_url",
    "history", "latest",
)


def _is_absolute_https_url(value: Any) -> bool:
    """Reject malformed, hostless and non-HTTPS source URLs without crashing."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme == "https" and bool(parsed.hostname)
    except ValueError:
        return False


def _is_finite_number(value: Any) -> bool:
    """Return False for booleans, non-numbers, non-finite and unrepresentably large ints."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except (OverflowError, TypeError, ValueError):
        return False


def validate_regional_dataset(dataset: Any) -> list[str]:
    """Return structural/data-quality errors without changing published data."""
    errors: list[str] = []
    if not isinstance(dataset, dict):
        return ["dataset root must be an object"]

    series = dataset.get("series")
    if not isinstance(series, list):
        return ["series must be a list"]

    declared_count = dataset.get("series_count")
    if not isinstance(declared_count, int) or isinstance(declared_count, bool):
        errors.append("series_count must be an integer")
    elif declared_count != len(series):
        errors.append(f"series_count mismatch: declared {declared_count}, actual {len(series)}")

    seen_keys: set[str] = set()
    for index, item in enumerate(series):
        prefix = f"series[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue

        for field in REQUIRED_SERIES_FIELDS:
            value = item.get(field)
            if value is None or value == "":
                errors.append(f"{prefix}.{field} is missing")

        key = item.get("series_key")
        if isinstance(key, str) and key:
            if key in seen_keys:
                errors.append(f"{prefix}.series_key is duplicated: {key}")
            seen_keys.add(key)

        geography_level = item.get("geography_level")
        if not isinstance(geography_level, str) or geography_level not in {"region", "country"}:
            errors.append(f"{prefix}.geography_level must be region or country")
        source_url = item.get("source_url")
        if not _is_absolute_https_url(source_url):
            errors.append(f"{prefix}.source_url must be an absolute HTTPS URL")

        history = item.get("history")
        if not isinstance(history, list) or not history:
            errors.append(f"{prefix}.history must be a non-empty list")
            continue

        periods: list[str] = []
        for point_index, point in enumerate(history):
            point_prefix = f"{prefix}.history[{point_index}]"
            if not isinstance(point, dict):
                errors.append(f"{point_prefix} must be an object")
                continue
            period = point.get("year")
            if not isinstance(period, str) or not period.strip():
                errors.append(f"{point_prefix}.year must be a non-empty string")
            else:
                periods.append(period)
            value = point.get("value")
            if value is not None and not _is_finite_number(value):
                errors.append(f"{point_prefix}.value must be a finite number or null")
            elif value is not None and item.get("unit_fr") == "%" and not 0 <= value <= 100:
                errors.append(f"{point_prefix}.value must be between 0 and 100 for percentage units")
            quality_flag = point.get("quality_flag")
            if value is None and (
                not isinstance(quality_flag, str)
                or quality_flag not in ("not_available", "insufficient_significance")
            ):
                errors.append(
                    f"{point_prefix}.quality_flag must explain a null observation "
                    "with not_available or insufficient_significance"
                )
            elif value is not None and isinstance(quality_flag, str) and quality_flag in (
                "not_available", "insufficient_significance"
            ):
                errors.append(
                    f"{point_prefix}.quality_flag cannot mark a numeric observation as unavailable"
                )

        if len(periods) == len(history):
            if len(periods) != len(set(periods)):
                errors.append(f"{prefix}.history contains duplicate periods")
            if periods != sorted(periods):
                errors.append(f"{prefix}.history periods are not chronological")

        latest = item.get("latest")
        if not isinstance(latest, dict):
            errors.append(f"{prefix}.latest must be an observation object")
        elif latest != history[-1]:
            errors.append(f"{prefix}.latest does not match the final history observation")

        previous = item.get("previous")
        if previous is not None:
            if not isinstance(previous, dict):
                errors.append(f"{prefix}.previous must be an observation object or null")
            elif len(history) < 2 or previous != history[-2]:
                errors.append(f"{prefix}.previous does not match the penultimate observation")

    return errors


def validate_public_mirror(data_path: Path = DATA_FILE, public_path: Path = PUBLIC_FILE) -> list[str]:
    """Require byte-identical source and public JSON snapshots."""
    if not data_path.is_file():
        return [f"missing source dataset: {data_path}"]
    if not public_path.is_file():
        return [f"missing public mirror: {public_path}"]
    if data_path.read_bytes() != public_path.read_bytes():
        return ["data/regional-statistics.json differs from public/data/regional-statistics.json"]
    return []


def main() -> int:
    try:
        dataset = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"REGIONAL DATA ERROR: cannot read source dataset: {exc}")
        return 1

    errors = validate_regional_dataset(dataset) + validate_public_mirror()
    if errors:
        for error in errors:
            print("REGIONAL DATA ERROR:", error)
        return 1

    print(
        "REGIONAL DATA OK:",
        len(dataset["series"]),
        "series |",
        sum(len(item["history"]) for item in dataset["series"]),
        "observations | public mirror byte-identical",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
