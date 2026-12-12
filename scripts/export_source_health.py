#!/usr/bin/env python3
"""Export a strictly allowlisted, sanitized KITN source-health report."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "index" / "sources-health.json"
DEFAULT_OUTPUT = ROOT / "ops-export" / "source-health.json"

STATUSES = {"ok", "warning", "error"}
COUNTERS = (
    "duration_ms",
    "fetch_duration_ms",
    "processing_duration_ms",
    "fetched",
    "accepted",
    "statistics_collected",
    "regional_statistics_collected",
)
TEXT_FIELDS = {
    "source_name": 180,
    "domain": 120,
    "target_space": 80,
    "type": 80,
    "stage": 100,
}


def _text(value: Any, field: str, limit: int, *, required: bool = False) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"Champ texte invalide : {field}")
    cleaned = " ".join("".join(ch for ch in value if ch.isprintable()).split())
    if required and not cleaned:
        raise ValueError(f"Champ obligatoire vide : {field}")
    return cleaned[:limit]


def _counter(row: dict[str, Any], field: str) -> int:
    value = row.get(field)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"Compteur invalide : {field}")
    return value


def _timestamp(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Horodatage manquant : {field}")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"Horodatage invalide : {field}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"Fuseau horaire explicite requis : {field}")
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _error_type(value: Any) -> str:
    """Expose only a validated Python exception class name, never its message."""
    if value is None or value == "":
        return ""
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,79}", value):
        return "unknown"
    return value


def _error_location(value: Any) -> str:
    """Allow only basename:line:function; never export absolute paths or exception text."""
    if value is None or value == "":
        return ""
    if not isinstance(value, str):
        return "unknown"
    match = re.fullmatch(r"([A-Za-z0-9_.-]{1,100}):(\d{1,7}):([A-Za-z][A-Za-z0-9_]{0,79})", value)
    if not match:
        return "unknown"
    return f"{match.group(1)}:{match.group(2)}:{match.group(3)}"


def _error_category(value: Any, *, status: str, stage: str = "", error_type: Any = None) -> str:
    """Reduce private exception text to a non-sensitive troubleshooting category."""
    if status == "warning" and stage in {"aucun_document_pertinent", "aucun_contenu"}:
        return "none"
    if value is None or value == "":
        if status != "error":
            return "none"
        message = ""
    elif isinstance(value, str):
        message = value.casefold()
    else:
        raise ValueError("Diagnostic d'erreur invalide.")
    http = re.search(r"\bhttp(?: error)?\s*[: ]?\s*(\d{3})\b", message)
    if not http:
        http = re.search(r"\b(4\d{2}|5\d{2})\b", message)
    if http:
        return f"http_{http.group(1)}"
    if any(token in message for token in ("timeout", "timed out", "délai dépassé", "temps imparti")):
        return "timeout"
    if any(token in message for token in ("ssl", "certificate verify", "certificat")):
        return "tls_error"
    if any(token in message for token in ("urlerror", "name or service not known", "temporary failure in name resolution", "connection refused", "connection reset", "remote end closed", "network is unreachable", "nodename nor servname")):
        return "network_error"
    if any(token in message for token in ("xml", "parseerror", "no element found", "not well-formed")):
        return "xml_parse_error"
    if any(token in message for token in ("jsondecodeerror", "json", "expecting value")):
        return "json_parse_error"
    safe_type = _error_type(error_type)
    if safe_type in {"", "unknown"}:
        return "runtime_error" if message else "unknown"
    if safe_type in {"URLError", "ConnectionError", "ConnectionResetError", "ConnectionAbortedError", "ConnectionRefusedError", "gaierror"}:
        return "network_error"
    if safe_type in {"TimeoutError", "TimeoutException"}:
        return "timeout"
    if safe_type in {"SSLError", "CertificateError", "SSLCertVerificationError"}:
        return "tls_error"
    if safe_type == "ParseError":
        return "xml_parse_error"
    if safe_type == "JSONDecodeError":
        return "json_parse_error"
    return "runtime_error"


def build_export(
    report: dict[str, Any],
    *,
    run_id: str | None = None,
    commit: str | None = None,
    branch: str | None = None,
    workflow: str | None = None,
    generated_at: datetime | None = None,
) -> dict[str, Any]:
    if not isinstance(report, dict):
        raise ValueError("Le rapport source doit être un objet JSON.")
    rows = report.get("sources")
    if not isinstance(rows, list):
        raise ValueError("Le champ sources doit être une liste.")

    report_time = _timestamp(report.get("updated_at"), "updated_at")
    safe_rows: list[dict[str, Any]] = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"Source #{index + 1} invalide.")
        source_id = row.get("source_id")
        if not isinstance(source_id, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", source_id):
            raise ValueError(f"Identifiant de source invalide à la ligne {index + 1}.")
        status = row.get("status")
        if status not in STATUSES:
            raise ValueError(f"Statut invalide pour {source_id}.")
        safe = {
            "source_id": source_id,
            "status": status,
            "error_category": _error_category(row.get("error"), status=status, stage=row.get("stage") or "", error_type=row.get("error_type")),
            "error_type": _error_type(row.get("error_type")),
            "error_location": _error_location(row.get("error_location")),
        }
        for field, limit in TEXT_FIELDS.items():
            safe[field] = _text(row.get(field), field, limit, required=(field == "stage"))
        for field in COUNTERS:
            safe[field] = _counter(row, field)
        if safe["accepted"] > safe["fetched"]:
            raise ValueError(f"accepted dépasse fetched pour {source_id}.")
        safe_rows.append(safe)

    counts = {status: sum(row["status"] == status for row in safe_rows) for status in STATUSES}
    total_fetched = _counter(report, "total_fetched")
    total_accepted = _counter(report, "total_accepted")
    if sum(row["fetched"] for row in safe_rows) != total_fetched:
        raise ValueError("total_fetched ne correspond pas à la somme des lignes source.")
    if sum(row["accepted"] for row in safe_rows) != total_accepted:
        raise ValueError("total_accepted ne correspond pas à la somme des lignes source.")

    safe_commit = commit if commit and re.fullmatch(r"[0-9a-f]{7,40}", commit) else None
    safe_branch = _text(branch, "branch", 120) if branch else None
    safe_workflow = _text(workflow, "workflow", 120) if workflow else None
    timestamp = (generated_at or datetime.now(timezone.utc)).astimezone(timezone.utc)
    return {
        "schema_version": "1.2",
        "generated_at": timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_report_updated_at": report_time,
        "pipeline": {
            "run_id": _text(run_id, "run_id", 100) if run_id else None,
            "commit": safe_commit,
            "branch": safe_branch,
            "workflow": safe_workflow,
        },
        "summary": {
            "sources_total": len(safe_rows),
            "ok": counts["ok"],
            "warning": counts["warning"],
            "error": counts["error"],
            "total_fetched": total_fetched,
            "total_accepted": total_accepted,
        },
        "sources": safe_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    try:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        payload = build_export(
            raw,
            run_id=os.getenv("GITHUB_RUN_ID"),
            commit=os.getenv("GITHUB_SHA"),
            branch=os.getenv("GITHUB_REF_NAME"),
            workflow=os.getenv("GITHUB_WORKFLOW"),
        )
        if "public" in args.output.parts:
            raise ValueError("Export interdit dans un répertoire public.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"SOURCE HEALTH EXPORT ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        "SOURCE HEALTH EXPORT OK:",
        json.dumps(
            {
                "output": str(args.output),
                "sources": payload["summary"]["sources_total"],
                "fetched": payload["summary"]["total_fetched"],
                "accepted": payload["summary"]["total_accepted"],
            },
            ensure_ascii=False,
            sort_keys=True,
        ),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
