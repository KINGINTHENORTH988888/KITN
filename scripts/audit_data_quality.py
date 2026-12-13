#!/usr/bin/env python3
"""Read-only documentary quality audit for KITN search-index.json.

This tool reports anomalies and review candidates. It never edits the index,
changes editorial statuses, repairs dates, assigns DOIs, or merges records.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = ROOT / "data" / "index" / "search-index.json"

VEILLE_DOMAINS = {
    "institutions_gouvernance",
    "economie_finances_publiques",
    "administration_territoriale",
    "emploi_travail",
    "securite_affaires_interieures",
    "relations_internationales_diplomatie",
    "societe_developpement_humain",
}
LINK_VALUES = {"direct", "indirect_comparatif", "aucun"}
GENERIC_SUMMARY_PREFIXES = (
    "notice documentaire referencee par ",
    "notice documentaire référencée par ",
    "publication ou donnee statistique du haut-commissariat au plan",
    "publication ou donnée statistique du haut-commissariat au plan",
)


def _text(value: object) -> str:
    return str(value or "").strip()


def _normalise(value: object) -> str:
    text = unicodedata.normalize("NFKD", _text(value).casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE).strip()


def _normalise_url(value: object) -> str:
    """Normalise URL noise without erasing content-selecting query parameters."""
    raw = _text(value)
    if not raw:
        return ""
    try:
        parts = urlsplit(raw)
        if not parts.scheme or not parts.netloc:
            return raw.rstrip("/").casefold()

        tracking_keys = {"fbclid", "gclid", "dclid", "mc_cid", "mc_eid"}
        query_pairs = [
            (key, val)
            for key, val in parse_qsl(parts.query, keep_blank_values=True)
            if key.casefold() not in tracking_keys and not key.casefold().startswith("utm_")
        ]
        query = urlencode(sorted(query_pairs))
        path = parts.path.rstrip("/") or "/"
        return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), path, query, ""))
    except ValueError:
        return raw.rstrip("/").casefold()


def _normalise_doi(value: object) -> str:
    doi = _text(value).casefold()
    doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi)
    doi = re.sub(r"^doi\s*:\s*", "", doi)
    return doi.strip()


def _duplicate_groups(items: list[dict], key_fn) -> list[dict]:
    groups: dict[str, list[str]] = defaultdict(list)
    for item in items:
        key = key_fn(item)
        if key:
            groups[key].append(_text(item.get("id")) or "(id absent)")
    return [
        {"key": key, "count": len(ids), "ids": ids}
        for key, ids in sorted(groups.items())
        if len(ids) > 1
    ]


def _date_missing(item: dict) -> bool:
    return (
        not _text(item.get("date_publication") or item.get("date"))
        and _text(item.get("date_statut")) != "non_applicable"
    )


def _summary_flags(item: dict) -> dict:
    summary = _text(item.get("resume_fr"))
    title = _normalise(item.get("titre_original"))
    summary_norm = _normalise(summary)
    original_norm = _normalise(item.get("resume"))
    prefix_match = summary.casefold().startswith(GENERIC_SUMMARY_PREFIXES)
    original = _text(item.get("resume"))
    original_lang = _text(item.get("langue_originale")).lower()
    original_available = bool(original)
    return {
        "empty": not summary,
        "generic_placeholder": bool(summary and prefix_match),
        "title_only": bool(summary_norm and title and summary_norm == title),
        "same_as_original_non_french": bool(
            summary_norm and original_norm and summary_norm == original_norm
            and original_lang and not original_lang.startswith("fr")
        ),
        "original_available": original_available,
        "original_non_french_available": bool(original_available and original_lang and not original_lang.startswith("fr")),
        "french_missing_with_original": bool(not summary and original_available),
    }


def audit_items(items: list[dict], generated_at: str | None = None) -> dict:
    """Return a deterministic report without mutating input records."""
    records = [item for item in items if isinstance(item, dict)]
    spaces = sorted({_text(item.get("espace")) or "(missing)" for item in records})
    by_space = {}
    for space in spaces:
        subset = [item for item in records if (_text(item.get("espace")) or "(missing)") == space]
        summary_flags = [_summary_flags(item) for item in subset]
        by_space[space] = {
            "total": len(subset),
            "date_missing": sum(_date_missing(item) for item in subset),
            "date_non_applicable": sum(_text(item.get("date_statut")) == "non_applicable" for item in subset),
            "date_anomaly_flagged": sum(item.get("date_anomalie") is True for item in subset),
            "resume_fr_empty": sum(flag["empty"] for flag in summary_flags),
            "resume_fr_generic_placeholder": sum(flag["generic_placeholder"] for flag in summary_flags),
            "resume_fr_title_only": sum(flag["title_only"] for flag in summary_flags),
            "resume_fr_same_as_non_french_original": sum(flag["same_as_original_non_french"] for flag in summary_flags),
            "resume_original_empty": sum(not _text(item.get("resume")) for item in subset),
            "resume_original_available": sum(flag["original_available"] for flag in summary_flags),
            "resume_original_non_french_available": sum(flag["original_non_french_available"] for flag in summary_flags),
            "resume_fr_missing_with_original": sum(flag["french_missing_with_original"] for flag in summary_flags),
            "resume_court_empty": sum(not _text(item.get("resume_court")) for item in subset),
            "source_url_missing": sum(not _text(item.get("url_publication")) for item in subset),
        }

    veille = [item for item in records if _text(item.get("espace")) == "veille"]
    pole_missing = [item for item in records if not _text(item.get("pole"))]
    veille_unknown_poles = [
        item for item in veille if _text(item.get("pole")) not in VEILLE_DOMAINS
    ]
    link_missing = [item for item in records if not _text(item.get("lien_maroc"))]
    link_invalid = [
        item for item in records
        if _text(item.get("lien_maroc")) and _text(item.get("lien_maroc")) not in LINK_VALUES
    ]
    science = [item for item in records if _text(item.get("espace")) == "science"]
    science_publications = [
        item for item in science if _text(item.get("type_document")) == "publication_scientifique"
    ]
    science_non_publications = [
        item for item in science if _text(item.get("type_document")) != "publication_scientifique"
    ]
    id_groups = _duplicate_groups(records, lambda item: _text(item.get("id")))
    missing_id_items = [item for item in records if not _text(item.get("id"))]
    missing_date_items = [item for item in records if _date_missing(item)]
    date_anomaly_items = [item for item in records if item.get("date_anomalie") is True]
    science_doi_missing_items = [item for item in science_publications if not _text(item.get("doi"))]
    summary_quality_items = []
    for item in records:
        flags = _summary_flags(item)
        if flags["empty"] or flags["generic_placeholder"] or flags["title_only"] or flags["same_as_original_non_french"]:
            summary_quality_items.append({
                "id": _text(item.get("id")),
                "espace": _text(item.get("espace")),
                "source_id": _text(item.get("source_id")),
                "flags": flags,
            })

    similar_titles = []
    for i, left in enumerate(veille):
        left_title = _normalise(left.get("titre_original"))
        if len(left_title) < 12:
            continue
        for right in veille[i + 1:]:
            right_title = _normalise(right.get("titre_original"))
            if len(right_title) < 12 or left_title == right_title:
                continue
            ratio = SequenceMatcher(None, left_title, right_title).ratio()
            if ratio >= 0.88:
                left_date = _text(left.get("date_publication"))[:4]
                right_date = _text(right.get("date_publication"))[:4]
                if left_date and right_date and left_date != right_date:
                    continue
                similar_titles.append({
                    "ids": [_text(left.get("id")), _text(right.get("id"))],
                    "similarity": round(ratio, 3),
                    "sources": [_text(left.get("source_id")), _text(right.get("source_id"))],
                })

    source_stats: dict[str, dict] = {}
    for item in records:
        source = _text(item.get("source_id")) or "(source absente)"
        row = source_stats.setdefault(source, {"total": 0, "date_missing": 0, "resume_fr_empty": 0, "resume_fr_generic_placeholder": 0})
        flags = _summary_flags(item)
        row["total"] += 1
        row["date_missing"] += int(_date_missing(item))
        row["resume_fr_empty"] += int(flags["empty"])
        row["resume_fr_generic_placeholder"] += int(flags["generic_placeholder"])
        row["resume_original_available"] = row.get("resume_original_available", 0) + int(flags["original_available"])
        row["resume_fr_missing_with_original"] = row.get("resume_fr_missing_with_original", 0) + int(flags["french_missing_with_original"])
        row["science_doi_missing"] = row.get("science_doi_missing", 0) + int(
            _text(item.get("espace")) == "science"
            and _text(item.get("type_document")) == "publication_scientifique"
            and not _text(item.get("doi"))
        )

    return {
        "audit_version": 1,
        "generated_at": generated_at,
        "read_only": True,
        "totals": {
            "items": len(records),
            "duplicate_ids": sum(group["count"] - 1 for group in id_groups),
            "missing_ids": len(missing_id_items),
            "date_missing": sum(_date_missing(item) for item in records),
            "date_non_applicable": sum(_text(item.get("date_statut")) == "non_applicable" for item in records),
            "date_anomaly_flagged": sum(item.get("date_anomalie") is True for item in records),
            "resume_fr_empty": sum(not _text(item.get("resume_fr")) for item in records),
            "resume_fr_generic_placeholder": sum(_summary_flags(item)["generic_placeholder"] for item in records),
            "resume_original_empty": sum(not _text(item.get("resume")) for item in records),
            "resume_original_available": sum(bool(_text(item.get("resume"))) for item in records),
            "resume_original_non_french_available": sum(
                bool(_text(item.get("resume"))) and bool(_text(item.get("langue_originale")))
                and not _text(item.get("langue_originale")).lower().startswith("fr")
                for item in records
            ),
            "resume_fr_missing_with_original": sum(
                not _text(item.get("resume_fr")) and bool(_text(item.get("resume")))
                for item in records
            ),
            "resume_court_empty": sum(not _text(item.get("resume_court")) for item in records),
            "science_doi_missing": sum(not _text(item.get("doi")) for item in science_publications),
            "science_non_publication_doi_not_applicable": sum(
                not _text(item.get("doi")) for item in science_non_publications
            ),
            "pole_missing": len(pole_missing),
            "veille_pole_outside_canonical_taxonomy": len(veille_unknown_poles),
            "lien_maroc_missing": len(link_missing),
            "lien_maroc_invalid": len(link_invalid),
        },
        "by_space": by_space,
        "review_queues": {
            "missing_ids": [_text(item.get("id")) for item in missing_id_items],
            "missing_dates": [
                {"id": _text(item.get("id")), "source_id": _text(item.get("source_id")), "title": _text(item.get("titre_original"))}
                for item in missing_date_items
            ],
            "date_anomalies": [
                {"id": _text(item.get("id")), "source_id": _text(item.get("source_id")), "title": _text(item.get("titre_original")), "date": _text(item.get("date_publication")), "status": _text(item.get("date_statut"))}
                for item in date_anomaly_items
            ],
            "scientific_publications_missing_doi": [
                {"id": _text(item.get("id")), "source_id": _text(item.get("source_id")), "title": _text(item.get("titre_original")), "date": _text(item.get("date_publication"))}
                for item in science_doi_missing_items
            ],
            "summary_quality": summary_quality_items,
        },
        "taxonomy": {
            "canonical_veille_domains": sorted(VEILLE_DOMAINS),
            "veille_pole_outliers": [
                {"id": _text(item.get("id")), "pole": _text(item.get("pole"))}
                for item in veille_unknown_poles
            ],
            "missing_pole_ids": [_text(item.get("id")) for item in pole_missing],
            "missing_lien_maroc_ids": [_text(item.get("id")) for item in link_missing],
            "invalid_lien_maroc": [
                {"id": _text(item.get("id")), "value": _text(item.get("lien_maroc"))}
                for item in link_invalid
            ],
        },
        "duplicates": {
            "ids": id_groups,
            "urls": _duplicate_groups(records, lambda item: _normalise_url(item.get("url_publication"))),
            "dois": _duplicate_groups(records, lambda item: _normalise_doi(item.get("doi"))),
            "exact_titles_in_veille": _duplicate_groups(veille, lambda item: _normalise(item.get("titre_original"))),
            "similar_title_candidates_in_veille": similar_titles[:200],
            "similar_title_candidates_truncated": len(similar_titles) > 200,
        },
        "by_source": source_stats,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX, help="Index JSON path (read only).")
    parser.add_argument("--output", type=Path, help="Optional local report path; no repository file is changed by default.")
    args = parser.parse_args()
    try:
        payload = json.loads(args.index.read_text(encoding="utf-8"))
        items = payload.get("items") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            raise ValueError("L'index doit contenir un tableau 'items'.")
        report = audit_items(items, _text(payload.get("generated_at")) or None)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Erreur d'audit: {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
