"""Read-only integrity audit for KITN search indexes.

This module intentionally does not repair, normalize, translate, validate,
archive, or publish notices. Editorial and workflow statuses are owned by
the collection pipeline and human reviewers, not by a bulk cleaner.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


IGNORED_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}


def clean_index(data: dict[str, Any]) -> dict[str, Any]:
    """Backward-compatible name: return an unchanged copy of the index.

    Kept so any existing import does not break. No field is inferred or
    overwritten, especially resume_fr, statut_validation, or statut_workflow.
    """
    copied = dict(data)
    items = data.get("items")
    if isinstance(items, list):
        copied["items"] = [dict(item) if isinstance(item, dict) else item for item in items]
    return copied


def find_index_files(root: Path | str = Path(".")) -> list[Path]:
    root = Path(root)
    matches = []
    for path in root.rglob("*.json"):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if "search-index" in path.name or "search_index" in path.name:
            matches.append(path)
    return sorted(matches)


def audit_index(data: dict[str, Any], path: Path | str = Path("<memory>")) -> dict[str, int]:
    items = data.get("items", [])
    if not isinstance(items, list):
        raise ValueError(f"{path}: 'items' must be a list")

    stats = {
        "items": len(items),
        "missing_resume_fr": 0,
        "arabic_in_resume_fr": 0,
        "missing_title": 0,
        "missing_url": 0,
        "needs_review": 0,
    }
    for item in items:
        if not isinstance(item, dict):
            stats["needs_review"] += 1
            continue
        resume_fr = item.get("resume_fr")
        if not isinstance(resume_fr, str) or not resume_fr.strip():
            stats["missing_resume_fr"] += 1
        elif any("\u0600" <= char <= "\u06ff" for char in resume_fr):
            stats["arabic_in_resume_fr"] += 1

        title = item.get("titre_original") or item.get("titre_fr") or item.get("titre") or item.get("title")
        url = item.get("url_publication") or item.get("url") or item.get("lien")
        if not isinstance(title, str) or not title.strip():
            stats["missing_title"] += 1
        if not isinstance(url, str) or not url.strip():
            stats["missing_url"] += 1

        validation = str(item.get("statut_validation", "")).strip().lower()
        workflow = str(item.get("statut_workflow", "")).strip().lower()
        if validation in {"", "a_verifier", "à vérifier"} or workflow in {"", "a_verifier", "à vérifier"}:
            stats["needs_review"] += 1
    return stats


def main() -> int:
    targets = find_index_files()
    if not targets:
        print("Aucun fichier search-index trouvé.")
        return 0

    failed = False
    print("KITN search-index audit — READ ONLY (aucune écriture)")
    for path in targets:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("la racine JSON doit être un objet")
            stats = audit_index(data, path)
            print(
                f"{path}: {stats['items']} notices | "
                f"{stats['missing_resume_fr']} sans résumé FR | "
                f"{stats['arabic_in_resume_fr']} résumé(s) FR contenant de l'arabe | "
                f"{stats['missing_title']} sans titre | "
                f"{stats['missing_url']} sans URL | "
                f"{stats['needs_review']} à vérifier"
            )
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            failed = True
            print(f"ERREUR {path}: {exc}")
    print("Audit terminé. Aucun fichier n'a été modifié.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
