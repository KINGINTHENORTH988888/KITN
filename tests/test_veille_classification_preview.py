import copy
import unittest

from scripts.preview_veille_classification import _classify_preview


class TestVeilleClassificationPreview(unittest.TestCase):
    def test_preview_uses_production_classifier_for_attached_arabic_preposition(self):
        item = {
            "id": "preview-arabic-1",
            "espace": "veille",
            "type_document": "article_presse",
            "titre_original": "لقاء بالرباط حول الاستثمار",
            "resume": "",
            "langue_originale": "ar",
            "source_id": "non_official_test_source",
            "lien_maroc": "indirect_comparatif",
            "origine": "collecte",
        }
        original = copy.deepcopy(item)

        result = _classify_preview(item, {}, "2026-12-13T00:00:00+00:00")

        self.assertEqual(result["changes"]["lien_maroc"]["after"], "direct")
        self.assertIn("الرباط", result["matched_morocco_markers_ar"])
        self.assertEqual(item, original, "Preview must not mutate the source index record.")

    def test_preview_does_not_infer_morocco_link_from_manual_origin_alone(self):
        item = {
            "id": "preview-manual-1",
            "espace": "veille",
            "type_document": "article_presse",
            "titre_original": "Analyse éditoriale sans marqueur géographique",
            "resume": "",
            "langue_originale": "fr",
            "source_id": "manual_studio",
            "origine": "manuel",
            "lien_maroc": "aucun",
        }

        result = _classify_preview(item, {}, "2026-12-13T00:00:00+00:00")

        self.assertNotIn("lien_maroc", result["changes"])
        self.assertEqual(
            result["lien_maroc_reason"],
            "aucune_preuve_marocaine_explicite_dans_le_texte_collecte",
        )
        self.assertTrue(result["official_source_or_manual"])

    def test_preview_uses_resume_fr_for_morocco_evidence_when_resume_is_empty(self):
        item = {
            "id": "preview-french-summary-1",
            "espace": "veille",
            "type_document": "article_presse",
            "titre_original": "Analyse institutionnelle",
            "resume": "",
            "resume_fr": "Cette analyse concerne directement le Maroc.",
            "langue_originale": "en",
            "source_id": "non_official_test_source",
            "origine": "collecte",
            "lien_maroc": "indirect_comparatif",
        }

        result = _classify_preview(item, {}, "2026-12-13T00:00:00+00:00")

        self.assertIn("maroc", result["matched_morocco_markers_fr"])
        self.assertNotIn(
            "aucune_preuve_marocaine_explicite_dans_le_texte_collecte",
            result["review_reasons"],
        )

    def test_preview_reports_unmarked_non_official_item_for_human_review(self):
        item = {
            "id": "preview-unmarked-1",
            "espace": "veille",
            "type_document": "article_presse",
            "titre_original": "Comparaison des politiques publiques",
            "resume": "",
            "langue_originale": "fr",
            "source_id": "non_official_test_source",
            "origine": "collecte",
            "lien_maroc": "indirect_comparatif",
        }

        result = _classify_preview(item, {}, "2026-12-13T00:00:00+00:00")

        self.assertTrue(result["review_required"])
        self.assertEqual(result["lien_maroc_reason"], "aucune_preuve_marocaine_explicite_dans_le_texte_collecte")


if __name__ == "__main__":
    unittest.main()
