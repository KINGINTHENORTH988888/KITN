import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from pipeline.collectors import collect_hcp_labour_statistics

# One-off, read-only live check after hardening the HCP article-body parser.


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
    regional = [
        series
        for item in items
        for series in (item.get("regional_statistics") or [])
    ]
    warnings = sorted({
        warning
        for item in items
        for warning in (item.get("statistics_collection_warnings") or [])
    })

    scopes = {series.get("residence_scope") for series in regional}
    indicators = {series.get("indicator_code") for series in regional}
    regions = {series.get("geography_code") for series in regional}
    periods = {
        point.get("year")
        for series in regional
        for point in (series.get("history") or [])
    }
    actual_keys = [
        (series.get("indicator_code"), series.get("residence_scope"), series.get("geography_code"))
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
