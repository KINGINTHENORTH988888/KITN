#!/usr/bin/env python3
"""Validate the national KITN statistics snapshot and its public mirror."""
from __future__ import annotations

import json
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "statistics.json"
PUBLIC_FILE = ROOT / "public" / "data" / "statistics.json"
REQUIRED_INDICATOR_FIELDS = (
    "id", "indicator_code", "label_fr", "label_ar", "unit_fr",
    "category", "pole", "source_name", "source_url", "history", "latest",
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


def _period_sort_key(period: str) -> tuple[str, int, int, int] | None:
    """Parse supported period labels into chronological keys.

    Unknown formats deliberately return None so legacy labels keep the
    validator's previous lexical-order behavior instead of being guessed.
    """
    value = period.strip()
    match = re.fullmatch(r"(\d{4})", value)
    if match:
        return ("year", int(match.group(1)), 0, 0)
    match = re.fullmatch(r"(\d{4})-(?:T|Q)([1-4])", value, re.IGNORECASE)
    if match:
        return ("quarter", int(match.group(1)), int(match.group(2)), 0)
    match = re.fullmatch(r"(\d{4})-M(\d{1,2})", value, re.IGNORECASE)
    if match:
        month = int(match.group(2))
        return ("month", int(match.group(1)), month, 0) if 1 <= month <= 12 else None
    match = re.fullmatch(r"(\d{4})-(\d{1,2})", value)
    if match:
        month = int(match.group(2))
        return ("month", int(match.group(1)), month, 0) if 1 <= month <= 12 else None
    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", value)
    if match:
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            return None
        return ("day", parsed.year, parsed.month, parsed.day)
    match = re.fullmatch(r"(\d{4})/(\d{4})", value)
    if match and int(match.group(2)) == int(match.group(1)) + 1:
        return ("school_year", int(match.group(1)), 0, 0)
    return None


def validate_statistics_dataset(dataset: Any) -> list[str]:
    """Return structural and historical-consistency errors without mutating data."""
    errors: list[str] = []
    if not isinstance(dataset, dict):
        return ["dataset root must be an object"]

    indicators = dataset.get("indicators")
    if not isinstance(indicators, list):
        return ["indicators must be a list"]

    declared_count = dataset.get("indicator_count")
    if not isinstance(declared_count, int) or isinstance(declared_count, bool):
        errors.append("indicator_count must be an integer")
    elif declared_count != len(indicators):
        errors.append(
            f"indicator_count mismatch: declared {declared_count}, actual {len(indicators)}"
        )

    generated_at = dataset.get("generated_at")
    if not isinstance(generated_at, str) or not generated_at.strip():
        errors.append("generated_at is missing")
    else:
        try:
            raw_generated_at = generated_at.strip()
            if not re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",
                raw_generated_at,
            ):
                raise ValueError("timestamp syntax is invalid")
            parsed_generated_at = datetime.fromisoformat(
                raw_generated_at.replace("Z", "+00:00")
            )
            if parsed_generated_at.tzinfo is None or parsed_generated_at.utcoffset() is None:
                raise ValueError("timezone is required")
            offset = parsed_generated_at.utcoffset()
            if offset.total_seconds() < -14 * 3600 or offset.total_seconds() > 14 * 3600:
                raise ValueError("timezone offset exceeds 14 hours")
        except (ValueError, OverflowError):
            errors.append(
                "generated_at must be a valid ISO-8601 date-time with an explicit timezone"
            )

    sources = dataset.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty list")
    elif any(not isinstance(source, str) or not source.strip() for source in sources):
        errors.append("sources entries must be non-empty strings")

    seen_ids: set[str] = set()
    seen_codes: set[str] = set()
    for index, item in enumerate(indicators):
        prefix = f"indicators[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue

        for field in REQUIRED_INDICATOR_FIELDS:
            value = item.get(field)
            if value is None or value == "":
                errors.append(f"{prefix}.{field} is missing")

        for field, seen in (("id", seen_ids), ("indicator_code", seen_codes)):
            value = item.get(field)
            if isinstance(value, str) and value:
                if value in seen:
                    errors.append(f"{prefix}.{field} is duplicated: {value}")
                seen.add(value)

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
            if isinstance(period, bool) or not isinstance(period, (str, int)):
                errors.append(f"{point_prefix}.year must be a string or integer period")
            elif not str(period).strip():
                errors.append(f"{point_prefix}.year must not be empty")
            else:
                periods.append(str(period))
            value = point.get("value")
            if value is not None and not _is_finite_number(value):
                errors.append(f"{point_prefix}.value must be a finite number or null")

        if len(periods) == len(history):
            if len(periods) != len(set(periods)):
                errors.append(f"{prefix}.history contains duplicate periods")
            parsed_periods = [_period_sort_key(period) for period in periods]
            if all(key is not None for key in parsed_periods) and len(
                {key[0] for key in parsed_periods if key is not None}
            ) == 1:
                chronological = parsed_periods == sorted(parsed_periods)
            else:
                # Preserve compatibility for mixed/legacy period labels.
                chronological = periods == sorted(periods)
            if not chronological:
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


def validate_public_mirror(
    data_path: Path = DATA_FILE, public_path: Path = PUBLIC_FILE
) -> list[str]:
    """Require byte-identical source and public JSON snapshots."""
    if not data_path.is_file():
        return [f"missing source dataset: {data_path}"]
    if not public_path.is_file():
        return [f"missing public mirror: {public_path}"]
    if data_path.read_bytes() != public_path.read_bytes():
        return ["data/statistics.json differs from public/data/statistics.json"]
    return []


def main() -> int:
    try:
        dataset = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"STATISTICS DATA ERROR: cannot read source dataset: {exc}")
        return 1

    errors = validate_statistics_dataset(dataset) + validate_public_mirror()
    if errors:
        for error in errors:
            print("STATISTICS DATA ERROR:", error)
        return 1

    observations = sum(len(item["history"]) for item in dataset["indicators"])
    print(
        "STATISTICS DATA OK:",
        len(dataset["indicators"]),
        "indicators |",
        observations,
        "observations | public mirror byte-identical",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
