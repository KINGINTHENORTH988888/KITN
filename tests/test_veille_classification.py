import unittest

from pipeline.run_pipeline import _apply_veille_classification, _detect_morocco_link, _score_pertinence_0_100


class VeillePertinenceScoreTests(unittest.TestCase):
    def test_internal_score_is_normalized_to_index_scale(self):
        self.assertEqual(_score_pertinence_0_100(2.0), 20.0)
        self.assertEqual(_score_pertinence_0_100(4.3), 43.0)
        self.assertEqual(_score_pertinence_0_100(0.315), 3.15)

    def test_score_is_bounded_to_zero_through_one_hundred(self):
        self.assertEqual(_score_pertinence_0_100(-2.0), 0.0)
        self.assertEqual(_score_pertinence_0_100(15.0), 100.0)




class VeilleCalculatedScoreTests(unittest.TestCase):
    def test_calculated_score_is_separate_from_preserved_legacy_score(self):
        item = {
            "id": "legacy-score-preserved",
            "espace": "veille",
            "type_document": "article_presse",
            "titre_original": "Marine Le Pen et Tebboune",
            "resume": "Relations franco-algériennes et diplomatie régionale.",
            "langue_originale": "fr",
            "score_pertinence": 90,
            "priorite_veille": "faible",
            "mots_cles": [],
        }
        result = _apply_veille_classification(
            item, is_official=False, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(result["score_pertinence"], 90)
        self.assertEqual(result["score_pertinence_calculee"], 37.5)
        self.assertEqual(result["priorite_veille"], "moyenne")


class VeilleMoroccoRelevanceTests(unittest.TestCase):
    def test_official_source_alone_does_not_make_foreign_topic_direct(self):
        self.assertEqual(_detect_morocco_link("sommet international sur la cooperation", "", True), "aucun")

    def test_official_moroccan_parliament_headline_is_direct_without_country_name(self):
        self.assertEqual(
            _detect_morocco_link(
                "la chambre des representants adopte le projet de loi de finances 2027",
                "",
                True,
            ),
            "direct",
        )


    def test_official_hcp_headline_is_direct_morocco_evidence(self):
        self.assertEqual(
            _detect_morocco_link(
                "le haut commissariat au plan et statistics denmark renforcent leur cooperation",
                "",
                True,
            ),
            "direct",
        )

    def test_hcp_name_without_official_source_is_not_assumed_moroccan(self):
        self.assertEqual(
            _detect_morocco_link(
                "le haut commissariat au plan et statistics denmark renforcent leur cooperation",
                "",
                False,
            ),
            "aucun",
        )

    def test_non_official_foreign_parliament_headline_is_not_assumed_moroccan(self):
        self.assertEqual(
            _detect_morocco_link("la chambre des representants adopte le budget", "", False),
            "aucun",
        )

    def test_official_moroccan_finance_commission_headline_is_direct(self):
        self.assertEqual(
            _detect_morocco_link(
                "la commission des finances et du developpement economique adopte les amendements du plf 2027",
                "",
                True,
            ),
            "direct",
        )

    def test_non_official_finance_commission_headline_is_not_assumed_moroccan(self):
        self.assertEqual(
            _detect_morocco_link(
                "la commission des finances et du developpement economique adopte le budget",
                "",
                False,
            ),
            "aucun",
        )

    def test_accented_official_finance_commission_headline_is_direct(self):
        self.assertEqual(
            _detect_morocco_link(
                "la commission des finances et du développement économique de la chambre des représentants adopte le PLF 2027",
                "",
                True,
            ),
            "direct",
        )

    def test_accented_official_parliament_headline_is_direct(self):
        self.assertEqual(
            _detect_morocco_link(
                "la Chambre des représentants adopte le budget",
                "",
                True,
            ),
            "direct",
        )

    def test_manual_or_non_official_foreign_topic_stays_unlinked(self):
        self.assertEqual(_detect_morocco_link("marine et tebboune", "", False), "aucun")

    def test_morocco_in_headline_is_direct(self):
        self.assertEqual(_detect_morocco_link("marche du travail au maroc", "", False), "direct")

    def test_morocco_only_in_body_is_indirect_pending_editorial_confirmation(self):
        self.assertEqual(_detect_morocco_link("sommet regional", "le maroc participe a cette rencontre", False), "indirect_comparatif")

    def test_official_source_does_not_upgrade_body_only_morocco_mention(self):
        self.assertEqual(_detect_morocco_link("sommet regional", "le maroc participe a cette rencontre", True), "indirect_comparatif")

    def test_comparative_morocco_headline_is_indirect(self):
        self.assertEqual(_detect_morocco_link("comparaison des politiques publiques au maroc", "", False), "indirect_comparatif")

    def test_international_morocco_headline_is_not_automatically_comparative(self):
        self.assertEqual(_detect_morocco_link("cooperation internationale du maroc", "", False), "direct")

    def test_arabic_morocco_headline_is_direct(self):
        self.assertEqual(_detect_morocco_link("سوق الشغل بالمغرب", "", False), "direct")


if __name__ == "__main__":
    unittest.main()
