import json
from datetime import datetime, timezone
from pathlib import Path

TARGET_PATHS = [
    Path("search-index.json"),
    Path("public/search-index.json"),
    Path("data/search-index.json"),
]
TODAY_STR = datetime.now(timezone.utc).strftime("%Y-%m-%d")


def normalize_date(raw_date: str | None) -> tuple[str | None, bool, str | None]:
    if not raw_date:
        return None, False, None
    clean = raw_date.strip()
    year_part = clean[:4]
    if year_part.isdigit() and int(year_part) > datetime.now(timezone.utc).year:
        return clean, True, "date_future_a_verifier"
    return clean, False, None


def build_resume_fr(item: dict) -> str:
    existing = (item.get("resume_fr") or "").strip()
    if existing:
        return existing
    for key in ("resume", "resume_ar", "description", "titre_fr", "titre"):
        val = (item.get(key) or "").strip()
        if val:
            return val
    return ""


def clean_index(data: dict) -> dict:
    items = data.get("items", [])
    cleaned_items = []

    for item in items:
        row = dict(item)

        date_val, is_future, anomaly_reason = normalize_date(row.get("date"))
        row["date"] = date_val
        row["date_anomalie"] = is_future
        row["date_anomalie_motif"] = anomaly_reason

        row["resume_fr"] = build_resume_fr(row)

        current_status = (row.get("statut_validation") or "").strip().lower()
        has_title = bool((row.get("titre") or row.get("titre_fr") or "").strip())
        has_url = bool((row.get("url") or row.get("lien") or "").strip())

        if current_status == "archive":
            row["statut_validation"] = "archive"
        elif is_future or not has_title or not has_url:
            row["statut_validation"] = "a_verifier"
        else:
            row["statut_validation"] = "valide"

        cleaned_items.append(row)

    data["items"] = cleaned_items
    data["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["cleaned_on"] = TODAY_STR
    data["total_items"] = len(cleaned_items)
    return data


def main() -> None:
    updated = 0
    for path in TARGET_PATHS:
        if path.exists():
            raw = json.loads(path.read_text(encoding="utf-8"))
            cleaned = clean_index(raw)
            path.write_text(
                json.dumps(cleaned, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(f"OK -> {path} ({cleaned['total_items']} items)")
            updated += 1
    if updated == 0:
        raise FileNotFoundError("Aucun fichier search-index.json trouvé dans les chemins prévus.")


if __name__ == "__main__":
    main()
