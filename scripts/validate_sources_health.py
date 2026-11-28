#!/usr/bin/env python3
"""Read-only consistency check for configured sources and their health report."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCES_FILE = ROOT / "data" / "sources.json"
HEALTH_FILE = ROOT / "data" / "sources-health.json"


def _unique_ids(items: list[Any], key: str) -> tuple[list[str], list[str]]:
    values: list[str] = []
    duplicates: list[str] = []
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            continue
        value = str(item.get(key) or "").strip()
        if not value:
            continue
        if value in seen and value not in duplicates:
            duplicates.append(value)
        seen.add(value)
        values.append(value)
    return values, duplicates


def compare_source_health(
    sources: list[Any],
    report: dict[str, Any],
    *,
    now: datetime | None = None,
    max_age_hours: float = 24,
) -> dict[str, Any]:
    """Compare source coverage and freshness without contacting source endpoints."""
    non_object_source_rows = [
        index for index, item in enumerate(sources) if not isinstance(item, dict)
    ]
    invalid_enabled_flags = [
        index for index, item in enumerate(sources)
        if isinstance(item, dict) and "enabled" in item and not isinstance(item["enabled"], bool)
    ]
    active_sources = [
        item for item in sources
        if isinstance(item, dict) and item.get("enabled", True) is not False
    ]
    health_rows_is_list = isinstance(report.get("sources"), list)
    rows = report.get("sources") if health_rows_is_list else []
    active_ids, duplicate_active = _unique_ids(active_sources, "id")
    report_ids, duplicate_report = _unique_ids(rows, "source_id")
    active_missing_ids = [index for index, item in enumerate(active_sources) if not str(item.get("id") or "").strip()]
    health_missing_ids = [index for index, item in enumerate(rows) if not isinstance(item, dict) or not str(item.get("source_id") or "").strip()]
    active_set, report_set = set(active_ids), set(report_ids)
    declared_count = report.get("active_sources")
    declared_count_is_valid = (
        declared_count is None
        or (isinstance(declared_count, int) and not isinstance(declared_count, bool))
    )
    # The report's active_sources field counts rows actually included in
    # this health snapshot, not every source currently enabled in sources.json.
    # A partial snapshot is valid as a report but remains incomplete coverage.
    declared_count_matches = (
        declared_count is None
        or (declared_count_is_valid and declared_count == len(rows))
    )

    checked_now = now or datetime.now(timezone.utc)
    if checked_now.tzinfo is None:
        checked_now = checked_now.replace(tzinfo=timezone.utc)
    updated_at = report.get("updated_at")
    report_age_hours = None
    freshness_status = "unknown"
    if isinstance(updated_at, str) and updated_at.strip():
        try:
            parsed_updated_at = datetime.fromisoformat(updated_at.strip().replace("Z", "+00:00"))
            if parsed_updated_at.tzinfo is None:
                parsed_updated_at = parsed_updated_at.replace(tzinfo=timezone.utc)
            report_age_hours = (checked_now - parsed_updated_at).total_seconds() / 3600
            freshness_status = (
                "invalid_future_timestamp" if report_age_hours < 0
                else "stale" if report_age_hours > max_age_hours
                else "fresh"
            )
        except ValueError:
            freshness_status = "invalid_timestamp"

    return {
        "configured_total": len(sources),
        "non_object_source_rows": non_object_source_rows,
        "invalid_enabled_flags": invalid_enabled_flags,
        "active_total": len(active_sources),
        "active_unique_ids": len(active_set),
        "health_rows": len(rows),
        "health_rows_is_list": health_rows_is_list,
        "health_unique_ids": len(report_set),
        "missing_source_ids": sorted(active_set - report_set),
        "unexpected_source_ids": sorted(report_set - active_set),
        "duplicate_active_ids": sorted(duplicate_active),
        "duplicate_health_ids": sorted(duplicate_report),
        "active_rows_without_id": active_missing_ids,
        "health_rows_without_id": health_missing_ids,
        "updated_at": updated_at,
        "report_age_hours": round(report_age_hours, 2) if report_age_hours is not None else None,
        "max_age_hours": max_age_hours,
        "freshness_status": freshness_status,
        "declared_active_sources": declared_count,
        "declared_count_is_valid": declared_count_is_valid,
        "declared_count_matches": declared_count_matches,
        "coverage_complete": (
            active_set == report_set
            and not duplicate_active
            and not duplicate_report
            and not active_missing_ids
            and not health_missing_ids
            and health_rows_is_list
            and not non_object_source_rows
            and not invalid_enabled_flags
            and declared_count_is_valid
            and declared_count_matches
        ),
    }


def main() -> int:
    sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    report = json.loads(HEALTH_FILE.read_text(encoding="utf-8"))
    if not isinstance(sources, list) or not isinstance(report, dict):
        raise RuntimeError("Format invalide : sources.json doit être une liste et sources-health.json un objet.")

    result = compare_source_health(sources, report)
    print("SOURCE HEALTH COVERAGE:", json.dumps(result, ensure_ascii=False, sort_keys=True))
    if (
        result["duplicate_active_ids"]
        or result["duplicate_health_ids"]
        or result["unexpected_source_ids"]
        or result["active_rows_without_id"]
        or result["health_rows_without_id"]
        or not result["health_rows_is_list"]
        or result["non_object_source_rows"]
        or result["invalid_enabled_flags"]
        or not result["declared_count_is_valid"]
        or not result["declared_count_matches"]
    ):
        print("SOURCE HEALTH ERROR: identifiants dupliqués/absents, sources inattendues ou compteur incohérent.")
        return 1
    if result["missing_source_ids"]:
        print("SOURCE HEALTH WARNING: rapport incomplet pour les sources activées :", ", ".join(result["missing_source_ids"]))
    if result["freshness_status"] != "fresh":
        print(
            "SOURCE HEALTH WARNING: fraîcheur du rapport :",
            result["freshness_status"],
            "| âge (heures) :",
            result["report_age_hours"],
            "| seuil :",
            result["max_age_hours"],
        )
    if not result["missing_source_ids"] and result["freshness_status"] == "fresh":
        print("SOURCE HEALTH OK: couverture complète et rapport récent.")
    print("Ce contrôle est statique : une collecte réelle reste nécessaire pour actualiser le rapport.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
