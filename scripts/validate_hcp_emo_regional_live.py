import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

from pipeline.collectors import collect_hcp_labour_statistics

# One-off, read-only live check after hardening the HCP article-body parser.


def _is_finite_number(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _write_regional_dataset(payload: dict, output_paths: tuple[Path, ...]) -> None:
    """Write a validated live snapshot only when explicitly requested."""
    serialized = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    for output_path in output_paths:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(serialized, encoding="utf-8")
        print("HCP REGIONAL DATASET WRITTEN:", output_path, "| bytes:", output_path.stat().st_size)


def main(*, write_output: bool = False) -> None:
    sources = json.loads(Path("data/sources.json").read_text(encoding="utf-8"))
    source = next(item for item in sources if item.get("id") == "hcp_labour_statistics")

    items = collect_hcp_labour_statistics(source)
    if not isinstance(items, list):
        raise SystemExit("The HCP labour collector must return a list of result objects")

    regional = []
    collected_warnings = []
    for item_index, item in enumerate(items):
        if not isinstance(item, dict):
            raise SystemExit(f"HCP labour result[{item_index}] must be an object")
        item_series = item.get("regional_statistics") or []
        if not isinstance(item_series, list):
            raise SystemExit(
                f"HCP labour result[{item_index}].regional_statistics must be a list"
            )
        regional.extend(item_series)

        item_warnings = item.get("statistics_collection_warnings") or []
        if not isinstance(item_warnings, list):
            raise SystemExit(
                f"HCP labour result[{item_index}].statistics_collection_warnings must be a list"
            )
        for warning_index, warning in enumerate(item_warnings):
            if not isinstance(warning, str) or not warning.strip():
                raise SystemExit(
                    "HCP labour result"
                    f"[{item_index}].statistics_collection_warnings[{warning_index}] "
                    "must be a non-empty string"
                )
            collected_warnings.append(warning)

    warnings = sorted(set(collected_warnings))

    # Treat collector output as untrusted: malformed values must fail closed,
    # not crash while building sets or accidentally reach the writer.
    if any(not isinstance(series, dict) for series in regional):
        raise SystemExit("The HCP regional collector returned a non-object series")

    for index, series in enumerate(regional):
        for field in ("indicator_code", "residence_scope", "geography_code"):
            value = series.get(field)
            if not isinstance(value, str) or not value.strip():
                raise SystemExit(f"HCP regional series[{index}].{field} must be a non-empty string")

        history = series.get("history")
        if not isinstance(history, list) or not history:
            raise SystemExit(f"HCP regional series[{index}].history must be a non-empty list")
        period_keys = []
        for point_index, point in enumerate(history):
            if not isinstance(point, dict):
                raise SystemExit(
                    f"HCP regional series[{index}].history[{point_index}] must be an object"
                )
            year = point.get("year")
            if not isinstance(year, str) or not year.strip():
                raise SystemExit(
                    f"HCP regional series[{index}].history[{point_index}].year must be a non-empty string"
                )
            period_match = re.fullmatch(r"T([1-4])/(20\d{2})", year)
            if not period_match:
                raise SystemExit(
                    f"HCP regional series[{index}].history[{point_index}].year has an invalid quarter"
                )
            period_keys.append((int(period_match.group(2)), int(period_match.group(1))))
            quality_flag = point.get("quality_flag")
            if not isinstance(quality_flag, str) or quality_flag not in {
                "standard", "medium_significance", "not_available", "insufficient_significance"
            }:
                raise SystemExit(
                    f"HCP regional series[{index}].history[{point_index}].quality_flag is invalid"
                )
            value = point.get("value")
            if value is not None and not _is_finite_number(value):
                raise SystemExit(
                    f"HCP regional series[{index}].history[{point_index}].value "
                    "must be a finite number or null"
                )
        if len(period_keys) != len(set(period_keys)) or period_keys != sorted(period_keys):
            raise SystemExit(
                f"HCP regional series[{index}].history periods must be unique and chronological"
            )
        latest = series.get("latest")
        if not isinstance(latest, dict) or latest != history[-1]:
            raise SystemExit(
                f"HCP regional series[{index}].latest must match its final history observation"
            )

    scopes = {series["residence_scope"] for series in regional}
    indicators = {series["indicator_code"] for series in regional}
    regions = {series["geography_code"] for series in regional}
    periods = {
        point["year"]
        for series in regional
        for point in series["history"]
    }
    actual_keys = [
        (series["indicator_code"], series["residence_scope"], series["geography_code"])
        for series in regional
    ]
    expected_keys = {
        (indicator, scope, region)
        for indicator in indicators
        for scope in scopes
        for region in regions
    }
    duplicate_keys = len(actual_keys) != len(set(actual_keys))
    missing_keys = expected_keys - set(actual_keys)
    unexpected_keys = set(actual_keys) - expected_keys

    print("HCP NATIONAL ITEMS:", len(items))
    print("HCP REGIONAL SERIES:", len(regional))
    print("HCP REGIONAL SCOPES:", sorted(scopes))
    print("HCP REGIONAL INDICATORS:", len(indicators))
    print("HCP GEOGRAPHIES:", len(regions))
    print("HCP PERIODS:", sorted(periods))
    print("HCP WARNINGS:", warnings)

    if len(regional) != 234:
        raise SystemExit(f"Expected 234 regional series from the current PDF, received {len(regional)}")
    if scopes != {"all", "urban", "rural"} or len(indicators) != 6 or len(regions) != 13:
        raise SystemExit("The regional PDF extraction is incomplete or has an unexpected structure")
    if periods != {"T1/2026", "T2/2026", "T3/2026"}:
        raise SystemExit(f"Unexpected periods: {sorted(periods)}")
    if warnings:
        raise SystemExit("The HCP collector reported warnings during the live validation")
    if duplicate_keys or missing_keys or unexpected_keys:
        raise SystemExit(
            "The HCP regional dataset does not contain exactly one row for every "
            "indicator/scope/region combination "
            f"(duplicates={duplicate_keys}, missing={len(missing_keys)}, unexpected={len(unexpected_keys)})."
        )

    sample = next(
        series for series in regional
        if series.get("indicator_code") == "HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT"
        and series.get("residence_scope") == "all"
        and series.get("geography_code") == "DAKHLA_OUED_ED_DAHAB"
    )
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    regional_series = []
    for item in regional:
        series = dict(item)
        series["last_successful_collection_at"] = collected_at
        series["collection_status"] = "collected"
        regional_series.append(series)
    regional_series.sort(key=lambda item: (
        str(item.get("indicator_code") or ""),
        str(item.get("residence_scope") or ""),
        str(item.get("geography_code") or ""),
    ))
    payload = {
        "generated_at": collected_at,
        "source": "Haut-Commissariat au Plan — Enquête sur la main-d’œuvre",
        "series_count": len(regional_series),
        "series": regional_series,
    }
    if write_output:
        _write_regional_dataset(
            payload,
            (
                Path("data/regional-statistics.json"),
                Path("public/data/regional-statistics.json"),
            ),
        )
    else:
        print("HCP REGIONAL DATASET: validation only; no repository files modified.")

    print("SAMPLE DAKHLA STRICT UNEMPLOYMENT:", sample.get("latest"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate the live HCP EMO regional PDF.")
    parser.add_argument(
        "--write",
        action="store_true",
        help="Write the validated dataset to data/ and public/data/ (disabled by default).",
    )
    args = parser.parse_args()
    main(write_output=args.write)
