import unittest

from clean_search_index import audit_index, clean_index


class SearchIndexSafetyTests(unittest.TestCase):
    def test_clean_index_does_not_mutate_any_editorial_field(self):
        source = {
            "generated_at": "2026-12-01T00:00:00Z",
            "items": [{
                "id": "notice-1",
                "resume": "Original English abstract",
                "resume_fr": "",
                "resume_ar": "ملخص عربي",
                "statut_validation": "a_verifier",
                "statut_workflow": "a_verifier",
                "date_anomalie": True,
                "date_anomalie_motif": "date_future_a_verifier",
            }],
        }
        before = {
            "generated_at": source["generated_at"],
            "items": [dict(source["items"][0])],
        }

        result = clean_index(source)

        self.assertEqual(result, before)
        self.assertEqual(source, before)
        self.assertIsNot(result, source)
        self.assertIsNot(result["items"][0], source["items"][0])

    def test_existing_human_approval_is_never_created_or_changed(self):
        for validation, workflow in [
            ("valide", "publiee"),
            ("refuse", "archive"),
            ("a_verifier", "a_verifier"),
            ("", ""),
        ]:
            source = {
                "items": [{
                    "statut_validation": validation,
                    "statut_workflow": workflow,
                    "titre": "Titre",
                    "url": "https://example.org",
                }]
            }
            cleaned = clean_index(source)
            self.assertEqual(cleaned["items"][0]["statut_validation"], validation)
            self.assertEqual(cleaned["items"][0]["statut_workflow"], workflow)

    def test_audit_reports_missing_or_misclassified_summaries_without_repairing(self):
        source = {
            "items": [
                {"resume_fr": "", "resume": "Original", "titre": "A", "url": "https://a.example"},
                {"resume_fr": "ملخص عربي", "titre": "B", "url": "https://b.example"},
                {"resume_fr": "Résumé français", "titre": "C", "url": "https://c.example"},
            ]
        }
        before = [dict(item) for item in source["items"]]
        stats = audit_index(source)

        self.assertEqual(stats["items"], 3)
        self.assertEqual(stats["missing_resume_fr"], 1)
        self.assertEqual(stats["arabic_in_resume_fr"], 1)
        self.assertEqual(source["items"], before)


if __name__ == "__main__":
    unittest.main()
