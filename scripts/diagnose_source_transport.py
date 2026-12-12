#!/usr/bin/env python3
"""Independent, read-only transport probes for KITN's known failing sources.

This deliberately bypasses pipeline collectors and their retry/parser/filter logic.
It compares requests and urllib against the same public endpoint, without storing
response bodies, cookies, credentials, or full URLs.
"""
from __future__ import annotations

import json
import socket
import ssl
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

TARGET_IDS = {
    "interieur_maroc",
    "map_actualite",
    "medias24_maroc",
    "le_economiste_maroc",
    "ministere_education_communiques",
    "ministere_energie_communiques",
}
USER_AGENT = "KITN-Source-Diagnostic/1.0 (+read-only; contact: project-maintainer)"
TIMEOUT = 30


def classify_exception(exc: Exception) -> str:
    if isinstance(exc, (socket.timeout, TimeoutError)):
        return "timeout"
    if isinstance(exc, ssl.SSLError):
        return "tls_error"
    if isinstance(exc, URLError):
        reason = getattr(exc, "reason", None)
        if isinstance(reason, socket.gaierror):
            return "dns_error"
        if isinstance(reason, ssl.SSLError):
            return "tls_error"
        if isinstance(reason, (TimeoutError, socket.timeout)):
            return "timeout"
        return "url_error"
    if isinstance(exc, requests.exceptions.SSLError):
        return "tls_error"
    if isinstance(exc, requests.exceptions.Timeout):
        return "timeout"
    if isinstance(exc, requests.exceptions.ConnectionError):
        return "connection_error"
    return type(exc).__name__


def inspect_payload(content_type: str, body: bytes, source_type: str) -> dict:
    sample = body[:500_000]
    result = {"bytes": len(body), "content_type": content_type.split(";")[0].lower()}
    text = sample.decode("utf-8", errors="replace")
    lower = text[:100_000].lower()
    if "text/html" in content_type.lower() or source_type == "html_links":
        soup = BeautifulSoup(text, "html.parser")
        result["title_present"] = bool(soup.title and soup.title.get_text(" ", strip=True))
        result["links_found"] = len(soup.find_all("a", href=True))
        result["challenge_hint"] = any(token in lower for token in (
            "captcha", "access denied", "cloudflare", "verify you are human",
            "robot check", "request blocked",
        ))
    elif "xml" in content_type.lower() or "rss" in content_type.lower() or source_type == "rss_atom":
        result["xml_signature"] = ("<rss" in lower or "<feed" in lower or "<?xml" in lower)
        result["rss_item_markers"] = lower.count("<item") + lower.count("<entry")
    else:
        result["body_prefix_kind"] = "json" if text.lstrip().startswith(("{", "[")) else "other"
    return result


def probe_requests(source: dict) -> dict:
    started = time.monotonic()
    try:
        response = requests.get(
            source["url"], timeout=TIMEOUT, allow_redirects=True,
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,application/xml,application/rss+xml,*/*;q=0.8"},
        )
        return {
            "transport": "requests",
            "status": response.status_code,
            "final_host": urlsplit(response.url).hostname,
            "redirects": len(response.history),
            "elapsed_ms": round((time.monotonic() - started) * 1000),
            **inspect_payload(response.headers.get("Content-Type", ""), response.content, source["type"]),
        }
    except Exception as exc:  # report category only; never leak URL or exception text
        return {
            "transport": "requests",
            "exception": classify_exception(exc),
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }


def probe_urllib(source: dict) -> dict:
    started = time.monotonic()
    request = Request(source["url"], headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml,application/rss+xml,*/*;q=0.8",
    })
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            body = response.read(500_001)
            return {
                "transport": "urllib",
                "status": response.status,
                "final_host": urlsplit(response.geturl()).hostname,
                "elapsed_ms": round((time.monotonic() - started) * 1000),
                **inspect_payload(response.headers.get("Content-Type", ""), body, source["type"]),
            }
    except HTTPError as exc:
        body = exc.read(500_001)
        return {
            "transport": "urllib",
            "status": exc.code,
            "final_host": urlsplit(exc.geturl()).hostname,
            "elapsed_ms": round((time.monotonic() - started) * 1000),
            **inspect_payload(exc.headers.get("Content-Type", ""), body, source["type"]),
        }
    except Exception as exc:
        return {
            "transport": "urllib",
            "exception": classify_exception(exc),
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }


def select_diagnostic_sources(sources: list[dict]) -> tuple[list[dict], list[str]]:
    """Return only enabled targets; suspended sources are never probed again."""
    by_id = {source.get("id"): source for source in sources if isinstance(source, dict)}
    missing = sorted(TARGET_IDS - set(by_id))
    if missing:
        raise ValueError("Missing configured diagnostic sources: " + ", ".join(missing))
    selected = [
        by_id[source_id] for source_id in sorted(TARGET_IDS)
        if by_id[source_id].get("enabled", True) is not False
    ]
    suspended = sorted(
        source_id for source_id in TARGET_IDS
        if by_id[source_id].get("enabled", True) is False
    )
    return selected, suspended


def main() -> int:
    sources = json.loads(Path("data/sources.json").read_text(encoding="utf-8"))
    selected, suspended = select_diagnostic_sources(sources)
    print(
        "INDEPENDENT SOURCE TRANSPORT DIAGNOSTIC:",
        json.dumps({"configured_targets": len(TARGET_IDS), "active_probes": len(selected), "suspended_skipped": suspended}),
        "(suspended sources are intentionally not contacted)",
    )
    for source in selected:
        result = {
            "source_id": source["id"],
            "configured_type": source["type"],
            "requests": probe_requests(source),
            "urllib": probe_urllib(source),
        }
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
