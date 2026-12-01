from __future__ import annotations

import concurrent.futures
import json
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path


USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
TIMEOUT_SECONDS = 15
MAX_BYTES = 2_000_000


def _local_name(tag: str) -> str:
    return tag.split("}", 1)[-1].lower() if "}" in tag else tag.lower()


def inspect_feed_payload(payload: bytes) -> tuple[bool, str]:
    """Accept only bounded, well-formed RSS, RDF/RSS or Atom documents."""
    if not payload:
        return False, "Réponse vide"
    if len(payload) > MAX_BYTES:
        return False, f"Flux trop volumineux (limite {MAX_BYTES} octets)"

    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        return False, f"XML invalide: {str(exc)[:160]}"

    root_name = _local_name(root.tag)
    if root_name not in {"rss", "rdf", "feed"}:
        return False, f"Document XML non reconnu comme flux RSS/Atom (racine: {root_name})"

    entries = sum(
        1 for node in root.iter()
        if _local_name(node.tag) in ("item", "entry")
    )
    if entries < 1:
        return False, "Flux XML valide mais sans item/entry"
    return True, f"{entries} notices détectées"


def validate_source(source: dict) -> tuple[str, bool, str]:
    source_id = str(source.get("id") or "unknown")
    url = str(source.get("url") or "").strip()
    parsed_url = urllib.parse.urlsplit(url)
    if parsed_url.scheme.lower() != "https" or not parsed_url.netloc:
        return source_id, False, "URL HTTPS absente ou invalide"

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
            "Accept-Language": "fr-FR,fr;q=0.9,ar;q=0.8,en;q=0.7",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            payload = response.read(MAX_BYTES + 1)
            status = getattr(response, "status", 200)
        if status < 200 or status >= 300:
            return source_id, False, f"HTTP {status}"
        return (source_id, *inspect_feed_payload(payload))
    except Exception as exc:
        return source_id, False, f"{type(exc).__name__}: {str(exc)[:180]}"


def main() -> int:
    path = Path("data/sources.json")
    sources = json.loads(path.read_text(encoding="utf-8"))
    feeds = [
        source for source in sources
        if (source.get("enabled") is True or source.get("validation_candidate") is True)
        and source.get("target_space") == "veille"
        and source.get("type") == "rss_atom"
    ]
    if not feeds:
        print("Aucun flux RSS de veille activé.")
        return 0

    print(f"Validation de {len(feeds)} flux RSS/Atom activés ou candidats.")
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
        results = list(executor.map(validate_source, feeds))
    for source_id, ok, detail in results:
        print(f"{'OK' if ok else 'FAIL'} {source_id}: {detail}")
        if not ok:
            failures.append(source_id)
    print(f"Résultat : {len(results) - len(failures)}/{len(results)} flux valides.")
    if failures:
        print("Flux à désactiver ou corriger avant activation :", ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
