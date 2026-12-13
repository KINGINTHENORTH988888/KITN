import unittest
from unittest.mock import patch

from pipeline.collectors import _extract_date_hint, collect_html_links
from pipeline.run_pipeline import _apply_veille_classification, _clear_generic_summary_placeholders


class Lot4DataQualityRegressionTests(unittest.TestCase):
    def test_title_year_is_not_mistaken_for_publication_date(self):
        self.assertIsNone(
            _extract_date_hint(
                "La Chambre adopte le Projet de Loi de Finances 2027",
                "https://example.ma/actualites/plf-2027",
            )
        )
        self.assertEqual(
            _extract_date_hint("Publié le 12/12/2026", "https://example.ma/actualites"),
            "2026-12-12",
        )
        self.assertEqual(
            _extract_date_hint("Publication mensuelle", "https://example.ma/2026/12/12/publication"),
            "2026-12-12",
        )

    def test_html_link_collector_does_not_fabricate_an_abstract_or_date(self):
        listing = '<a href="/actualites/plf-2027">Projet de Loi de Finances 2027</a>'
        source = {
            "id": "mef_quality_test",
            "name": "Ministère de l'Économie et des Finances",
            "url": "https://example.ma/actualites",
            "type": "html_links",
            "include_title_tokens": ["projet de loi"],
            "max_items": 5,
            "fetch_details": False,
            "lang_hint": "fr",
            "default_doc_type": "rapport_institutionnel",
        }
        with patch("pipeline.collectors._fetch_text", return_value=listing):
            items = collect_html_links(source)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["abstract"], "")
        self.assertIsNone(items[0]["published_date"])

    def test_generic_summary_placeholders_are_cleared_with_audit_marker(self):
        item = {
            "id": "kitn_test_placeholder",
            "titre_original": "Notice importante",
            "resume": "Notice documentaire référencée par HCP. Consulter la page institutionnelle.",
            "resume_fr": "Notice documentaire référencée par HCP. Consulter la page institutionnelle.",
            "resume_court": "Publication ou donnée statistique du Haut-Commissariat au Plan (HCP) : Notice importante.",
            "resume_traduction_statut": "original_fr",
            "statut_validation": "a_verifier",
            "url_publication": "https://example.ma/document",
        }
        changed = _clear_generic_summary_placeholders(item)
        self.assertTrue(changed)
        self.assertEqual(item["resume"], "")
        self.assertEqual(item["resume_fr"], "")
        self.assertEqual(item["resume_court"], "")
        self.assertEqual(item["resume_traduction_statut"], "absente")
        self.assertEqual(item["resume_qualite_statut"], "placeholder_rejete")
        self.assertEqual(item["resume_qualite_motif"], "texte_generique_collecteur")
        self.assertEqual(item["statut_validation"], "a_verifier")
        self.assertEqual(item["url_publication"], "https://example.ma/document")
        self.assertFalse(_clear_generic_summary_placeholders(item))

    def test_real_summary_is_never_cleared(self):
        item = {
            "resume": "Le rapport présente les résultats de l'enquête nationale.",
            "resume_fr": "Le rapport présente les résultats de l'enquête nationale.",
            "resume_court": "Résultats de l'enquête nationale.",
            "resume_traduction_statut": "original_fr",
        }
        before = dict(item)
        self.assertFalse(_clear_generic_summary_placeholders(item))
        self.assertEqual(item, before)

    def test_security_classification_uses_canonical_seven_domain_id(self):
        item = {
            "id": "kitn_test_security",
            "titre_original": "Le ministère de l'Intérieur annonce une réforme de la sécurité publique au Maroc",
            "resume": "La protection civile et la gestion des crises sont concernées.",
            "resume_fr": "La protection civile et la gestion des crises sont concernées.",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "interieur_securite",
            "lien_maroc": "direct",
        }
        _apply_veille_classification(item, is_official=True, now_iso="2026-12-13T00:00:00Z")
        self.assertEqual(item["pole"], "securite_affaires_interieures")


if __name__ == "__main__":
    unittest.main()
