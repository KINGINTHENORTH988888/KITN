#!/usr/bin/env python3
"""Read-only audit of direct PDF URLs attached to scientific KITN records.

The audit never changes the search index. It writes a JSON report suitable for
an Actions artifact and distinguishes a reachable PDF from a reachable HTML page.
"""
from __future__ import annotations

import concurrent.futures
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "data" / "index" / "search-index.json"
OUTPUT = ROOT / "artifacts" / "scientific-pdf-link-audit.json"
TIMEOUT_SECONDS = 18
MAX_WORKERS = 6
USER_AGENT = "KITN-PDF-Link-Audit/1.0 (read-only; public research index)"


def select_scientific_pdf_records(index: Any) -> list[dict[str, Any]]:
    """Select records explicitly classified as scientific publications with a PDF URL."""
    if not isinstance(index, dict) or not isinstance(index.get("items"), list):
        raise ValueError("search index must contain an items array")
    records = []
    for item in index["items"]:
        if not isinstance(item, dict):
            continue
        if item.get("type_document") != "publication_scientifique":
            continue
        url = item.get("pdf_direct")
        if isinstance(url, str) and url.strip():
            records.append(item)
    return records


def classify_pdf_response(status: int | None, content_type: str, first_bytes: bytes) -> str:
    """Classify evidence without treating HTTP reachability as proof of a PDF."""
    if status is None:
        return "network_error"
    if status < 200 or status >= 300:
        return "http_error"
    normalized = (content_type or "").split(";", 1)[0].strip().lower()
    if normalized == "application/pdf" or first_bytes.startswith(b"%PDF-"):
        return "reachable_pdf"
    if normalized in {"text/html", "application/xhtml+xml"} or first_bytes.lstrip().lower().startswith(
        (b"<!doctype html", b"<html", b"<?xml")
    ):
        return "reachable_non_pdf"
    return "reachable_unknown_content"


def _request(url: str, method: str, *, range_header: bool = False):
    headers = {"User-Agent": USER_AGENT, "Accept": "application/pdf,application/octet-stream;q=0.9,*/*;q=0.5"}
    if range_header:
        headers["Range"] = "bytes=0-1023"
    request = Request(url, headers=headers, method=method)
    return urlopen(request, timeout=TIMEOUT_SECONDS)


def audit_one(item: dict[str, Any]) -> dict[str, Any]:
    url = str(item.get("pdf_direct") or "").strip()
    result = {
        "id": item.get("id"),
        "title": item.get("titre_original") or item.get("titre"),
        "doi": item.get("doi"),
        "source": item.get("source_nom"),
        "url": url,
        "final_url": None,
        "http_status": None,
        "content_type": None,
        "classification": None,
        "error": None,
    }
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        result["classification"] = "invalid_url"
        result["error"] = "PDF URL must be absolute HTTP(S)"
        return result

    response = None
    try:
        try:
            response = _request(url, "HEAD")
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            final_url = response.geturl()
            response.close()
            response = None
            first_bytes = b""
            classification = classify_pdf_response(status, content_type, first_bytes)
            # A HEAD response with a PDF content type is sufficient for a
            # provisional link check. Otherwise inspect only the first KB.
            if classification != "reachable_pdf":
                response = _request(url, "GET", range_header=True)
                status = response.status
                content_type = response.headers.get("Content-Type", content_type)
                final_url = response.geturl()
                first_bytes = response.read(1024)
                response.close()
                response = None
                classification = classify_pdf_response(status, content_type, first_bytes)
        except HTTPError as exc:
            status = exc.code
            content_type = exc.headers.get("Content-Type", "") if exc.headers else ""
            final_url = exc.geturl()
            exc.close()
            classification = "http_error"
            # Some hosts reject HEAD but permit a ranged GET.
            if status in {403, 405, 501}:
                response = _request(url, "GET", range_header=True)
                status = response.status
                content_type = response.headers.get("Content-Type", content_type)
                final_url = response.geturl()
                first_bytes = response.read(1024)
                response.close()
                response = None
                classification = classify_pdf_response(status, content_type, first_bytes)
        result.update({
            "final_url": final_url,
            "http_status": status,
            "content_type": content_type,
            "classification": classification,
        })
    except HTTPError as exc:
        result["classification"] = "http_error"
        result["http_status"] = exc.code
        result["final_url"] = exc.geturl()
        result["content_type"] = exc.headers.get("Content-Type", "") if exc.headers else ""
        result["error"] = f"HTTPError: {exc}"[:500]
        exc.close()
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        result["classification"] = "network_error"
        result["error"] = f"{type(exc).__name__}: {exc}"[:500]
    finally:
        if response is not None:
            response.close()
    return result


def main() -> int:
    try:
        index = json.loads(INDEX.read_text(encoding="utf-8"))
        records = select_scientific_pdf_records(index)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"PDF AUDIT ERROR: {exc}")
        return 2

    started = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results = list(pool.map(audit_one, records))

    counts: dict[str, int] = {}
    for result in results:
        key = str(result["classification"])
        counts[key] = counts.get(key, 0) + 1

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "index_generated_at": index.get("generated_at"),
        "total_scientific_pdf_urls": len(records),
        "duration_seconds": round(time.monotonic() - started, 2),
        "summary": counts,
        "results": results,
        "note": "Read-only HTTP checks; reachable_pdf is link/content evidence, not editorial or scientific validation.",
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("SCIENTIFIC PDF LINK AUDIT")
    print("TOTAL:", len(records))
    for key in sorted(counts):
        print(f"{key}: {counts[key]}")
    print("REPORT:", OUTPUT.relative_to(ROOT))
    print("NOTE: Link/content reachability is not a full document or scientific-quality review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
