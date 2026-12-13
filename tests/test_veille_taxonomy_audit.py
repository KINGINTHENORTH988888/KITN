import copy
import unittest

from scripts.audit_veille_taxonomy import audit_veille_taxonomy


class VeilleTaxonomyAuditTests(unittest.TestCase):
    def test_audit_is_read_only_and_reports_classifier_diagnostics(self):
        index = {
            "generated_at": "2026-12-12T23:01:02Z",
            "items": [
                {
                    "id": "veille-1",
                    "espace": "veille",
                    "type_document": "article_presse",
                    "titre_original": "Marine Le Pen et Tebboune : relations franco-algériennes",
                    "resume": "Marine Le Pen et Tebboune discutent des relations franco-algériennes.",
                    "langue_originale": "fr",
                    "source_id": "press",
                    "source_nom": "Presse test",
                    "pole": "institutions_gouvernance",
                    "mots_cles": [],
                    "score_pertinence": 40,
                    "priorite_veille": "faible",
                    "confiance_classification": "faible",
                    "classification_statut": "a_revoir",
                    "lien_maroc": "aucun",
                },
                {
                    "id": "science-1",
                    "espace": "science",
                    "type_document": "publication_scientifique",
                    "titre_original": "Not a Veille record",
                },
            ],
        }
        sources = [{"id": "press", "official": False}]
        before = copy.deepcopy(index)
        report = audit_veille_taxonomy(
            index, sources, now_iso="2026-12-13T00:00:00Z"
        )

        self.assertEqual(index, before)
        self.assertEqual(report["veille_total"], 1)
        self.assertEqual(report["index_total"], 2)
        self.assertFalse(report["safety"]["index_mutated"])
        self.assertEqual(report["domain_distribution_before"], {"institutions_gouvernance": 1})
        self.assertEqual(report["records"][0]["pole_after"], "relations_internationales_diplomatie")
        self.assertIn("pole", report["records"][0]["changed_fields"])

    def test_legacy_keywords_do_not_hide_missing_current_classifier_matches(self):
        index = {
            "items": [{
                "id": "veille-legacy-tags",
                "espace": "veille",
                "type_document": "article_presse",
                "titre_original": "Une exposition artistique locale",
                "resume": "Une exposition artistique locale présente plusieurs œuvres contemporaines.",
                "langue_originale": "fr",
                "source_id": "press",
                "pole": "institutions_gouvernance",
                "mots_cles": ["ancien-tag-editorial"],
            }]
        }
        report = audit_veille_taxonomy(
            index, [{"id": "press", "official": False}],
            now_iso="2026-12-13T00:00:00Z",
        )
        row = next(row for row in report["records"] if row["id"] == "veille-legacy-tags")
        self.assertEqual(row["classifier_keywords"], [])
        self.assertTrue(row["no_classifier_keyword_match"])
        self.assertEqual(report["records_without_classifier_keyword_match"], 1)


    def test_audit_does_not_inherit_legacy_score_or_confidence(self):
        index = {"items": [{
            "id": "legacy-high-score",
            "espace": "veille",
            "type_document": "article_presse",
            "titre_original": "Une actualité locale sans thème stratégique identifiable",
            "resume": "Un événement local sans lien explicite avec les domaines suivis.",
            "langue_originale": "fr",
            "source_id": "press",
            "pole": "economie_finances_publiques",
            "score_pertinence": 95,
            "priorite_veille": "faible",
            "confiance_classification": "eleve",
            "classification_statut": "classement_etaye",
            "mots_cles": ["ancien-tag-editorial"],
            "lien_maroc": "aucun",
        }]}
        report = audit_veille_taxonomy(
            index, [{"id": "press", "official": False}],
            now_iso="2026-12-13T00:00:00Z",
        )
        row = next(row for row in report["records"] if row["id"] == "legacy-high-score")
        self.assertEqual(row["confidence_after"], "faible")
        self.assertEqual(row["score_after"], 0)
        self.assertEqual(row["priority_after"], "faible")
        self.assertTrue(row["no_classifier_keyword_match"])
        self.assertEqual(row["legacy_score_gap"], 95)
        self.assertIn("legacy_score_exceeds_recomputed", row["attention_reasons"])
        self.assertTrue(row["score_priority_mismatch_before"])
        self.assertEqual(report["score_priority_mismatch_before"], 1)
        self.assertEqual(report["score_priority_mismatch_after"], 0)


    def test_audit_reports_documentary_intelligence_coverage_without_mutation(self):
        index = {"items": [
            {
                "id": "fr-rich",
                "espace": "veille",
                "type_document": "article_presse",
                "titre_original": "Le HCP publie les résultats de l'emploi",
                "resume": "Le Haut-Commissariat au Plan a publié les résultats. Le taux de chômage atteint 13,2 % au troisième trimestre.",
                "langue_originale": "fr",
                "source_id": "press",
            },
            {
                "id": "ar-short",
                "espace": "veille",
                "type_document": "article_presse",
                "titre_original": "المغرب",
                "resume": "قصير",
                "langue_originale": "ar",
                "resume_fr": "Traduction non vérifiée",
                "resume_traduction_statut": "a_verifier",
                "source_id": "press",
            },
        ]}
        before = copy.deepcopy(index)
        report = audit_veille_taxonomy(
            index, [{"id": "press", "official": False}],
            now_iso="2026-12-13T00:00:00Z",
        )
        metrics = report["documentary_intelligence"]
        self.assertEqual(index, before)
        self.assertEqual(metrics["records_with_sufficient_source_text"], 1)
        self.assertEqual(metrics["records_with_insufficient_source_text"], 1)
        self.assertEqual(metrics["short_summaries_generated"], 1)
        self.assertEqual(metrics["candidate_facts_total"], 2)
        self.assertEqual(metrics["key_numbers_total"], 1)
        self.assertEqual(metrics["records_with_institutions"], 1)
        self.assertEqual(metrics["unverified_translations_not_used_as_french"], 1)


    def test_audit_reports_similarity_candidates_without_mutating_index(self):
        items = [
            {
                "id": "similar-a",
                "espace": "veille",
                "type_document": "article_presse",
                "titre_original": "Le gouvernement annonce une réforme du marché du travail",
                "resume": "Le gouvernement annonce une réforme importante du marché du travail. Les mesures seront présentées prochainement.",
                "langue_originale": "fr",
                "date_publication": "2026-12-10",
                "pole": "emploi_travail",
                "source_id": "press",
            },
            {
                "id": "similar-b",
                "espace": "veille",
                "type_document": "article_presse",
                "titre_original": "Le gouvernement annonce la réforme du marché du travail",
                "resume": "Le gouvernement annonce la réforme du marché du travail. Les nouvelles mesures seront présentées prochainement.",
                "langue_originale": "fr",
                "date_publication": "2026-12-12",
                "pole": "emploi_travail",
                "source_id": "press",
            },
        ]
        index = {"items": items}
        before = copy.deepcopy(index)
        report = audit_veille_taxonomy(
            index, [{"id": "press", "official": False}],
            now_iso="2026-12-13T00:00:00Z",
        )
        self.assertEqual(index, before)
        self.assertEqual(report["similarity_audit"]["unique_candidate_pairs"], 1)
        self.assertEqual(report["similarity_audit"]["candidate_links_total"], 2)
        self.assertEqual(report["similarity_audit"]["records_with_candidates"], 2)

    def test_audit_ignores_non_veille_and_keeps_source_configuration_read_only(self):
        index = {"items": [{"id": "x", "espace": "science"}]}
        sources = [{"id": "source", "official": True}]
        before_sources = copy.deepcopy(sources)
        report = audit_veille_taxonomy(
            index, sources, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(report["veille_total"], 0)
        self.assertEqual(sources, before_sources)
        self.assertEqual(report["records"], [])


if __name__ == "__main__":
    unittest.main()
