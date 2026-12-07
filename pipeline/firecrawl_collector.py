"""Optional Firecrawl-backed institutional listing collector.

The collector is deliberately opt-in: source entries stay disabled until the
FIRECRAWL_API_KEY repository secret has been configured and the owner enables
the corresponding source entries in data/sources.json.
"""
import json
import os
import re
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

from pipeline.processors import clean_text, sanitize_url

_FIRECRAWL_SCRAPE_ENDPOINT = "https://api.firecrawl.dev/v2/scrape"
_MARKDOWN_LINK_RE = re.compile(
    r"(?<!!)\[([^\]]{4,300})\]\((https?://[^\s)]+)(?:\s+[^)]*)?\)",
    re.IGNORECASE,
)
_DOCUMENT_SUFFIX_RE = re.compile(r"\.(?:pdf|xlsx?|docx?|csv)(?:$|\?)", re.IGNORECASE)
_DATE_RE = re.compile(r"\b(20\d{2}[-/](?:0[1-9]|1[0-2])(?:[-/](?:0[1-9]|[12]\d|3[01]))?|20\d{2})\b")


_IMAGE_SUFFIX_RE = re.compile(r"\.(?:avif|gif|ico|jpe?g|png|svg|webp)(?:$|[?#])", re.IGNORECASE)
_MARKDOWN_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")


def _clean_anchor_title(raw_title: str) -> str:
    """Reject image alt text and keep only human-readable publication labels."""
    raw = str(raw_title or "").strip()
    # Firecrawl can wrap an image inside a link: [![alt](image)](publication).
    if _MARKDOWN_IMAGE_RE.search(raw) or raw.startswith("!["):
        return ""
    title = clean_text(raw)
    if not title or title.startswith(("![", "http://", "https://")):
        return ""
    if re.match(r"^(?:image|photo|photographie|illustration|visuel)\s*[:—-]", title, re.IGNORECASE):
        return ""
    return title


def _canonical_document_url(url: str) -> str:
    """Normalize harmless URL variants before de-duplicating a publication."""
    parsed = urlsplit(url)
    path = re.sub(r"/{2,}", "/", parsed.path or "/")
    if path != "/":
        path = path.rstrip("/")
    return parsed._replace(path=path, fragment="").geturl()


def _title_dedupe_key(title: str, url: str) -> str:
    normalized = unicodedata.normalize("NFKD", title.casefold())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    normalized = re.sub(r"[^\w]+", " ", normalized, flags=re.UNICODE).strip()
    # Preserve distinct annual editions while collapsing punctuation/case variants.
    return f"{normalized}|{_date_hint(title, url) or ''}"


def _date_hint(title: str, url: str) -> str | None:
    for candidate in (url, title):
        match = _DATE_RE.search(candidate or "")
        if match:
            return match.group(1).replace("/", "-")
    return None


def _allowed_host(host: str, source: dict) -> bool:
    host = (host or "").lower().rstrip(".")
    allowed = []
    domain = str(source.get("domain") or "").lower().strip()
    if domain:
        allowed.append(domain.removeprefix("www."))
    allowed.extend(
        str(value).lower().strip().removeprefix("www.")
        for value in (source.get("allowed_domains") or [])
        if str(value).strip()
    )
    return any(host == item or host.endswith("." + item) for item in allowed if item)


def _firecrawl_scrape_markdown(url: str, api_key: str, timeout: int = 35) -> str:
    """Call Firecrawl v2 without ever putting the API key in a URL or log."""
    body = json.dumps({
        "url": url,
        "formats": ["markdown", "links"],
        "onlyMainContent": True,
    }).encode("utf-8")
    request = Request(
        _FIRECRAWL_SCRAPE_ENDPOINT,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "KITN-institutional-collector/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8", errors="replace"))
    except HTTPError as exc:
        # Do not include request headers or credentials in error messages.
        detail = ""
        try:
            error_payload = json.loads(exc.read().decode("utf-8", errors="replace"))
            detail = str(error_payload.get("error") or error_payload.get("message") or "")
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            pass
        # Never allow a provider error body to echo the credential into Actions logs.
        if api_key:
            detail = detail.replace(api_key, "[REDACTED]")
        suffix = f": {detail[:300]}" if detail else ""
        raise RuntimeError(f"Firecrawl HTTP {exc.code}{suffix}") from None
    except (URLError, TimeoutError, ConnectionError) as exc:
        raise RuntimeError(f"Firecrawl connection failed: {type(exc).__name__}") from None
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Firecrawl returned invalid JSON: {type(exc).__name__}") from None

    if not isinstance(payload, dict) or payload.get("success") is False:
        message = (payload.get("error") or payload.get("message")) if isinstance(payload, dict) else ""
        safe_message = str(message or "unknown error").replace(api_key, "[REDACTED]") if api_key else str(message or "unknown error")
        raise RuntimeError(f"Firecrawl scrape failed: {safe_message[:300]}")
    data = payload.get("data") if isinstance(payload.get("data"), dict) else payload
    markdown = data.get("markdown")
    if not isinstance(markdown, str):
        raise RuntimeError("Firecrawl response does not contain markdown content.")
    return markdown


def collect_firecrawl_pages(source: dict) -> list[dict]:
    """Collect linked official publications from a small, configured set of listing pages."""
    env_name = str(source.get("api_key_env") or "FIRECRAWL_API_KEY")
    api_key = os.environ.get(env_name, "").strip()
    if not api_key:
        raise RuntimeError(
            f"Source Firecrawl activée mais variable secrète {env_name} absente."
        )

    listing_urls = source.get("listing_urls") or ([source.get("url")] if source.get("url") else [])
    max_pages = max(1, min(int(source.get("max_pages", 3)), 8))
    max_items = max(1, min(int(source.get("max_items", 20)), 100))
    min_title_length = max(4, min(int(source.get("min_anchor_length", 12)), 100))
    include_tokens = [
        str(token).casefold()
        for token in (source.get("include_title_tokens") or [])
        if str(token).strip()
    ]
    exclude_tokens = [
        str(token).casefold()
        for token in (source.get("exclude_title_tokens") or [])
        if str(token).strip()
    ]

    items = []
    seen_urls = set()
    seen_titles = set()
    for listing_url in listing_urls[:max_pages]:
        if not isinstance(listing_url, str) or not listing_url.strip():
            continue
        safe_listing_url = sanitize_url(urljoin(str(source.get("url") or listing_url), listing_url))
        if not safe_listing_url:
            continue
        markdown = _firecrawl_scrape_markdown(safe_listing_url, api_key)
        for raw_title, raw_url in _MARKDOWN_LINK_RE.findall(markdown):
            title = _clean_anchor_title(raw_title)
            target_url = sanitize_url(raw_url.rstrip(".,;"))
            if not target_url or len(title) < min_title_length:
                continue
            parsed = urlsplit(target_url)
            if parsed.scheme != "https" or not _allowed_host(parsed.hostname or "", source):
                continue
            canonical_url = _canonical_document_url(target_url)
            listing_canonical_url = _canonical_document_url(safe_listing_url)
            if canonical_url == listing_canonical_url or canonical_url in seen_urls:
                continue
            path = parsed.path.lower()
            if _IMAGE_SUFFIX_RE.search(path):
                continue
            if any(token in path for token in (
                "/contact", "/mentions-legales", "/plan-du-site", "/login",
                "/inscription", "/recherche", "/search", "/faq", "/cookies",
                "/confidentialite", "/qui-sommes-nous", "/about", "/sitemap",
            )):
                continue
            if not _DOCUMENT_SUFFIX_RE.search(target_url) and len([part for part in path.split("/") if part]) < 2:
                continue
            probe = f"{title} {target_url}".casefold()
            if include_tokens and not any(token in probe for token in include_tokens):
                continue
            if exclude_tokens and any(token in probe for token in exclude_tokens):
                continue

            title_key = _title_dedupe_key(title, canonical_url)
            if title_key in seen_titles:
                continue
            seen_urls.add(canonical_url)
            seen_titles.add(title_key)
            is_document = bool(_DOCUMENT_SUFFIX_RE.search(target_url))
            is_pdf = path.endswith(".pdf")
            items.append({
                "title": title,
                "abstract": (
                    f"Publication institutionnelle officielle relative au Maroc, référencée sur une page de "
                    f"{source.get('name') or source.get('domain') or 'source officielle'}. "
                    "Le contenu intégral reste accessible auprès de l'éditeur."
                ),
                "authors": [],
                "venue": source.get("name") or source.get("domain") or "",
                "keywords": list(source.get("keywords") or []),
                "published_date": _date_hint(title, target_url),
                "url": canonical_url,
                "doi": None,
                "pdf_url": canonical_url if is_pdf else None,
                "texte_integral_disponible": is_document,
                "source_lang_hint": source.get("lang_hint") or "fr",
                "default_doc_type": source.get("default_doc_type", "rapport_institutionnel"),
            })
            if len(items) >= max_items:
                return items
    return items
