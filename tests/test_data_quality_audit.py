import unittest

from scripts.audit_data_quality import audit_items


class AuditDataQualityTests(unittest.TestCase):
    def test_reports_empty_and_generic_summaries_separately(self):
        items = [
            {"id": "a", "espace": "veille", "titre_original": "Titre A", "resume_fr": ""},
            {"id": "b", "espace": "veille", "titre_original": "Titre B", "resume_fr": "Notice documentaire référencée par HCP. Consulter la page."},
            {"id": "c", "espace": "veille", "titre_original": "Titre C", "resume_fr": "Résumé éditorial suffisamment détaillé.", "pole": "institutions_gouvernance", "lien_maroc": "direct"},
        ]
        report = audit_items(items)
        self.assertEqual(report["by_space"]["veille"]["total"], 3)
        self.assertEqual(report["by_space"]["veille"]["resume_fr_empty"], 1)
        self.assertEqual(report["by_space"]["veille"]["resume_fr_generic_placeholder"], 1)
        self.assertEqual(report["totals"]["veille_pole_outside_canonical_taxonomy"], 2)

    def test_recognises_hcp_title_metadata_as_generic_not_a_summary(self):
        items = [{
            "id": "hcp",
            "espace": "science",
            "titre_original": "L'indice des prix du mois",
            "langue_originale": "fr",
            "resume": "Publication ou donnée statistique du Haut-Commissariat au Plan (HCP): L'indice des prix du mois.",
            "resume_fr": "Publication ou donnée statistique du Haut-Commissariat au Plan (HCP) : L'indice des prix du mois.",
        }]
        report = audit_items(items)
        self.assertEqual(report["totals"]["resume_fr_generic_placeholder"], 1)
        self.assertEqual(report["totals"]["resume_original_available"], 1)

    def test_recognises_canonical_veille_poles_and_link_values(self):
        items = [{
            "id": "a",
            "espace": "veille",
            "pole": "securite_affaires_interieures",
            "lien_maroc": "indirect_comparatif",
            "titre_original": "Sécurité publique au Maroc",
            "resume_fr": "Une synthèse éditoriale complète sur la sécurité publique au Maroc.",
        }]
        report = audit_items(items)
        self.assertEqual(report["totals"]["pole_missing"], 0)
        self.assertEqual(report["totals"]["veille_pole_outside_canonical_taxonomy"], 0)
        self.assertEqual(report["totals"]["lien_maroc_missing"], 0)
        self.assertEqual(report["totals"]["lien_maroc_invalid"], 0)

    def test_detects_duplicate_urls_dois_and_similar_event_candidates(self):
        items = [
            {"id": "a", "espace": "veille", "titre_original": "Le gouvernement annonce une réforme importante", "url_publication": "https://example.ma/a", "doi": "10.1234/abc", "date_publication": "2026-12-01"},
            {"id": "b", "espace": "veille", "titre_original": "Le gouvernement annonce une réforme importante", "url_publication": "https://example.ma/b", "doi": "10.1234/def", "date_publication": "2026-12-01"},
            {"id": "c", "espace": "science", "titre_original": "Étude scientifique", "url_publication": "https://example.ma/a/", "doi": "https://doi.org/10.1234/abc"},
        ]
        report = audit_items(items)
        self.assertEqual(len(report["duplicates"]["urls"]), 1)
        self.assertEqual(len(report["duplicates"]["dois"]), 1)
        self.assertEqual(len(report["duplicates"]["exact_titles_in_veille"]), 1)
        self.assertEqual(len(report["duplicates"]["similar_title_candidates_in_veille"]), 0)

    def test_url_duplicates_ignore_tracking_parameters_and_query_order(self):
        items = [
            {
                "id": "tracked",
                "espace": "veille",
                "url_publication": "https://example.ma/story/?utm_source=newsletter&b=2&a=1#top",
            },
            {
                "id": "canonical",
                "espace": "veille",
                "url_publication": "https://example.ma/story?a=1&b=2",
            },
        ]
        report = audit_items(items)
        self.assertEqual(len(report["duplicates"]["urls"]), 1)
        self.assertEqual(report["duplicates"]["urls"][0]["ids"], ["tracked", "canonical"])

    def test_url_normalization_preserves_content_selecting_query_parameters(self):
        items = [
            {"id": "page-a", "url_publication": "https://example.ma/search?q=morocco"},
            {"id": "page-b", "url_publication": "https://example.ma/search?q=policy"},
        ]
        report = audit_items(items)
        self.assertEqual(report["duplicates"]["urls"], [])

    def test_distinguishes_missing_french_translation_from_missing_original_summary(self):
        items = [{
            "id": "arabic",
            "espace": "veille",
            "titre_original": "عنوان حول المغرب",
            "langue_originale": "ar",
            "resume": "ملخص أصلي باللغة العربية حول الموضوع.",
            "resume_fr": "",
        }]
        report = audit_items(items)
        veille = report["by_space"]["veille"]
        self.assertEqual(veille["resume_fr_empty"], 1)
        self.assertEqual(veille["resume_original_available"], 1)
        self.assertEqual(veille["resume_original_non_french_available"], 1)
        self.assertEqual(veille["resume_fr_missing_with_original"], 1)
        self.assertEqual(veille["resume_original_empty"], 0)

    def test_permanent_pages_are_not_counted_as_missing_publication_dates(self):
        items = [{
            "id": "page",
            "espace": "veille",
            "titre_original": "Biographie institutionnelle",
            "date_statut": "non_applicable",
            "nature_contenu": "page_permanente",
        }]
        report = audit_items(items)
        self.assertEqual(report["totals"]["date_missing"], 0)
        self.assertEqual(report["totals"]["date_non_applicable"], 1)
        self.assertEqual(report["by_space"]["veille"]["date_missing"], 0)

    def test_scientific_doi_audit_excludes_statistics_and_institutional_pages(self):
        items = [
            {"id": "paper", "espace": "science", "type_document": "publication_scientifique", "doi": ""},
            {"id": "dataset", "espace": "science", "type_document": "statistique", "doi": ""},
            {"id": "page", "espace": "science", "type_document": "page_institutionnelle", "doi": ""},
        ]
        report = audit_items(items)
        self.assertEqual(report["totals"]["science_doi_missing"], 1)
        self.assertEqual(report["totals"]["science_non_publication_doi_not_applicable"], 2)

    def test_audit_does_not_mutate_input_records(self):
        item = {"id": "a", "espace": "veille", "titre_original": "Titre", "resume_fr": ""}
        before = dict(item)
        audit_items([item])
        self.assertEqual(item, before)

    def test_missing_dates_and_dois_are_scoped_and_counted(self):
        items = [
            {"id": "a", "espace": "veille", "titre_original": "Article", "date_publication": None},
            {"id": "b", "espace": "science", "type_document": "publication_scientifique", "titre_original": "Publication", "doi": ""},
        ]
        report = audit_items(items)
        self.assertEqual(report["totals"]["date_missing"], 2)
        self.assertEqual(report["totals"]["science_doi_missing"], 1)
        self.assertEqual(report["by_space"]["veille"]["date_missing"], 1)

    def test_missing_ids_are_not_counted_as_duplicate_ids(self):
        items = [
            {"id": "same", "espace": "veille"},
            {"id": "same", "espace": "veille"},
            {"espace": "veille"},
        ]
        report = audit_items(items)
        self.assertEqual(report["totals"]["duplicate_ids"], 1)
        self.assertEqual(report["totals"]["missing_ids"], 1)
        self.assertEqual(report["duplicates"]["ids"][0]["key"], "same")

    def test_unknown_original_language_is_not_assumed_to_be_non_french(self):
        items = [{
            "id": "unknown-language",
            "espace": "veille",
            "resume": "An original summary.",
            "resume_fr": "An original summary.",
        }]
        report = audit_items(items)
        self.assertEqual(report["review_queues"]["summary_quality"], [])
        self.assertEqual(report["totals"]["resume_original_non_french_available"], 0)

    def test_review_queues_expose_dates_dois_and_summary_quality_records(self):
        items = [
            {"id": "future", "espace": "science", "source_id": "crossref", "date_publication": "2027-01-01", "date_anomalie": True, "date_statut": "date_future_a_verifier", "type_document": "publication_scientifique"},
            {"id": "missing-date", "espace": "veille", "source_id": "official", "titre_original": "Notice sans date"},
            {"id": "missing-doi", "espace": "science", "source_id": "hal", "titre_original": "Étude", "type_document": "publication_scientifique", "doi": ""},
            {"id": "empty-summary", "espace": "veille", "resume_fr": ""},
        ]
        report = audit_items(items)
        self.assertEqual(report["review_queues"]["date_anomalies"][0]["id"], "future")
        self.assertEqual(report["review_queues"]["missing_dates"][0]["id"], "missing-date")
        self.assertEqual(report["review_queues"]["scientific_publications_missing_doi"][0]["id"], "future")
        self.assertEqual(report["review_queues"]["scientific_publications_missing_doi"][1]["id"], "missing-doi")
        self.assertIn("empty-summary", [item["id"] for item in report["review_queues"]["summary_quality"]])


if __name__ == "__main__":
    unittest.main()
