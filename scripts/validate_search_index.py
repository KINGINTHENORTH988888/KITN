#!/usr/bin/env python3
"""Validate the KITN publication search index and its public mirror."""
from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "index" / "search-index.json"
PUBLIC_FILE = ROOT / "public" / "data" / "index" / "search-index.json"
CONFIDENCE_LEVELS = {"faible", "moyen", "eleve"}


def _publication_date(value: Any) -> date | None:
    """Parse only supported precision levels; never silently truncate malformed dates."""
    if not isinstance(value, str) or not value.strip():
        return None
    raw = value.strip()
    try:
        if len(raw) == 4 and raw.isdigit():
            return date(int(raw), 1, 1)
        if len(raw) == 7:
            return date.fromisoformat(raw + "-01")
        if len(raw) == 10:
            return date.fromisoformat(raw)
        # Full timestamps must include seconds and an explicit UTC designator/offset.
        if not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",
            raw,
        ):
            return None
        normalized = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
        parsed = datetime.fromisoformat(normalized)
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None
        offset = parsed.utcoffset()
        if offset.total_seconds() < -14 * 3600 or offset.total_seconds() > 14 * 3600:
            return None
        if abs(offset.total_seconds()) == 14 * 3600 and offset.total_seconds() % 3600:
            return None
        return parsed.date()
    except (ValueError, OverflowError):
        return None


def _is_absolute_http_url(value: Any) -> bool:
    """Parse untrusted URL data without allowing malformed values to crash validation."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except ValueError:
        return False


def validate_search_index(index: Any, *, today: date | None = None) -> list[str]:
    """Return index integrity errors; future dates must remain visibly flagged."""
    errors: list[str] = []
    if not isinstance(index, dict):
        return ["search index root must be an object"]
    items = index.get("items")
    if not isinstance(items, list):
        return ["items must be a list"]

    declared_total = index.get("total")
    if not isinstance(declared_total, int) or isinstance(declared_total, bool):
        errors.append("total must be an integer")
    elif declared_total != len(items):
        errors.append(f"total mismatch: declared {declared_total}, actual {len(items)}")

    checked_today = today or date.today()
    seen_ids: set[str] = set()
    seen_dois: set[str] = set()
    seen_urls: set[str] = set()

    for number, item in enumerate(items):
        prefix = f"items[{number}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue

        for field in ("id", "titre_original", "source_id", "source_nom", "pole"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")

        for field, seen in (("id", seen_ids), ("doi", seen_dois), ("url_publication", seen_urls)):
            value = item.get(field)
            if isinstance(value, str) and value.strip():
                normalized = value.strip().casefold()
                if normalized in seen:
                    errors.append(f"{prefix}.{field} is duplicated: {value}")
                seen.add(normalized)

        if item.get("source_id") != "manual_studio":
            if not _is_absolute_http_url(item.get("url_publication")):
                errors.append(f"{prefix}.url_publication must be an absolute HTTP(S) URL")

        confidence = item.get("confiance_classification")
        if not isinstance(confidence, str) or confidence not in CONFIDENCE_LEVELS:
            errors.append(f"{prefix}.confiance_classification is invalid")

        classification_status = item.get("classification_statut")
        if not isinstance(classification_status, str) or classification_status not in {"a_revoir", "classement_etaye"}:
            errors.append(f"{prefix}.classification_statut is invalid")
        elif isinstance(confidence, str) and confidence in CONFIDENCE_LEVELS:
            expected_status = "a_revoir" if confidence == "faible" else "classement_etaye"
            if classification_status != expected_status:
                errors.append(f"{prefix}.classification_statut does not match classification confidence")

        anomaly = item.get("date_anomalie")
        if not isinstance(anomaly, bool):
            errors.append(f"{prefix}.date_anomalie must be boolean")

        raw_date = item.get("date_publication")
        if raw_date:
            parsed_date = _publication_date(raw_date)
            if parsed_date is None:
                errors.append(f"{prefix}.date_publication is invalid: {raw_date}")
            elif parsed_date > checked_today:
                if anomaly is not True or item.get("date_statut") != "date_future_a_verifier":
                    errors.append(f"{prefix} future publication date is not flagged for review")

        if item.get("date_statut") == "date_future_a_verifier" and anomaly is not True:
            errors.append(f"{prefix} future-date status requires date_anomalie=true")

    return errors


def validate_public_mirror(data_path: Path = DATA_FILE, public_path: Path = PUBLIC_FILE) -> list[str]:
    if not data_path.is_file():
        return [f"missing source index: {data_path}"]
    if not public_path.is_file():
        return [f"missing public index mirror: {public_path}"]
    if data_path.read_bytes() != public_path.read_bytes():
        return ["data/index/search-index.json differs from public/data/index/search-index.json"]
    return []


def main() -> int:
    try:
        index = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"SEARCH INDEX ERROR: cannot read source index: {exc}")
        return 1
    errors = validate_search_index(index) + validate_public_mirror()
    if errors:
        for error in errors:
            print("SEARCH INDEX ERROR:", error)
        return 1
    flagged = sum(item.get("date_statut") == "date_future_a_verifier" for item in index["items"])
    print(
        "SEARCH INDEX OK:",
        len(index["items"]),
        "documents |",
        flagged,
        "future dates explicitly flagged | public mirror byte-identical",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
