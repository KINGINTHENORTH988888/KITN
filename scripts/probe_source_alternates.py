#!/usr/bin/env python3
"""Read-only probes of plausible public alternate endpoints for KITN sources.

No response body, cookies, credentials, or full URL are written to logs.
A reachable endpoint is only a candidate; it is not automatically a replacement.
"""
from __future__ import annotations

import concurrent.futures
import json
import socket
import ssl
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from pathlib import Path

import requests

TIMEOUT = 12
USER_AGENT = "KITN-Source-Diagnostic/1.0 (+read-only; contact: project-maintainer)"
CANDIDATES = [
    ("interieur_maroc", "interieur_no_www", "https://interieur.gov.ma/"),
    ("interieur_maroc", "interieur_robots", "https://www.interieur.gov.ma/robots.txt"),
    ("map_actualite", "map_official_home", "https://www.map.ma/"),
    ("map_actualite", "map_official_feed", "https://www.map.ma/feed/"),
    ("medias24_maroc", "medias24_feed_alias", "https://www.medias24.com/feed/"),
    ("medias24_maroc", "medias24_rss", "https://medias24.com/rss"),
    ("le_economiste_maroc", "leconomiste_sitemap", "https://www.leconomiste.com/sitemap.xml"),
    ("le_economiste_maroc", "leconomiste_legacy_rss", "https://www.leconomiste.com/rss-leconomiste"),
    ("ministere_education_communiques", "men_no_www_listing", "https://men.gov.ma/fr/communiqu%C3%A9s"),
    ("ministere_education_communiques", "men_www_listing", "https://www.men.gov.ma/fr/communiqu%C3%A9s"),
    ("ministere_energie_communiques", "mem_no_www_listing", "https://mem.gov.ma/Pages/CommuniquesDePresse.html"),
    ("ministere_energie_communiques", "mem_www_listing", "https://www.mem.gov.ma/Pages/CommuniquesDePresse.html"),
]


def classify(exc: Exception) -> str:
    if isinstance(exc, (socket.timeout, TimeoutError, requests.exceptions.Timeout)):
        return "timeout"
    if isinstance(exc, ssl.SSLError) or isinstance(exc, requests.exceptions.SSLError):
        return "tls_error"
    if isinstance(exc, URLError):
        reason = getattr(exc, "reason", None)
        if isinstance(reason, socket.gaierror):
            return "dns_error"
        if isinstance(reason, (TimeoutError, socket.timeout)):
            return "timeout"
        return "url_error"
    if isinstance(exc, requests.exceptions.ConnectionError):
        return "connection_error"
    return type(exc).__name__


def summarize(status: int, final_url: str, content_type: str, body: bytes, elapsed: int, transport: str) -> dict:
    sample = body[:200_000].decode("utf-8", errors="replace").lower()
    return {
        "transport": transport,
        "status": status,
        "final_host": urlsplit(final_url).hostname,
        "content_type": content_type.split(";")[0].lower(),
        "bytes": len(body),
        "elapsed_ms": elapsed,
        "challenge_hint": any(x in sample[:100_000] for x in ("captcha", "access denied", "cloudflare", "verify you are human", "request blocked")),
        "xml_signature": any(x in sample[:100_000] for x in ("<rss", "<feed", "<?xml")),
        "link_or_item_markers": sample.count("<a ") + sample.count("<item") + sample.count("<entry"),
    }


def probe(candidate: tuple[str, str, str], transport: str) -> dict:
    source_id, candidate_id, url = candidate
    start = time.monotonic()
    try:
        headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,application/xml,application/rss+xml,*/*;q=0.8"}
        if transport == "requests":
            response = requests.get(url, headers=headers, timeout=TIMEOUT, allow_redirects=True, stream=True)
            body = response.raw.read(200_001, decode_content=True)
            return {"source_id": source_id, "candidate": candidate_id, **summarize(response.status_code, response.url, response.headers.get("Content-Type", ""), body, round((time.monotonic()-start)*1000), transport)}
        request = Request(url, headers=headers)
        with urlopen(request, timeout=TIMEOUT) as response:
            body = response.read(200_001)
            return {"source_id": source_id, "candidate": candidate_id, **summarize(response.status, response.geturl(), response.headers.get("Content-Type", ""), body, round((time.monotonic()-start)*1000), transport)}
    except HTTPError as exc:
        body = exc.read(200_001)
        return {"source_id": source_id, "candidate": candidate_id, **summarize(exc.code, exc.geturl(), exc.headers.get("Content-Type", ""), body, round((time.monotonic()-start)*1000), transport)}
    except Exception as exc:
        return {"source_id": source_id, "candidate": candidate_id, "transport": transport, "exception": classify(exc), "elapsed_ms": round((time.monotonic()-start)*1000)}


def select_enabled_candidates(sources: list[dict]) -> tuple[list[tuple[str, str, str]], list[str]]:
    """Probe alternatives only for sources that remain enabled in KITN."""
    enabled_ids = {
        source.get("id") for source in sources
        if isinstance(source, dict) and source.get("enabled", True) is not False
    }
    selected = [candidate for candidate in CANDIDATES if candidate[0] in enabled_ids]
    skipped = sorted({candidate[0] for candidate in CANDIDATES if candidate[0] not in enabled_ids})
    return selected, skipped


def main() -> int:
    sources = json.loads(Path("data/sources.json").read_text(encoding="utf-8"))
    candidates, skipped = select_enabled_candidates(sources)
    print("ALTERNATE SOURCE ENDPOINT PROBES (read-only; candidates are not auto-promoted)")
    print(json.dumps({
        "active_candidates": len(candidates),
        "suspended_sources_skipped": skipped,
    }, ensure_ascii=False, sort_keys=True))
    tasks = [(candidate, transport) for candidate in candidates for transport in ("requests", "urllib")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for result in pool.map(lambda item: probe(*item), tasks):
            print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
