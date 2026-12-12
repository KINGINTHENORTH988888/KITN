#!/usr/bin/env python3
"""Read-only consistency check for configured sources and their health report."""
from __future__ import annotations

import argparse
import json
import math
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
FUTURE_TIMESTAMP_TOLERANCE = timedelta(minutes=5)
try:
    from pipeline.config import (
        SOURCES_FILE as _CFG_SOURCES_FILE,
        SOURCES_HEALTH_FILE as _CFG_HEALTH_FILE,
    )

    SOURCES_FILE = _CFG_SOURCES_FILE
    HEALTH_FILE = (
        _CFG_HEALTH_FILE
        if _CFG_HEALTH_FILE.exists() or (ROOT / "data" / "index").exists()
        else ROOT / "data" / "sources-health.json"
    )
except ImportError:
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


def _is_finite_threshold(value: int | float) -> bool:
    try:
        return math.isfinite(float(value))
    except (OverflowError, TypeError, ValueError):
        return False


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
    active_missing_ids = [
        index for index, item in enumerate(active_sources)
        if not isinstance(item.get("id"), str) or not item["id"].strip()
    ]
    health_missing_ids = [
        index for index, item in enumerate(rows)
        if not isinstance(item, dict)
        or not isinstance(item.get("source_id"), str)
        or not item["source_id"].strip()
    ]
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

    report_count_fields = ("total_fetched", "total_accepted")
    invalid_report_count_fields = [
        field for field in report_count_fields
        if field in report
        and (
            not isinstance(report[field], int)
            or isinstance(report[field], bool)
            or report[field] < 0
        )
    ]
    invalid_health_row_count_fields: list[str] = []
    row_count_fields = ("fetched", "accepted", "statistics_collected")
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        for field in row_count_fields:
            if field in row and (
                not isinstance(row[field], int)
                or isinstance(row[field], bool)
                or row[field] < 0
            ):
                invalid_health_row_count_fields.append(f"{index}.{field}")
        fetched = row.get("fetched")
        accepted = row.get("accepted")
        if "total_fetched" in report and "fetched" not in row:
            invalid_health_row_count_fields.append(f"{index}.fetched_missing")
        if "total_accepted" in report and "accepted" not in row:
            invalid_health_row_count_fields.append(f"{index}.accepted_missing")
        if (
            isinstance(fetched, int) and not isinstance(fetched, bool)
            and isinstance(accepted, int) and not isinstance(accepted, bool)
            and accepted > fetched
        ):
            invalid_health_row_count_fields.append(f"{index}.accepted_exceeds_fetched")

    aggregate_count_mismatches = []
    for total_field, row_field in (("total_fetched", "fetched"), ("total_accepted", "accepted")):
        if total_field not in report:
            continue
        if all(
            isinstance(row, dict)
            and isinstance(row.get(row_field), int)
            and not isinstance(row.get(row_field), bool)
            and row.get(row_field) >= 0
            for row in rows
        ):
            if total_field not in invalid_report_count_fields and report[total_field] != sum(row[row_field] for row in rows):
                aggregate_count_mismatches.append(total_field)

    if (
        isinstance(max_age_hours, bool)
        or not isinstance(max_age_hours, (int, float))
        or not _is_finite_threshold(max_age_hours)
        or max_age_hours < 0
    ):
        raise ValueError("max_age_hours doit être un nombre fini positif ou nul.")
    if now is not None and not isinstance(now, datetime):
        raise TypeError("now doit être un datetime conscient du fuseau horaire.")
    checked_now = now or datetime.now(timezone.utc)
    if checked_now.tzinfo is None or checked_now.utcoffset() is None:
        raise ValueError("now doit inclure un fuseau horaire explicite.")
    checked_now = checked_now.astimezone(timezone.utc)
    invalid_health_row_statuses: list[str] = []
    invalid_present_health_row_statuses: list[str] = []
    invalid_health_row_timestamps: list[str] = []
    stale_health_row_timestamps: list[str] = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        status = row.get("status")
        if not isinstance(status, str) or status not in {"ok", "warning", "error"}:
            invalid_health_row_statuses.append(str(index))
            if "status" in row:
                invalid_present_health_row_statuses.append(str(index))
        checked_at = row.get("checked_at")
        if not isinstance(checked_at, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.][0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})",
            checked_at.strip() if isinstance(checked_at, str) else "",
        ):
            invalid_health_row_timestamps.append(f"{index}.missing_or_invalid")
            continue
        try:
            parsed_checked_at = datetime.fromisoformat(checked_at.strip().replace("Z", "+00:00"))
            checked_offset = parsed_checked_at.utcoffset()
            if checked_offset is None or abs(checked_offset.total_seconds()) > 14 * 60 * 60:
                invalid_health_row_timestamps.append(f"{index}.invalid_offset")
                continue
            row_age_seconds = (checked_now - parsed_checked_at).total_seconds()
            if row_age_seconds < -FUTURE_TIMESTAMP_TOLERANCE.total_seconds():
                invalid_health_row_timestamps.append(f"{index}.future")
            elif max(0.0, row_age_seconds / 3600) > max_age_hours:
                stale_health_row_timestamps.append(f"{index}.stale")
        except ValueError:
            invalid_health_row_timestamps.append(f"{index}.invalid")
    diagnostics_complete = (
        not invalid_health_row_statuses
        and not invalid_health_row_timestamps
        and not stale_health_row_timestamps
    )
    updated_at = report.get("updated_at")
    report_age_hours = None
    freshness_status = "unknown"
    if isinstance(updated_at, str) and updated_at.strip():
        timestamp = updated_at.strip()
        # A health snapshot timestamp is an instant, not merely a calendar
        # date or a timezone-naive local clock. Require seconds and an explicit
        # UTC marker/offset so freshness checks cannot silently assume a zone.
        if not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.][0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})",
            timestamp,
        ):
            freshness_status = "invalid_timestamp"
        else:
            try:
                parsed_updated_at = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                utc_offset = parsed_updated_at.utcoffset()
                if utc_offset is None or abs(utc_offset.total_seconds()) > 14 * 60 * 60:
                    freshness_status = "invalid_timestamp"
                else:
                    report_age_seconds = (checked_now - parsed_updated_at).total_seconds()
                    report_age_hours = max(0.0, report_age_seconds / 3600)
                    freshness_status = (
                        "invalid_future_timestamp"
                        if report_age_seconds < -FUTURE_TIMESTAMP_TOLERANCE.total_seconds()
                        else "stale" if report_age_hours > max_age_hours
                        else "fresh"
                    )
            except ValueError:
                freshness_status = "invalid_timestamp"

    health_status_counts = {
        status: sum(
            isinstance(row, dict) and row.get("status") == status
            for row in rows
        )
        for status in ("ok", "warning", "error")
    }

    return {
        "configured_total": len(sources),
        "health_status_counts": health_status_counts,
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
        "invalid_report_count_fields": invalid_report_count_fields,
        "invalid_health_row_count_fields": invalid_health_row_count_fields,
        "invalid_health_row_statuses": invalid_health_row_statuses,
        "invalid_present_health_row_statuses": invalid_present_health_row_statuses,
        "invalid_health_row_timestamps": invalid_health_row_timestamps,
        "stale_health_row_timestamps": stale_health_row_timestamps,
        "diagnostics_complete": diagnostics_complete,
        "aggregate_count_mismatches": aggregate_count_mismatches,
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
            and not invalid_report_count_fields
            and not invalid_health_row_count_fields
            and not invalid_present_health_row_statuses
            and not aggregate_count_mismatches
        ),
    }


def error_ratio_exceeded(result: dict[str, Any], max_ratio: float | None) -> bool:
    """True si la part de sources en erreur dépasse le seuil (None = contrôle désactivé)."""
    if max_ratio is None:
        return False
    rows = result["health_rows"]
    if not rows:
        return False
    return result["health_status_counts"]["error"] / rows > max_ratio


def main() -> int:
    parser = argparse.ArgumentParser(description="Valide la couverture et la fraîcheur du rapport de santé des sources.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Échoue si une source activée manque au rapport ou si le rapport n'est pas récent.",
    )
    parser.add_argument(
        "--max-age-hours",
        type=float,
        default=24,
        help="Âge maximal autorisé du rapport en heures (défaut : 24).",
    )
    parser.add_argument(
        "--max-error-ratio",
        type=float,
        default=None,
        help="Échoue si la part de sources en erreur dépasse ce seuil (0 à 1). Désactivé par défaut.",
    )
    args = parser.parse_args()
    if args.max_error_ratio is not None and not 0 <= args.max_error_ratio <= 1:
        parser.error("--max-error-ratio doit être compris entre 0 et 1.")
    sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    report = json.loads(HEALTH_FILE.read_text(encoding="utf-8"))
    if not isinstance(sources, list) or not isinstance(report, dict):
        raise RuntimeError("Format invalide : sources.json doit être une liste et sources-health.json un objet.")

    result = compare_source_health(sources, report, max_age_hours=args.max_age_hours)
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
        or result["invalid_report_count_fields"]
        or result["invalid_health_row_count_fields"]
        or result["invalid_health_row_statuses"]
        or result["invalid_health_row_timestamps"]
        or result["freshness_status"] in {"invalid_timestamp", "invalid_future_timestamp"}
        or result["aggregate_count_mismatches"]
    ):
        print("SOURCE HEALTH ERROR: couverture, compteurs ou diagnostics individuels invalides.")
        return 1
    if result["missing_source_ids"]:
        print("SOURCE HEALTH WARNING: rapport incomplet pour les sources activées :", ", ".join(result["missing_source_ids"]))
    if result["stale_health_row_timestamps"]:
        print(
            "SOURCE HEALTH WARNING: diagnostics individuels périmés :",
            ", ".join(result["stale_health_row_timestamps"]),
        )
    if result["freshness_status"] != "fresh":
        print(
            "SOURCE HEALTH WARNING: fraîcheur du rapport :",
            result["freshness_status"],
            "| âge (heures) :",
            result["report_age_hours"],
            "| seuil :",
            result["max_age_hours"],
        )
    diagnostics_gate_passed = (
        not result["missing_source_ids"]
        and result["freshness_status"] == "fresh"
        and result["diagnostics_complete"]
    )
    if diagnostics_gate_passed:
        counts = result["health_status_counts"]
        if counts["error"] or counts["warning"]:
            print(
                "SOURCE HEALTH COMPLETE WITH ISSUES:",
                json.dumps(counts, ensure_ascii=False, sort_keys=True),
            )
        else:
            print("SOURCE HEALTH OK: couverture complète, diagnostics récents et aucune erreur source.")
    print("Ce contrôle valide la couverture et la fraîcheur des diagnostics ; il ne transforme pas une source en erreur en source opérationnelle.")
    if args.strict and (result["missing_source_ids"] or result["freshness_status"] != "fresh" or not result["diagnostics_complete"]):
        print("SOURCE HEALTH ERROR: le mode strict exige une couverture complète et un rapport récent.")
        return 1
    if error_ratio_exceeded(result, args.max_error_ratio):
        counts = result["health_status_counts"]
        print(
            "SOURCE HEALTH ERROR: trop de sources en erreur :",
            counts["error"], "sur", result["health_rows"],
            "| seuil :", args.max_error_ratio,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```[cite: 6, 11]

Tu peux coller ce code dans `scripts/validate_sources_health.py`, commit et lancer le workflow[cite: 10, 11].
