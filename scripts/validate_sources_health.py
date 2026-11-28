#!/usr/bin/env python3
"""Read-only consistency check for configured sources and their health report."""
from __future__ import annotations

import json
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


def compare_source_health(sources: list[Any], report: dict[str, Any]) -> dict[str, Any]:
    """Compare enabled configuration IDs with IDs represented in a health snapshot."""
    active_sources = [
        item for item in sources
        if isinstance(item, dict) and item.get("enabled", True) is not False
    ]
    rows = report.get("sources") if isinstance(report.get("sources"), list) else []
    active_ids, duplicate_active = _unique_ids(active_sources, "id")
    report_ids, duplicate_report = _unique_ids(rows, "source_id")
    active_missing_ids = [index for index, item in enumerate(active_sources) if not str(item.get("id") or "").strip()]
    health_missing_ids = [index for index, item in enumerate(rows) if not isinstance(item, dict) or not str(item.get("source_id") or "").strip()]
    active_set, report_set = set(active_ids), set(report_ids)
    declared_count = report.get("active_sources")
    declared_count_matches = declared_count is None or declared_count == len(active_sources)
    return {
        "configured_total": len(sources),
        "active_total": len(active_sources),
        "active_unique_ids": len(active_set),
        "health_rows": len(rows),
        "health_unique_ids": len(report_set),
        "missing_source_ids": sorted(active_set - report_set),
        "unexpected_source_ids": sorted(report_set - active_set),
        "duplicate_active_ids": sorted(duplicate_active),
        "duplicate_health_ids": sorted(duplicate_report),
        "active_rows_without_id": active_missing_ids,
        "health_rows_without_id": health_missing_ids,
        "updated_at": report.get("updated_at"),
        "declared_active_sources": declared_count,
        "declared_count_matches": declared_count_matches,
        "coverage_complete": (
            active_set == report_set
            and not duplicate_active
            and not duplicate_report
            and not active_missing_ids
            and not health_missing_ids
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
        or not result["declared_count_matches"]
    ):
        print("SOURCE HEALTH ERROR: identifiants dupliqués/absents, sources inattendues ou compteur incohérent.")
        return 1
    if result["missing_source_ids"]:
        print("SOURCE HEALTH WARNING: rapport incomplet pour les sources activées :", ", ".join(result["missing_source_ids"]))
        print("Ce contrôle est statique : une collecte réelle reste nécessaire pour actualiser le rapport.")
    else:
        print("SOURCE HEALTH OK: toutes les sources activées sont représentées.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
