import json
from datetime import datetime, timezone
from pathlib import Path

TODAY_STR = datetime.now(timezone.utc).strftime("%Y-%m-%d")
CURRENT_YEAR = datetime.now(timezone.utc).year


def pick_first_str(item: dict, keys: tuple[str, ...]) -> str:
    for key in keys:
        val = item.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def normalize_date(raw_date: str | None) -> tuple[str | None, bool, str | None]:
    if not raw_date:
        return None, False, None
    clean = raw_date.strip()
    if not clean:
        return None, False, None
    year_part = clean[:4]
    if year_part.isdigit() and int(year_part) > CURRENT_YEAR:
        return clean, True, "date_future_a_verifier"
    return clean, False, None


def build_resume_fr(item: dict) -> str:
    existing = pick_first_str(item, ("resume_fr", "resume_court", "resume", "resume_ar", "description"))
    if existing:
        return existing
    return pick_first_str(item, ("titre_original", "titre_fr", "titre", "title"))


def clean_index(data: dict) -> dict:
    items = data.get("items", [])
    cleaned_items = []

    for item in items:
        row = dict(item)

        raw_date = pick_first_str(row, ("date_publication", "date")) or None
        date_val, is_future, anomaly_reason = normalize_date(raw_date)
        row["date"] = date_val
        row["date_publication"] = date_val
        row["date_anomalie"] = is_future
        row["date_anomalie_motif"] = anomaly_reason

        title_val = pick_first_str(row, ("titre_original", "titre_fr", "titre", "title"))
        if title_val and not pick_first_str(row, ("titre_original",)):
            row["titre_original"] = title_val

        url_val = pick_first_str(row, ("url_publication", "url", "lien"))
        if url_val and not pick_first_str(row, ("url_publication",)):
            row["url_publication"] = url_val

        resume_val = build_resume_fr(row)
        row["resume_fr"] = resume_val
        if resume_val and not pick_first_str(row, ("resume_court",)):
            row["resume_court"] = resume_val

        current_validation = pick_first_str(row, ("statut_validation",)).lower()
        current_workflow = pick_first_str(row, ("statut_workflow",)).lower()
        has_title = bool(title_val)
        has_url = bool(url_val)

        if current_validation == "archive" or current_workflow == "archive":
            row["statut_validation"] = "archive"
            row["statut_workflow"] = "a_verifier"
        elif is_future or not has_title or not has_url:
            row["statut_validation"] = "a_verifier"
            row["statut_workflow"] = "a_verifier"
        else:
            row["statut_validation"] = "valide"
            if current_workflow not in ("verifiee", "publiee"):
                row["statut_workflow"] = "verifiee"

        cleaned_items.append(row)

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["items"] = cleaned_items
    data["generated_at"] = now_iso
    data["updated_at"] = now_iso
    data["cleaned_on"] = TODAY_STR
    data["total_items"] = len(cleaned_items)
    data["total"] = len(cleaned_items)
    return data


def find_index_files() -> list[Path]:
    ignore_dirs = {".git", "node_modules", ".venv", "venv", "__pycache__"}
    matches: list[Path] = []
    for path in Path(".").rglob("*.json"):
        if any(part in ignore_dirs for part in path.parts):
            continue
        if "search-index" in path.name or "search_index" in path.name:
            matches.append(path)
    return matches


def main() -> None:
    targets = find_index_files()
    if not targets:
        print("Aucun fichier search-index trouvé dans le dépôt.")
        return

    for path in targets:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and isinstance(raw.get("items"), list):
            cleaned = clean_index(raw)
            path.write_text(
                json.dumps(cleaned, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(f"OK -> {path} ({cleaned['total_items']} items)")


if __name__ == "__main__":
    main()
