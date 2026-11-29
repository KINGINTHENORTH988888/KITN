#!/usr/bin/env python3
"""Read-only live validation of the Al Alam Arabic RSS feed."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

from pipeline.collectors import _fetch_text


ROOT = Path(__file__).resolve().parents[1]
SOURCES_FILE = ROOT / "data" / "sources.json"
SOURCE_ID = "alalam_ar"


def _local_name(tag: str) -> str:
    return tag.split("}", 1)[-1].lower() if "}" in tag else tag.lower()


def inspect_rss_payload(xml_text: str, source: dict) -> dict[str, int]:
    """Count feed entries and keyword matches without storing or publishing data."""
    root = ET.fromstring(xml_text)
    entries = [
        node for node in root.iter()
        if _local_name(node.tag) in ("item", "entry")
    ]
    include_tokens = [
        str(token).lower()
        for token in (source.get("include_title_tokens") or [])
        if str(token).strip()
    ]
    exclude_tokens = [
        str(token).lower()
        for token in (source.get("exclude_title_tokens") or [])
        if str(token).strip()
    ]
    relevant = 0
    for entry in entries:
        title = ""
        summary = ""
        for child in entry:
            tag = _local_name(child.tag)
            if tag == "title" and not title:
                title = "".join(child.itertext()).strip()
            elif tag in ("description", "summary", "content") and not summary:
                summary = "".join(child.itertext()).strip()
        searchable = f"{title} {summary}".lower()
        if not title:
            continue
        if include_tokens and not any(token in searchable for token in include_tokens):
            continue
        if exclude_tokens and any(token in searchable for token in exclude_tokens):
            continue
        relevant += 1
    return {
        "feed_entries": len(entries),
        "relevant_entries": relevant,
        "filtered_entries": len(entries) - relevant,
    }


def main() -> None:
    sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    source = next((row for row in sources if row.get("id") == SOURCE_ID), None)
    if not isinstance(source, dict):
        raise SystemExit(f"Source {SOURCE_ID} missing from {SOURCES_FILE}.")
    if source.get("enabled") is not True or source.get("type") != "rss_atom":
        raise SystemExit(f"Source {SOURCE_ID} is not an enabled RSS/Atom source.")

    url = str(source.get("url") or "")
    parsed = urlsplit(url)
    expected_domain = str(source.get("domain") or "").lower()
    if parsed.scheme != "https" or (parsed.hostname or "").lower() != expected_domain:
        raise SystemExit(
            f"Unexpected feed URL/domain for {SOURCE_ID}: {url!r} / {expected_domain!r}"
        )

    # One bounded read-only request. Nothing is written to data/ or public/.
    payload = _fetch_text(url, timeout=20)
    result = inspect_rss_payload(payload, source)
    print("ALALAM RSS LIVE VALIDATION:", json.dumps({
        "source_id": SOURCE_ID,
        "feed_url": url,
        **result,
    }, ensure_ascii=False, sort_keys=True))
    if result["feed_entries"] == 0:
        raise SystemExit("The Al Alam endpoint returned valid XML but no RSS/Atom entries.")
    if result["relevant_entries"] == 0:
        print("ALALAM RSS WARNING: feed reachable; no current entry matches the configured watch keywords.")
    else:
        print("ALALAM RSS OK: feed reachable and relevant Arabic public-affairs entries detected.")


if __name__ == "__main__":
    main()
