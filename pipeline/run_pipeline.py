import hashlib
import json
import math
import re
import shutil
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from pipeline.config import (
    INDEX_DIR,
    INDEX_FILE,
    MANUAL_CONTRIBUTIONS_FILE,
    PUBLIC_INDEX_FILE,
    SOURCES_FILE,
    SOURCES_HEALTH_FILE,
    PUBLIC_SOURCES_HEALTH_FILE,
    STATISTICS_FILE,
    PUBLIC_STATISTICS_FILE,
    REGIONAL_STATISTICS_FILE,
    PUBLIC_REGIONAL_STATISTICS_FILE,
)
from pipeline.collectors import collect_crossref_by_doi, collect_from_source
from pipeline.competition_matching import classify_competition_notice
from pipeline.processors import clean_text, normalize_doi, process_raw_item, resolve_space, sanitize_url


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
        "concours": item.get("concours"),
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
        "analyse_strategique",
    )
    for sf in scalar_fields:
        val = incoming.get(sf)
        if val is None or (isinstance(val, str) and not val.strip()):
            continue
        cur = merged.get(sf)
        if not cur or (sf == "resume" and len(str(val)) > len(str(cur))):
            if cur != val:
                merged[sf] = val
                changed = True

    incoming_competition = incoming.get("concours")
    if isinstance(incoming_competition, dict):
        current_competition = merged.get("concours")
        if not isinstance(current_competition, dict):
            merged["concours"] = incoming_competition
            changed = True
        else:
            refreshed_competition = dict(current_competition)
            for key, value in incoming_competition.items():
                if value is None or value == "" or value == []:
                    continue
                if refreshed_competition.get(key) != value:
                    refreshed_competition[key] = value
                    changed = True
            if changed:
                merged["concours"] = refreshed_competition
            recalculated_matching = classify_competition_notice({
                "title": incoming.get("titre_original") or merged.get("titre_original"),
                "grade": refreshed_competition.get("grade"),
                "administration": refreshed_competition.get("administration"),
                "diploma": refreshed_competition.get("diploma"),
                "specialty": refreshed_competition.get("specialty"),
                "conditions": refreshed_competition.get("conditions"),
            })
            if refreshed_competition.get("matching") != recalculated_matching:
                refreshed_competition["matching"] = recalculated_matching
                changed = True
            merged["concours"] = refreshed_competition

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

    # Prefer richer metadata from a fresh extraction of the same record.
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
        # Extremely large integers cannot be represented as finite JSON numbers.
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
            # Old snapshots are untrusted: drop malformed observations while
            # retaining explicit nulls that represent unavailable source values.
            continue
        # Incoming observations are processed last and replace revised values
        # for the same period while preserving every other historical point.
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
        # The observation list is the source of truth whenever it exists.
        # A summary pointer for an already-listed period must never overwrite
        # the value or quality metadata carried by that observation.
        if period in incoming_periods:
            continue
        if new_history:
            # Some daily feeds publish only today's point in history and expose
            # yesterday separately as "previous". Keep that one legitimate
            # adjacent observation, but do not inject stale pointers into a
            # multi-period history or invent an unlisted latest observation.
            if field != "previous" or len(incoming_periods) != 1:
                continue
            latest_period = next(iter(incoming_periods))
            if _statistics_period_sort_key(period, collected_at) >= _statistics_period_sort_key(latest_period, collected_at):
                continue
        # With no incoming history, valid summary points may seed a new series.
        # Otherwise only the single-point previous fallback above is accepted.
        points_by_period[period] = dict(point)

    if points_by_period:
        merged["history"] = [
            points_by_period[key]
            for key in sorted(points_by_period, key=lambda period: _statistics_period_sort_key(period, collected_at))
        ]
        # Derive the displayed latest value from the chronological history.
        # This prevents an older response from replacing a newer observation.
        merged["latest"] = merged["history"][-1]
        if len(merged["history"]) > 1:
            merged["previous"] = merged["history"][-2]
        else:
            # A single-point merged history has no defensible previous point.
            # Do not retain a stale summary pointer from an earlier snapshot.
            merged.pop("previous", None)
    elif old_history or new_history:
        # Never fall back to an unvalidated raw list when every point was rejected.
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

    # A stable series key does not guarantee stable semantics. Never append
    # observations across a known unit, frequency, geography or methodology change.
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
        # An empty metadata string is not a meaningful update. Preserve the
        # last known value instead of silently downgrading a documented series.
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
            # Sanitize carried-forward history too: old snapshots may predate
            # the incoming-value guard and can contain booleans or invalid numbers.
            if not _is_finite_statistics_value(value):
                continue
            normalized = dict(point)
            normalized["year"] = period
            points_by_period[period] = normalized
    incoming_valid_count = 0
    incoming_numeric_count = 0
    for point in history:
        # A malformed row invalidates the incoming collection; silently skipping
        # it could publish an incomplete regional series as if it were complete.
        if not isinstance(point, dict):
            return None
        raw_period = point.get("year")
        if isinstance(raw_period, bool) or not isinstance(raw_period, (str, int)):
            return None
        period = str(raw_period).strip()
        if not period:
            return None
        value = point.get("value")
        # bool is a subclass of int in Python, but True/False are not
        # valid statistical observations and must never become 1/0.
        if not _is_finite_statistics_value(value):
            return None
        normalized = dict(point)
        normalized["year"] = period
        points_by_period[period] = normalized
        incoming_valid_count += 1
        if value is not None:
            incoming_numeric_count += 1

    # HCP explicitly suppresses some regional estimates when the sample is
    # not publishable. A complete series containing only nulls is valid only
    # when every observation carries one of the documented suppression flags;
    # this is distinct from an empty or malformed collection.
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

    # An old history must not turn an empty or malformed new collection into
    # a successful collection. Explicit HCP suppression is the sole exception.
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
        # Later representations (previous/latest) replace the same-period
        # history point, matching the precedence used by the national merger.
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
    # Deliberately preserve the actual last successful collection timestamp.
    return carried

def _select_active_sources(sources: list[dict]) -> list[dict]:
    """Validate source identity and enabled flags before any collection starts."""
    active_sources: list[dict] = []
    seen_ids: set[str] = set()
    for index, source in enumerate(sources):
        if "enabled" in source and not isinstance(source["enabled"], bool):
            raise ValueError(
                f"Source #{index + 1}: le champ 'enabled' doit être un booléen JSON."
            )
        if source.get("enabled", True) is False:
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError(
                f"Source #{index + 1}: identifiant 'id' obligatoire pour toute source activée."
            )
        normalized_id = source_id.strip()
        if normalized_id in seen_ids:
            raise ValueError(f"Identifiant de source activée dupliqué : {normalized_id}.")
        seen_ids.add(normalized_id)
        active_sources.append(source)
    return active_sources


def run() -> dict:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sources = _load_json_list(SOURCES_FILE)
    active_sources = _select_active_sources(sources)

    existing_items = _load_existing_items(INDEX_FILE)
    by_id: dict[str, dict] = {}
    td_to_id: dict[str, str] = {}
    url_to_id: dict[str, str] = {}
    doi_to_id: dict[str, str] = {}
    order_ids: list[str] = []

    for item in existing_items:
        iid = str(item.get("id") or "").strip()
        if not iid:
            continue
        normalized = dict(item)
        normalized["titre_original"] = clean_text(normalized.get("titre_original"))
        normalized["resume"] = clean_text(normalized.get("resume"))
        normalized["url_publication"] = sanitize_url(normalized.get("url_publication"))
        normalized["pdf_direct"] = sanitize_url(normalized.get("pdf_direct"))
        if not normalized.get("espace"):
            normalized["espace"] = resolve_space(
                str(normalized.get("type_document") or ""),
                str(normalized.get("pole") or ""),
            )
        td = _title_date_key(normalized)
        url_key = _url_key(normalized)
        doi_key = _doi_key(normalized)
        existing_id = doi_to_id.get(doi_key) if doi_key else None
        existing_id = existing_id or (td_to_id.get(td) if td else None)
        existing_id = existing_id or (url_to_id.get(url_key) if url_key else None)
        if existing_id:
            by_id[existing_id], _ = _merge_preserving_rich_fields(by_id[existing_id], normalized, now_iso)
            if td:
                td_to_id.setdefault(td, existing_id)
            if url_key:
                url_to_id[url_key] = existing_id
            if doi_key:
                doi_to_id[doi_key] = existing_id
            continue
        by_id[iid] = normalized
        if td:
            td_to_id[td] = iid
        if url_key:
            url_to_id[url_key] = iid
        if doi_key:
            doi_to_id[doi_key] = iid
        order_ids.append(iid)

    manual_raw = _load_json_list(MANUAL_CONTRIBUTIONS_FILE)
    for m_entry in manual_raw:
        proc = process_raw_item(
            m_entry,
            {"id": "manual_studio", "name": "Contribution manuelle KITN", "enabled": True},
            now_iso=now_iso,
            bypass_relevance=True,
        )
        if not proc:
            continue
        proc["origine"] = "manuel"
        iid = proc["id"]
        td = _title_date_key(proc)
        url_key = _url_key(proc)
        doi_key = _doi_key(proc)
        target_id = iid if iid in by_id else (doi_to_id.get(doi_key) if doi_key else None)
        target_id = target_id or td_to_id.get(td) or (url_to_id.get(url_key) if url_key else None)
        if target_id:
            by_id[target_id], _ = _merge_preserving_rich_fields(by_id[target_id], proc, now_iso)
            if td:
                td_to_id.setdefault(td, target_id)
            if url_key:
                url_to_id[url_key] = target_id
            if doi_key:
                doi_to_id[doi_key] = target_id
        else:
            by_id[iid] = proc
            if td:
                td_to_id[td] = iid
            if url_key:
                url_to_id[url_key] = iid
            if doi_key:
                doi_to_id[doi_key] = iid
            order_ids.append(iid)

    total_fetched = 0
    total_processed = 0
    total_added = 0
    total_updated = 0
    health_records: list[dict] = []
    statistics_series: dict[str, dict] = {}
    regional_statistics: dict[str, dict] = {}

    for src in active_sources:
        sid = str(src.get("id") or "unknown")
        fetched_count = 0
        accepted_count = 0
        statistics_count = 0
        regional_statistics_count = 0
        statistics_codes: list[str] = []
        statistics_warnings: list[str] = []
        configured_statistics_codes: list[str] = []
        missing_statistics_codes: list[str] = []
        status = "ok"
        stage = "collecte_effectuee"
        error_msg = None

        try:
            raw_items = collect_from_source(src)
            fetched_count = len(raw_items)
            total_fetched += fetched_count
            for raw in raw_items:
                if isinstance(raw, dict):
                    warnings = raw.get("statistics_collection_warnings")
                    if isinstance(warnings, list):
                        statistics_warnings.extend(str(warning) for warning in warnings if warning)
                regional_items = raw.get("regional_statistics") if isinstance(raw, dict) else None
                if isinstance(regional_items, list):
                    for regional in regional_items:
                        if not isinstance(regional, dict):
                            continue
                        regional_key = str(regional.get("series_key") or regional.get("id") or "").strip()
                        merged_regional = _merge_regional_statistics_series(
                            regional_statistics.get(regional_key), regional, now_iso
                        )
                        if merged_regional is None:
                            statistics_warnings.append(
                                f"Série régionale HCP rejetée : {regional_key or 'identifiant absent'}."
                            )
                            continue
                        regional_statistics[regional_key] = merged_regional
                        regional_statistics_count += 1

                series = raw.get("statistics_series") if isinstance(raw, dict) else None
                if isinstance(series, dict) and series.get("indicator_code"):
                    code = str(series["indicator_code"])
                    merged_series = _merge_valid_statistics_series(
                        statistics_series.get(code), series, now_iso
                    )
                    if merged_series is None:
                        statistics_warnings.append(
                            f"Série statistique {code} rejetée : unité, période ou observations non conformes."
                        )
                        continue
                    statistics_series[code] = merged_series
                    statistics_count += 1
                    statistics_codes.append(code)
            configured_statistics_codes = sorted({
                str(indicator.get("code") or "").strip()
                for indicator in (src.get("indicators") or [])
                if isinstance(indicator, dict) and str(indicator.get("code") or "").strip()
            })
            missing_statistics_codes = sorted(set(configured_statistics_codes) - set(statistics_codes))
            for missing_code in missing_statistics_codes:
                statistics_warnings.append(
                    f"{missing_code} : indicateur configuré mais aucune série collectée lors de cette exécution."
                )
            statistics_warnings = sorted(set(statistics_warnings))
            if not raw_items:
                status = "warning"
                stage = "aucun_contenu"
                error_msg = "Aucun document exploitable détecté par le collecteur."

            for raw in raw_items:
                proc = process_raw_item(raw, src, now_iso=now_iso)
                if not proc:
                    continue
                accepted_count += 1
                total_processed += 1
                iid = proc["id"]
                td = _title_date_key(proc)
                url_key = _url_key(proc)
                doi_key = _doi_key(proc)
                target_id = iid if iid in by_id else (doi_to_id.get(doi_key) if doi_key else None)
                target_id = target_id or td_to_id.get(td) or (url_to_id.get(url_key) if url_key else None)
                if target_id:
                    before_fp = _content_fingerprint(by_id[target_id])
                    by_id[target_id], _ = _merge_preserving_rich_fields(by_id[target_id], proc, now_iso)
                    if td:
                        td_to_id.setdefault(td, target_id)
                    if url_key:
                        url_to_id[url_key] = target_id
                    if doi_key:
                        doi_to_id[doi_key] = target_id
                    after_fp = _content_fingerprint(by_id[target_id])
                    if before_fp != after_fp:
                        total_updated += 1
                else:
                    by_id[iid] = proc
                    if td:
                        td_to_id[td] = iid
                    if url_key:
                        url_to_id[url_key] = iid
                    if doi_key:
                        doi_to_id[doi_key] = iid
                    order_ids.append(iid)
                    total_added += 1

            is_statistics_source = bool(
                configured_statistics_codes
                or statistics_count
                or src.get("statistics_pages")
                or src.get("statistics_url")
                or src.get("indicators")
            )

            if fetched_count > 0 and accepted_count == 0:
                if statistics_count > 0 or statistics_warnings:
                    # Statistical series are valid data outputs even when they are
                    # intentionally not indexed as documentary notices. Generic
                    # collector warnings must not be mislabeled as statistics.
                    status = "warning" if statistics_warnings else "ok"
                    stage = (
                        (
                            _statistics_warning_stage(statistics_count)
                            if is_statistics_source
                            else "collecte_partielle"
                        )
                        if statistics_warnings
                        else "series_statistiques_collectees"
                    )
                    error_msg = "; ".join(statistics_warnings[:3]) if statistics_warnings else None
                else:
                    status = "warning"
                    stage = "aucun_document_pertinent"
                    error_msg = "Des éléments ont été collectés, mais aucun n'a passé les contrôles de pertinence."

            if statistics_warnings and status == "ok":
                status = "warning"
                stage = (
                    _statistics_warning_stage(statistics_count)
                    if is_statistics_source
                    else "collecte_partielle"
                )
                error_msg = "; ".join(statistics_warnings[:3])

        except Exception as exc:
            status = "error"
            stage = "erreur_collecte"
            error_msg = str(exc)

        health_records.append({
            "source_id": sid,
            "source_name": src.get("name") or sid,
            "domain": _extract_domain(src),
            "target_space": src.get("target_space") or src.get("space") or resolve_space(str(src.get("default_doc_type") or ""), ""),
            "type": src.get("type") or "",
            "enabled": True,
            "status": status,
            "stage": stage,
            "fetched": fetched_count,
            "accepted": accepted_count,
            "statistics_configured": len(configured_statistics_codes),
            "statistics_configured_indicators": configured_statistics_codes,
            "statistics_collected": statistics_count,
            "regional_statistics_collected": regional_statistics_count,
            "statistics_indicators": sorted(set(statistics_codes)),
            "statistics_missing_indicators": missing_statistics_codes,
            "statistics_warnings": statistics_warnings,
            "error": error_msg,
            "checked_at": now_iso,
        })

    # Enrich a small batch of DOI-backed scientific records without replacing trusted fields.
    try:
        requested_enrichment_limit = int(os.environ.get("KITN_DOI_ENRICHMENT_LIMIT", "12"))
    except (TypeError, ValueError):
        requested_enrichment_limit = 12
    enrichment_limit = max(0, min(30, requested_enrichment_limit))
    enrichment_attempted = 0
    enrichment_updated = 0
    for iid in order_ids:
        if enrichment_attempted >= enrichment_limit:
            break
        item = by_id.get(iid)
        if not item:
            continue
        is_science = item.get("espace") == "science" or item.get("type_document") == "publication_scientifique"
        doi = normalize_doi(item.get("doi"))
        if not is_science or not doi:
            continue
        needs_metadata = (
            not str(item.get("resume") or "").strip()
            or not (item.get("auteurs") or [])
            or not str(item.get("revue_ou_institution") or "").strip()
            or not str(item.get("date_publication") or "").strip()
        )
        if not needs_metadata:
            continue

        last_attempt = str(item.get("metadata_enrichissement_tente_le") or "").strip()
        if last_attempt:
            try:
                last_attempt_dt = datetime.fromisoformat(last_attempt.replace("Z", "+00:00"))
                current_dt = datetime.fromisoformat(now_iso.replace("Z", "+00:00"))
                if current_dt - last_attempt_dt < timedelta(days=7):
                    continue
            except ValueError:
                pass

        enrichment_attempted += 1
        item["metadata_enrichissement_tente_le"] = now_iso
        try:
            raw_enrichment = collect_crossref_by_doi(doi)
            if not raw_enrichment:
                continue
            enrichment_source = {
                "id": "crossref_doi_enrichment",
                "name": "Crossref — enrichissement par DOI",
                "target_space": "science",
                "default_doc_type": "publication_scientifique",
                "lang_hint": item.get("langue_originale") or "en",
            }
            enriched = process_raw_item(
                raw_enrichment,
                enrichment_source,
                now_iso=now_iso,
                bypass_relevance=True,
            )
            if not enriched:
                continue
            before_fp = _content_fingerprint(item)
            merged, changed = _merge_preserving_rich_fields(item, enriched, now_iso)
            if changed:
                merged["metadata_enrichie_le"] = now_iso
                merged["metadata_source_enrichissement"] = "Crossref"
                by_id[iid] = merged
                if before_fp != _content_fingerprint(merged):
                    enrichment_updated += 1
        except Exception:
            # One missing DOI record must never stop the full collection pipeline.
            continue

    final_items = [by_id[iid] for iid in order_ids if iid in by_id]
    final_items.sort(key=lambda it: str(it.get("date_publication") or ""), reverse=True)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    index_payload = {
        "generated_at": now_iso,
        "total": len(final_items),
        "active_sources": len(active_sources),
        "fetched_in_run": total_fetched,
        "processed_in_run": total_processed,
        "added_in_run": total_added,
        "updated_in_run": total_updated,
        "doi_enrichment_attempted": enrichment_attempted,
        "doi_enrichment_updated": enrichment_updated,
        "items": final_items,
    }
    INDEX_FILE.write_text(json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    health_payload = {
        "updated_at": now_iso,
        "active_sources": len(active_sources),
        "total_fetched": total_fetched,
        "total_accepted": total_processed,
        "sources": health_records,
    }
    SOURCES_HEALTH_FILE.write_text(json.dumps(health_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _sync_public_index(SOURCES_HEALTH_FILE, PUBLIC_SOURCES_HEALTH_FILE)

    _sync_public_index(INDEX_FILE, PUBLIC_INDEX_FILE)
    if STATISTICS_FILE.exists():
        try:
            previous_statistics = json.loads(STATISTICS_FILE.read_text(encoding="utf-8"))
            for previous in previous_statistics.get("indicators", []):
                if not isinstance(previous, dict) or not previous.get("indicator_code"):
                    continue
                code = str(previous["indicator_code"])
                if _is_superseded_legacy_bam_series(previous, statistics_series):
                    continue
                if code in statistics_series:
                    # Merge the prior published history into the current collection;
                    # the new observation wins if the source revised the same period.
                    statistics_series[code] = _merge_statistics_series(
                        previous, statistics_series[code], now_iso
                    )
                else:
                    carried = _carry_forward_statistics_series(previous, now_iso)
                    if carried is not None:
                        statistics_series[code] = carried
        except (OSError, json.JSONDecodeError, AttributeError):
            pass
    statistics_series = {
        code: series for code, series in statistics_series.items()
        if _is_valid_statistics_series(series)
    }
    statistics_sources = sorted({
        str(item.get("source_name") or "")
        for item in statistics_series.values()
        if item.get("source_name")
    })
    statistics_payload = {
        "generated_at": now_iso,
        "source": "Sources officielles — " + " et ".join(statistics_sources) if statistics_sources else "Aucune source statistique disponible",
        "sources": statistics_sources,
        "indicator_count": len(statistics_series),
        "indicators": list(statistics_series.values()),
    }
    STATISTICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATISTICS_FILE.write_text(json.dumps(statistics_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _sync_public_index(STATISTICS_FILE, PUBLIC_STATISTICS_FILE)

    # Regional series are stored separately so they do not flood the national indicator dashboard.
    previous_regional: list[dict] = []
    if REGIONAL_STATISTICS_FILE.exists():
        try:
            previous_payload = json.loads(REGIONAL_STATISTICS_FILE.read_text(encoding="utf-8"))
            previous_regional = previous_payload.get("series", []) if isinstance(previous_payload, dict) else []
        except (OSError, json.JSONDecodeError, AttributeError):
            previous_regional = []

    for previous in previous_regional:
        if not isinstance(previous, dict):
            continue
        key = str(previous.get("series_key") or previous.get("id") or "").strip()
        if not key:
            continue
        if key in regional_statistics:
            merged = _merge_regional_statistics_series(previous, regional_statistics[key], now_iso)
            if merged is not None:
                regional_statistics[key] = merged
        else:
            carried = _carry_forward_regional_statistics_series(previous, now_iso)
            if carried is not None:
                regional_statistics[key] = carried

    regional_series = sorted(
        regional_statistics.values(),
        key=lambda item: (
            str(item.get("indicator_code") or ""),
            str(item.get("residence_scope") or ""),
            str(item.get("geography_code") or ""),
        ),
    )
    regional_payload = {
        "generated_at": now_iso,
        "source": "Sources officielles du HCP — EMO et indicateurs sociaux du Maroc, édition 2026",
        "series_count": len(regional_series),
        "series": regional_series,
    }
    REGIONAL_STATISTICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    REGIONAL_STATISTICS_FILE.write_text(
        json.dumps(regional_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    _sync_public_index(REGIONAL_STATISTICS_FILE, PUBLIC_REGIONAL_STATISTICS_FILE)

    # Promote the national "Ensemble" values from HCP's EMO regional tables
    # into the national dashboard. This keeps the same official source and
    # methodology while making the HCP social indicators discoverable beside
    # the other national statistics.
    promoted_hcp_count = 0
    for regional in regional_series:
        if (
            regional.get("geography_code") != "MAR"
            or regional.get("residence_scope") != "all"
        ):
            continue
        code = str(regional.get("indicator_code") or "").strip()
        raw_history = regional.get("history")
        if not code or not isinstance(raw_history, list) or not raw_history:
            continue
        history = [
            dict(point) for point in raw_history
            if isinstance(point, dict)
            and point.get("year") is not None
            and point.get("value") is not None
        ]
        if not history:
            continue
        latest = regional.get("latest") if isinstance(regional.get("latest"), dict) else history[-1]
        if latest.get("value") is None:
            # Do not promote an older observation as the current value when
            # the HCP has suppressed the latest national result.
            continue
        numeric_history = [
            point for point in history
            if isinstance(point.get("value"), (int, float))
            and math.isfinite(float(point["value"]))
        ]
        if not numeric_history:
            continue
        latest = dict(latest)
        # Do not skip an explicitly missing immediate previous period and
        # substitute an older numeric value; that would misstate the comparison.
        previous = _regional_previous_numeric_point(regional.get("previous"))
        projected = {
            "id": code,
            "indicator_code": code,
            "label_fr": regional.get("label_fr") or code,
            "label_ar": regional.get("label_ar") or regional.get("label_fr") or code,
            "description_fr": (
                f"{regional.get('label_fr') or code} — valeur nationale (ensemble), "
                "issue de l’Enquête sur la main-d’œuvre 2026 du HCP."
            ),
            "description_ar": (
                f"{regional.get('label_ar') or regional.get('label_fr') or code} — "
                "القيمة الوطنية (المجموع)، وفق بحث اليد العاملة 2026 للمندوبية السامية للتخطيط."
            ),
            "unit_fr": regional.get("unit_fr") or "%",
            "unit_ar": regional.get("unit_ar") or "%",
            "scale_divisor": 1,
            "precision": 1,
            "category": "societe_developpement_humain",
            "pole": "societe_developpement_humain",
            "frequency": regional.get("frequency") or "quarterly",
            "latest": latest,
            "previous": previous,
            "history": numeric_history,
            "source_name": regional.get("source_name") or "Haut-Commissariat au Plan — Enquête sur la main-d’œuvre",
            "source_name_ar": regional.get("source_name_ar") or "المندوبية السامية للتخطيط — بحث اليد العاملة",
            "source_url": regional.get("source_url") or "",
            "last_updated": regional.get("last_updated") or latest.get("year"),
            "last_successful_collection_at": regional.get("last_successful_collection_at") or "",
            "collection_status": regional.get("collection_status") or "carried_forward",
            "comparability_group": regional.get("comparability_group") or "HCP_EMO_2026",
            "methodology_break": bool(regional.get("methodology_break", True)),
            "methodology_note_fr": regional.get("methodology_note_fr") or "",
            "methodology_note_ar": regional.get("methodology_note_ar") or "",
        }
        statistics_series[code] = projected
        promoted_hcp_count += 1

    if promoted_hcp_count:
        statistics_sources = sorted({
            str(item.get("source_name") or "")
            for item in statistics_series.values()
            if item.get("source_name")
        })
        statistics_payload = {
            "generated_at": now_iso,
            "source": "Sources officielles — " + " et ".join(statistics_sources) if statistics_sources else "Aucune source statistique disponible",
            "sources": statistics_sources,
            "indicator_count": len(statistics_series),
            "indicators": list(statistics_series.values()),
        }
        STATISTICS_FILE.write_text(
            json.dumps(statistics_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        _sync_public_index(STATISTICS_FILE, PUBLIC_STATISTICS_FILE)

    return index_payload


if __name__ == "__main__":
    run()
