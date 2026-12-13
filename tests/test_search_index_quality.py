import json
import unittest
from datetime import date
from pathlib import Path

from scripts.validate_search_index import (
    DATA_FILE,
    PUBLIC_FILE,
    validate_public_mirror,
    validate_search_index,
)


class SearchIndexQualityTests(unittest.TestCase):
    def test_published_search_index_passes_quality_validation(self):
        index = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        snapshot_date = date.fromisoformat(index["generated_at"][:10])
        self.assertEqual(validate_search_index(index, today=snapshot_date), [])

    def test_published_search_index_has_byte_identical_public_mirror(self):
        self.assertEqual(validate_public_mirror(DATA_FILE, PUBLIC_FILE), [])

    def test_rejects_future_publication_date_without_review_flag(self):
        item = {
            "id": "future", "titre_original": "Future item", "source_id": "source",
            "source_nom": "Source", "pole": "institutions_gouvernance",
            "url_publication": "https://example.org/item",
            "confiance_classification": "moyen", "classification_statut": "classement_etaye", "date_publication": "2027-01-15",
            "date_anomalie": False, "date_statut": "valide",
        }
        errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
        self.assertTrue(any("future publication date is not flagged" in error for error in errors))

    def test_allows_internal_manual_studio_records_without_public_url(self):
        item = {
            "id": "manual", "titre_original": "Internal document", "source_id": "manual_studio",
            "source_nom": "KITN Studio", "pole": "institutions_gouvernance",
            "url_publication": None, "confiance_classification": "eleve", "classification_statut": "classement_etaye", "date_anomalie": False,
        }
        self.assertEqual(validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28)), [])

    def test_rejects_duplicate_ids_dois_and_urls(self):
        base = {
            "id": "duplicate", "titre_original": "Document", "source_id": "source",
            "source_nom": "Source", "pole": "institutions_gouvernance",
            "url_publication": "https://example.org/item", "doi": "10.1000/example",
            "confiance_classification": "moyen", "classification_statut": "classement_etaye", "date_anomalie": False,
        }
        errors = validate_search_index({"total": 2, "items": [base, dict(base)]}, today=date(2026, 11, 28))
        self.assertTrue(any("id is duplicated" in error for error in errors))
        self.assertTrue(any("doi is duplicated" in error for error in errors))
        self.assertTrue(any("url_publication is duplicated" in error for error in errors))

    def test_rejects_unhashable_confidence_values_without_crashing(self):
        for invalid in ([], {}, True, 1):
            item = {
                "id": "confidence", "titre_original": "Document", "source_id": "source",
                "source_nom": "Source", "pole": "institutions_gouvernance",
                "url_publication": "https://example.org/item",
                "confiance_classification": invalid, "classification_statut": "classement_etaye", "date_anomalie": False,
            }
            errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
            self.assertTrue(any("confiance_classification is invalid" in error for error in errors))

    def test_rejects_malformed_url_without_crashing(self):
        item = {
            "id": "malformed-url", "titre_original": "Document", "source_id": "source",
            "source_nom": "Source", "pole": "institutions_gouvernance",
            "url_publication": "https://[invalid", "confiance_classification": "moyen", "classification_statut": "classement_etaye",
            "date_anomalie": False,
        }
        errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
        self.assertTrue(any("absolute HTTP(S) URL" in error for error in errors))

    def test_rejects_trailing_garbage_in_date(self):
        for invalid in ("2026-01-01garbage", "2026-01-01T12:30:00Zjunk", "2026-13"):
            item = {
                "id": "bad-date", "titre_original": "Document", "source_id": "source",
                "source_nom": "Source", "pole": "institutions_gouvernance",
                "url_publication": "https://example.org/item",
                "confiance_classification": "moyen", "classification_statut": "classement_etaye", "date_publication": invalid,
                "date_anomalie": False,
            }
            errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
            self.assertTrue(any("date_publication is invalid" in error for error in errors), msg=invalid)

    def test_accepts_supported_date_precision(self):
        for valid in ("2026", "2026-11", "2026-11-28", "2026-11-28T12:30:00Z", "2026-11-28T12:30:00+14:00"):
            item = {
                "id": "valid-date", "titre_original": "Document", "source_id": "source",
                "source_nom": "Source", "pole": "institutions_gouvernance",
                "url_publication": "https://example.org/item",
                "confiance_classification": "moyen", "classification_statut": "classement_etaye", "date_publication": valid,
                "date_anomalie": False,
            }
            errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
            self.assertFalse(any("date_publication is invalid" in error for error in errors), msg=valid)

    def test_rejects_timezone_naive_and_out_of_range_timestamp_offsets(self):
        for invalid in ("2026-11-28T12:30:00", "2026-11-28T12:30:00+14:30", "2026-11-28T12:30:00+25:00"):
            item = {
                "id": "bad-timestamp", "titre_original": "Document", "source_id": "source",
                "source_nom": "Source", "pole": "institutions_gouvernance",
                "url_publication": "https://example.org/item",
                "confiance_classification": "moyen", "classification_statut": "classement_etaye", "date_publication": invalid,
                "date_anomalie": False,
            }
            errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
            self.assertTrue(any("date_publication is invalid" in error for error in errors), msg=invalid)

    def test_rejects_timestamp_without_seconds(self):
        item = {
            "id": "short-timestamp", "titre_original": "Document", "source_id": "source",
            "source_nom": "Source", "pole": "institutions_gouvernance",
            "url_publication": "https://example.org/item",
            "confiance_classification": "moyen", "classification_statut": "classement_etaye", "date_publication": "2026-11-28T12:30Z",
            "date_anomalie": False,
        }
        errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
        self.assertTrue(any("date_publication is invalid" in error for error in errors))



    def test_rejects_classification_status_inconsistent_with_low_confidence(self):
        item = {
            "id": "classification-status", "titre_original": "Document",
            "source_id": "source", "source_nom": "Source",
            "pole": "institutions_gouvernance",
            "url_publication": "https://example.org/item",
            "confiance_classification": "faible",
            "classification_statut": "classement_etaye",
            "date_anomalie": False,
        }
        errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
        self.assertTrue(any("classification_statut does not match" in error for error in errors))


    def test_rejects_malformed_classification_status_without_crashing(self):
        for invalid in ([], {}, True, 1):
            item = {
                "id": "bad-classification-status", "titre_original": "Document",
                "source_id": "source", "source_nom": "Source",
                "pole": "institutions_gouvernance",
                "url_publication": "https://example.org/item",
                "confiance_classification": "moyen",
                "classification_statut": invalid,
                "date_anomalie": False,
            }
            errors = validate_search_index({"total": 1, "items": [item]}, today=date(2026, 11, 28))
            self.assertTrue(any("classification_statut is invalid" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
