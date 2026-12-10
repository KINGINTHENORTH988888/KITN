import hashlib
import json
import math
import re
import shutil
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from pipeline.config import (
    INDEX_DIR,
    INDEX_FILE,
    MANUAL_CONTRIBUTIONS_FILE,
    PUBLIC_INDEX_FILE,
    SOURCES_FILE,
    SOURCES_HEALTH_FILE,
    STATISTICS_FILE,
    PUBLIC_STATISTICS_FILE,
    REGIONAL_STATISTICS_FILE,
    PUBLIC_REGIONAL_STATISTICS_FILE,
)
from pipeline.collectors import collect_crossref_by_doi, collect_from_source
from pipeline.processors import clean_text, normalize_doi, process_raw_item, resolve_space, sanitize_url, validate_publication_date
from pipeline.veille_bot import run_veille_bot


def _compact_json(payload: object) -> str:
    """Serialize large public snapshots compactly without changing their data."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def _load_json_list(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return [x for x in data["items"] if isinstance(x, dict)]
    except Exception:
        return []
    return []


def _load_existing_items(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return [x for x in data["items"] if isinstance(x, dict)]
    except Exception:
        return []
    return []


def _refresh_publication_date_status(items: list[dict], reference_date: date | None = None) -> int:
    """Re-evaluate stored publication dates so old future flags do not persist."""
    updated = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        publication_date = item.get("date_publication")
        if not isinstance(publication_date, str) or not publication_date.strip():
            continue
        date_info = validate_publication_date(publication_date, reference_date=reference_date)
        if (
            item.get("date_statut") == date_info["date_statut"]
            and item.get("date_anomalie") == date_info["date_anomalie"]
        ):
            continue
        item["date_statut"] = date_info["date_statut"]
        item["date_anomalie"] = date_info["date_anomalie"]
        updated += 1
    return updated


def _title_date_key(item: dict) -> str:
    title = re.sub(r"\s+", " ", clean_text(item.get("titre_original")).lower()).strip()
    dt = str(item.get("date_publication") or "").strip()[:10]
    return f"{title}|{dt}" if title else ""


def _url_key(item: dict) -> str:
    url = sanitize_url(item.get("url_publication"))
    return url.rstrip("/").lower() if url else ""


def _doi_key(item: dict) -> str:
    return normalize_doi(item.get("doi")) or ""


def _extract_domain(source: dict) -> str:
    if source.get("domain"):
        return str(source["domain"]).strip().lower()
    raw_url = str(source.get("url") or "").strip()
    if not raw_url:
        return ""
    try:
        return (urlsplit(raw_url).hostname or "").lower()
    except ValueError:
        return ""


def _statistics_warning_stage(statistics_count: int) -> str:
    """Name a warning stage according to whether any statistical series were collected."""
    return (
        "collecte_statistique_partielle"
        if statistics_count > 0
        else "collecte_statistique_sans_serie"
    )


def _content_fingerprint(item: dict) -> str:
    payload = {
        "id": item.get("id"),
        "titre_original": item.get("titre_original"),
        "auteurs": item.get("auteurs"),
        "revue_ou_institution": item.get("revue_ou_institution"),
        "mots_cles": item.get("mots_cles"),
        "date_publication": item.get("date_publication"),
        "statut_validation": item.get("statut_validation"),
        "langue_originale": item.get("langue_originale"),
        "type_document": item.get("type_document"),
        "espace": item.get("espace"),
        "pole": item.get("pole"),
        "poles_secondaires": item.get("poles_secondaires"),
        "confiance_classification": item.get("confiance_classification"),
        "url_publication": item.get("url_publication"),
        "doi": item.get("doi"),
        "doi_statut": item.get("doi_statut"),
        "metadata_enrichissement_tente_le": item.get("metadata_enrichissement_tente_le"),
        "metadata_enrichie_le": item.get("metadata_enrichie_le"),
        "metadata_source_enrichissement": item.get("metadata_source_enrichissement"),
        "pdf_direct": item.get("pdf_direct"),
        "resume": item.get("resume"),
        "resume_fr": item.get("resume_fr"),
        "analyse_strategique": item.get("analyse_strategique"),
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _merge_preserving_rich_fields(existing: dict, incoming: dict, now_iso: str) -> tuple[dict, bool]:
    merged = dict(existing)
    changed = False

    list_fields = ("auteurs", "mots_cles", "poles_secondaires")
    for lf in list_fields:
        new_list = incoming.get(lf)
        if isinstance(new_list, list) and len(new_list) > len(merged.get(lf) or []):
            merged[lf] = new_list
            changed = True

    scalar_fields = (
        "revue_ou_institution",
        "langue_originale",
        "lien_maroc",
        "url_publication",
        "pdf_direct",
        "resume",
        "resume_fr",
        "analyse_strategique",
    )
    for sf in scalar_fields:
        if sf == "pdf_direct" and merged.get("pdf_direct_blocked") is True:
            continue
        val = incoming.get(sf)
        if val is None or (isinstance(val, str) and not val.strip()):
            continue
        cur = merged.get(sf)
        if not cur or (sf == "resume" and len(str(val)) > len(str(cur))):
            if cur != val:
                merged[sf] = val
                changed = True

    incoming_doi = incoming.get("doi")
    incoming_doi_status = incoming.get("doi_statut")
    current_doi_status = merged.get("doi_statut")
    if incoming_doi_status in ("valide", "invalide", "absent"):
        if incoming_doi_status == "valide" and incoming_doi:
            if merged.get("doi") != incoming_doi or current_doi_status != "valide":
                merged["doi"] = incoming_doi
                merged["doi_statut"] = "valide"
                changed = True
        elif not merged.get("doi") and current_doi_status != incoming_doi_status:
            merged["doi_statut"] = incoming_doi_status
            changed = True
    elif merged.get("doi") and not current_doi_status:
        merged["doi_statut"] = "valide"
        changed = True

    old_title = str(merged.get("titre_original") or "")
    new_title = str(incoming.get("titre_original") or "")
    old_title_is_listing_label = bool(re.match(r"^\d{1,2}\s+[A-Za-zÀ-ÿ.]+\s+20\d{2}\s+-", old_title))
    new_title_is_listing_label = bool(re.match(r"^\d{1,2}\s+[A-Za-zÀ-ÿ.]+\s+20\d{2}\s+-", new_title))
    if (
        new_title
        and incoming.get("source_id") == merged.get("source_id")
        and (old_title_is_listing_label and not new_title_is_listing_label or len(new_title) > len(old_title) and not new_title_is_listing_label)
    ):
        merged["titre_original"] = new_title
        changed = True

    old_date = str(merged.get("date_publication") or "")
    new_date = str(incoming.get("date_publication") or "")
    if new_date and len(new_date) > len(old_date) and not incoming.get("date_anomalie"):
        merged["date_publication"] = new_date
        merged["date_statut"] = incoming.get("date_statut") or merged.get("date_statut")
        changed = True

    confidence_rank = {"faible": 1, "moyen": 2, "eleve": 3}
    old_rank = confidence_rank.get(str(merged.get("confiance_classification") or ""), 0)
    new_rank = confidence_rank.get(str(incoming.get("confiance_classification") or ""), 0)
    if new_rank >= old_rank and new_rank > 0:
        for field in ("type_document", "espace", "pole", "confiance_classification"):
            value = incoming.get(field)
            if value and merged.get(field) != value:
                merged[field] = value
                changed = True

    incoming_date = str(incoming.get("date_publication") or "").strip()
    merged_date = str(merged.get("date_publication") or "").strip()
    if (
        incoming_date
        and incoming_date == merged_date
        and incoming.get("date_anomalie") is not None
        and merged.get("date_anomalie") != incoming.get("date_anomalie")
    ):
        merged["date_anomalie"] = bool(incoming.get("date_anomalie"))
        merged["date_statut"] = incoming.get("date_statut") or merged.get("date_statut")
        changed = True

    if incoming.get("texte_integral_disponible") and not merged.get("texte_integral_disponible"):
        merged["texte_integral_disponible"] = True
        changed = True

    if isinstance(incoming.get("score_pertinence"), (int, float)):
        new_score = int(incoming["score_pertinence"])
        if new_score > int(merged.get("score_pertinence") or 0):
            merged["score_pertinence"] = new_score
            changed = True

    if not merged.get("collecte_le") and incoming.get("collecte_le"):
        merged["collecte_le"] = incoming["collecte_le"]
        changed = True

    if changed:
        merged["mis_a_jour_le"] = now_iso

    return merged, changed


def _sync_public_index(src_file: Path, dst_file: Path) -> None:
    if not src_file.exists():
        return
    dst_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src_file, dst_file)


def _is_superseded_legacy_bam_series(previous: dict, current_series: dict) -> bool:
    """Drop pre-sheet-ID BAM entries when the same dataset/label now has sheet-specific IDs."""
    code = str(previous.get("indicator_code") or "")
    if not code.startswith("BAM_CKAN_") or previous.get("source_position"):
        return False
    dataset_name = clean_text(previous.get("dataset_name") or "")
    label = clean_text(previous.get("label_fr") or "")
    if not dataset_name or not label:
        return False
    return any(
        str(series.get("indicator_code") or "").startswith("BAM_CKAN_")
        and bool(series.get("sheet_name"))
        and bool(series.get("source_position"))
        and clean_text(series.get("dataset_name") or "") == dataset_name
        and clean_text(series.get("label_fr") or "") == label
        for series in current_series.values()
        if isinstance(series, dict)
    )


def _carry_forward_statistics_series(series: dict, generated_at: str) -> dict | None:
    """Retain a stale series only after sanitizing its published history."""
    if not isinstance(series, dict):
        return None
    last_successful = series.get("last_successful_collection_at")
    carried = _merge_statistics_series(None, series, generated_at)
    carried["collection_status"] = "carried_forward"
    if last_successful is None:
        carried.pop("last_successful_collection_at", None)
    else:
        carried["last_successful_collection_at"] = last_successful
    return carried if _is_valid_statistics_series(carried) else None


def _is_finite_statistics_value(value: object) -> bool:
    """Accept explicit missing values and finite numeric observations, never booleans."""
    if value is None:
        return True
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, TypeError, ValueError):
        return False


def _is_valid_statistics_series(series: dict) -> bool:
    """Validate observation shapes and numeric values for every source, plus BAM metadata."""
    if not isinstance(series, dict):
        return False

    history = series.get("history", [])
    if history is None:
        history = []
    if not isinstance(history, list):
        return False

    points = list(history)
    for field in ("previous", "latest"):
        point = series.get(field)
        if point is not None:
            if not isinstance(point, dict):
                return False
            points.append(point)

    if not points:
        return False

    has_numeric_observation = False
    for point in points:
        if not isinstance(point, dict):
            return False
        period_value = point.get("year")
        if (
            isinstance(period_value, bool)
            or not isinstance(period_value, (str, int))
            or not str(period_value).strip()
        ):
            return False
        value = point.get("value")
        if not _is_finite_statistics_value(value):
            return False
        if value is not None:
            has_numeric_observation = True

    if not has_numeric_observation:
        return False

    code = str(series.get("indicator_code") or "")
    if not code.startswith("BAM_CKAN_"):
        return True

    unit = clean_text(series.get("unit_fr") or series.get("unit_ar") or "")
    if unit in {"", "*", "**", "Unité publiée par BAM", "Unité non précisée"}:
        return False

    current_year = datetime.now(timezone.utc).year
    valid_periods = set()
    for point in points:
        period = str(point.get("year") or "").strip()
        year_match = re.match(r"^(20\d{2}|19\d{2})", period)
        if not year_match or int(year_match.group(1)) > current_year or point.get("value") is None:
            return False

        if re.fullmatch(r"(?:19|20)\d{2}", period):
            pass
        elif re.fullmatch(r"(?:19|20)\d{2}-(?:0[1-9]|1[0-2])", period):
            pass
        elif re.fullmatch(r"(?:19|20)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])", period):
            try:
                datetime.strptime(period, "%Y-%m-%d")
            except ValueError:
                return False
        elif re.fullmatch(r"(?:19|20)\d{2}-T[1-4]", period, re.IGNORECASE):
            pass
        elif re.fullmatch(r"(?:19|20)\d{2}-S[12]", period, re.IGNORECASE):
            pass
        else:
            return False

        valid_periods.add(period)

    return len(valid_periods) >= 2


def _statistics_period_sort_key(period: str, collected_at: str) -> tuple:
    """Return a chronological key for the period formats used by KITN collectors."""
    raw = str(period or "").strip()
    parsed = None

    for pattern, fmt in (
        (r"(?:19|20)\d{2}-\d{2}-\d{2}", "%Y-%m-%d"),
        (r"(?:19|20)\d{2}-\d{2}", "%Y-%m"),
        (r"(?:19|20)\d{2}", "%Y"),
    ):
        if re.fullmatch(pattern, raw):
            try:
                parsed = datetime.strptime(raw, fmt)
            except ValueError:
                parsed = None
            break

    semester = re.fullmatch(r"((?:19|20)\d{2})-S([12])", raw, re.IGNORECASE)
    if semester:
        parsed = datetime(int(semester.group(1)), 1 if semester.group(2) == "1" else 7, 1)

    quarter = re.fullmatch(r"((?:19|20)\d{2})-T([1-4])", raw, re.IGNORECASE)
    if quarter:
        parsed = datetime(int(quarter.group(1)), (int(quarter.group(2)) - 1) * 3 + 1, 1)
    else:
        quarter = re.fullmatch(r"T([1-4])[-/]((?:19|20)\d{2})", raw, re.IGNORECASE)
        if quarter:
            parsed = datetime(int(quarter.group(2)), (int(quarter.group(1)) - 1) * 3 + 1, 1)

    normalized = raw.casefold().replace("’", "'")
    try:
        anchor = datetime.strptime(str(collected_at)[:10], "%Y-%m-%d")
    except ValueError:
        anchor = datetime.now(timezone.utc).replace(tzinfo=None)
    if normalized in ("aujourd'hui", "aujourdhui", "today"):
        parsed = anchor
    elif normalized in ("veille", "hier", "yesterday"):
        parsed = anchor - timedelta(days=1)

    if parsed is not None:
        return (0, parsed.strftime("%Y-%m-%d"), raw)
    return (1, raw, raw)


def _merge_statistics_series(existing: dict | None, incoming: dict, collected_at: str) -> dict:
    """Merge a newly collected series with its history without losing older observations."""
    merged = dict(existing) if isinstance(existing, dict) else {}
    incoming = dict(incoming) if isinstance(incoming, dict) else {}

    for key, value in incoming.items():
        if key in ("history", "latest", "previous"):
            continue
        if value is not None and value != "":
            merged[key] = value

    old_history = merged.get("history") if isinstance(merged.get("history"), list) else []
    new_history = incoming.get("history") if isinstance(incoming.get("history"), list) else []
    points_by_period: dict[str, dict] = {}
    for point in old_history + new_history:
        raw_period = point.get("year") if isinstance(point, dict) else None
        if (
            not isinstance(point, dict)
            or isinstance(raw_period, bool)
            or not isinstance(raw_period, (str, int))
            or not str(raw_period).strip()
            or not _is_finite_statistics_value(point.get("value"))
        ):
            continue
        normalized_point = dict(point)
        normalized_point["year"] = str(raw_period).strip()
        points_by_period[normalized_point["year"]] = normalized_point

    incoming_periods = {
        str(point.get("year")).strip()
        for point in new_history
        if isinstance(point, dict)
        and point.get("year") is not None
        and str(point.get("year")).strip()
    }
    for field in ("previous", "latest"):
        point = incoming.get(field)
        raw_period = point.get("year") if isinstance(point, dict) else None
        if (
            not isinstance(point, dict)
            or isinstance(raw_period, bool)
            or not isinstance(raw_period, (str, int))
            or not str(raw_period).strip()
            or not _is_finite_statistics_value(point.get("value"))
        ):
            continue

        period = str(raw_period).strip()
        if period in incoming_periods:
            continue
        if new_history:
            if field != "previous" or len(incoming_periods) != 1:
                continue
            latest_period = next(iter(incoming_periods))
            if _statistics_period_sort_key(period, collected_at) >= _statistics_period_sort_key(latest_period, collected_at):
                continue
        points_by_period[period] = dict(point)

    if points_by_period:
        merged["history"] = [
            points_by_period[key]
            for key in sorted(points_by_period, key=lambda period: _statistics_period_sort_key(period, collected_at))
        ]
        merged["latest"] = merged["history"][-1]
        if len(merged["history"]) > 1:
            merged["previous"] = merged["history"][-2]
        else:
            merged.pop("previous", None)
    elif old_history or new_history:
        merged.pop("history", None)
        merged.pop("latest", None)
        merged.pop("previous", None)
    else:
        if isinstance(incoming.get("latest"), dict):
            merged["latest"] = incoming["latest"]
        if isinstance(incoming.get("previous"), dict):
            merged["previous"] = incoming["previous"]

    merged["last_successful_collection_at"] = collected_at
    merged["collection_status"] = "collected"
    return merged


def _merge_valid_statistics_series(existing: dict | None, incoming: dict, collected_at: str) -> dict | None:
    """Merge a candidate series only when its new data and resulting history pass quality checks."""
    if not _is_valid_statistics_series(incoming):
        return None
    merged = _merge_statistics_series(existing, incoming, collected_at)
    if not _is_valid_statistics_series(merged):
        return None
    return merged


def _merge_regional_statistics_series(
    existing: dict | None,
    incoming: dict,
    collected_at: str,
) -> dict | None:
    """Merge one regional indicator while preserving earlier annual or quarterly observations."""
    key = str(incoming.get("series_key") or incoming.get("id") or "").strip()
    history = incoming.get("history")
    if not key or not isinstance(history, list) or not history:
        return None

    if isinstance(existing, dict):
        compatibility_fields = (
            "unit_fr",
            "unit_ar",
            "frequency",
            "geography_level",
            "geography_code",
            "residence_scope",
            "comparability_group",
        )
        for field in compatibility_fields:
            old_value = existing.get(field)
            new_value = incoming.get(field)
            if old_value not in (None, "") and new_value not in (None, ""):
                if str(old_value).strip().casefold() != str(new_value).strip().casefold():
                    return None

    merged = dict(existing or {})
    for field, value in incoming.items():
        if field != "history" and value is not None and value != "":
            merged[field] = value

    points_by_period: dict[str, dict] = {}
    existing_history = (existing or {}).get("history")
    if isinstance(existing_history, list):
        for point in existing_history:
            if not isinstance(point, dict):
                continue
            raw_period = point.get("year")
            if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
                continue
            period = str(raw_period).strip()
            if not period:
                continue
            value = point.get("value")
            if not _is_finite_statistics_value(value):
                continue
            normalized = dict(point)
            normalized["year"] = period
            points_by_period[period] = normalized
    incoming_valid_count = 0
    incoming_numeric_count = 0
    for point in history:
        if not isinstance(point, dict):
            return None
        raw_period = point.get("year")
        if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
            return None
        period = str(raw_period).strip()
        if not period:
            return None
        value = point.get("value")
        if not _is_finite_statistics_value(value):
            return None
        normalized = dict(point)
        normalized["year"] = period
        points_by_period[period] = normalized
        incoming_valid_count += 1
        if value is not None:
            incoming_numeric_count += 1

    hcp_suppressed_series = (
        str(incoming.get("indicator_code") or "").startswith("HCP_EMO_REGIONAL_")
        and incoming_valid_count > 0
        and incoming_numeric_count == 0
        and all(
            isinstance(point, dict)
            and point.get("value") is None
            and point.get("quality_flag") in {"not_available", "insufficient_significance"}
            for point in history
        )
    )

    if (
        incoming_valid_count == 0
        or (incoming_numeric_count == 0 and not hcp_suppressed_series)
        or not points_by_period
    ):
        return None
    merged_history = sorted(
        points_by_period.values(),
        key=lambda point: _statistics_period_sort_key(point.get("year"), collected_at),
    )
    merged["history"] = merged_history
    merged["latest"] = merged_history[-1]
    if len(merged_history) > 1:
        merged["previous"] = merged_history[-2]
    else:
        merged.pop("previous", None)
    merged["last_successful_collection_at"] = collected_at
    merged["collection_status"] = "collected"
    return merged


def _regional_previous_numeric_point(point: object) -> dict | None:
    """Return the immediate previous point only when it is a real numeric observation."""
    if not isinstance(point, dict):
        return None
    if not _is_finite_statistics_value(point.get("value")) or point.get("value") is None:
        return None
    period = point.get("year")
    if isinstance(period, bool) or not isinstance(period, (str, int)) or not str(period).strip():
        return None
    return dict(point)


def _carry_forward_regional_statistics_series(series: dict, generated_at: str) -> dict | None:
    """Sanitize a stale regional series without pretending it was freshly collected."""
    if not isinstance(series, dict):
        return None
    history = series.get("history")
    if not isinstance(history, list):
        return None

    points_by_period: dict[str, dict] = {}
    candidates = list(history)
    for field in ("previous", "latest"):
        point = series.get(field)
        if isinstance(point, dict):
            candidates.append(point)

    for point in candidates:
        if not isinstance(point, dict):
            continue
        raw_period = point.get("year")
        if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
            continue
        period = str(raw_period).strip()
        if not period or not _is_finite_statistics_value(point.get("value")):
            continue
        normalized = dict(point)
        normalized["year"] = period
        points_by_period[period] = normalized

    has_numeric_observation = any(
        point.get("value") is not None for point in points_by_period.values()
    )
    hcp_suppressed_series = (
        str(series.get("indicator_code") or "").startswith("HCP_EMO_REGIONAL_")
        and bool(points_by_period)
        and all(
            point.get("value") is None
            and point.get("quality_flag") in {"not_available", "insufficient_significance"}
            for point in points_by_period.values()
        )
    )
    if not has_numeric_observation and not hcp_suppressed_series:
        return None

    carried = dict(series)
    carried_history = sorted(
        points_by_period.values(),
        key=lambda point: _statistics_period_sort_key(point["year"], generated_at),
    )
    carried["history"] = carried_history
    carried["latest"] = carried_history[-1]
    if len(carried_history) > 1:
        carried["previous"] = carried_history[-2]
    else:
        carried.pop("previous", None)
    carried["collection_status"] = "carried_forward"
    return carried


def _select_active_sources(sources: list[dict]) -> list[dict]:
    """Validate source identity and enabled flags before any collection starts."""
    active_sources: list[dict] = []
    seen_ids: set[str] = set()
    for index, source in enumerate(sources):
        if "enabled" in source and not isinstance(source["enabled"], bool):
            raise ValueError(
                f"Source #{index + 1}: le champ 'enabled'
