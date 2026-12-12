import copy
import json
import unittest
from datetime import date

from scripts.audit_editorial_quality import audit_editorial_quality


class EditorialQualityAuditTests(unittest.TestCase):
    def test_audit_counts_gaps_without_mutating_index(self):
        index = {
            "items": [
                {
                    "id": "future",
                    "titre_original": "Future research",
                    "type_document": "publication_scientifique",
                    "date_publication": "2027-02-01",
                    "date_statut": "date_future_a_verifier",
                    "date_anomalie": True,
                    "doi": None,
                    "resume_fr": "",
                    "resume_traduction_statut": "absente",
                    "pole": "recherche_scientifique",
                    "lien_maroc": "direct",
                },
                {
                    "id": "missing",
                    "titre_original": "Missing metadata",
                    "type_document": "publication_scientifique",
                    "date_publication": "",
                    "date_statut": "date_manquante",
                    "date_anomalie": False,
                    "doi": "",
                    "resume_fr": "Résumé français",
                    "pole": "",
                    "lien_maroc": "",
                },
            ]
        }
        before = copy.deepcopy(index)

        report = audit_editorial_quality(index, today=date(2026, 12, 12))

        self.assertEqual(index, before)
        self.assertEqual(report["total_items"], 2)
        self.assertEqual(report["scientific_items"], 2)
        self.assertEqual(report["date_quality"]["future_or_flagged"], 1)
        self.assertEqual(report["date_quality"]["missing"], 1)
        self.assertEqual(report["doi_quality"]["scientific_missing_doi"], 2)
        self.assertEqual(report["summary_quality"]["missing_resume_fr"], 1)
        self.assertEqual(report["classification_quality"]["missing_pole"], 1)
        self.assertEqual(report["classification_quality"]["missing_lien_maroc"], 1)

    def test_audit_reports_current_index_without_changing_it(self):
        from scripts.audit_editorial_quality import INDEX_FILE

        index = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        before = copy.deepcopy(index)
        report = audit_editorial_quality(index, today=date(2026, 12, 12))

        self.assertEqual(index, before)
        self.assertEqual(report["total_items"], len(index["items"]))
        self.assertGreater(report["doi_quality"]["scientific_total"], 0)
        self.assertIn("pole_distribution", report["classification_quality"])


if __name__ == "__main__":
    unittest.main()
