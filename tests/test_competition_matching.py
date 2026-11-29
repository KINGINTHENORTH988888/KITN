"""Tests for conservative profile matching of Emploi Public notices."""
import unittest

from pipeline.competition_matching import classify_competition_notice


class TestCompetitionMatching(unittest.TestCase):
    def test_admin_echelle_11_with_management_master_is_strong_match(self):
        result = classify_competition_notice({
            "title": "Concours de recrutement d'administrateur 2ème grade - échelle 11",
            "grade": "Administrateur 2ème grade - échelle 11",
            "administration": "Ministère de l'Économie et des Finances",
            "diploma": "Master ou diplôme reconnu équivalent",
            "specialty": "Gestion, marketing, management ou économie",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("administrateur_echelle_11", result["categories"])
        self.assertFalse(result["eligibility_certified"])

    def test_missing_diploma_or_specialty_is_review_not_strong_match(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade échelle 11",
            "grade": "Administrateur 2ème grade échelle 11",
            "administration": "Administration publique",
        })
        self.assertEqual(result["status"], "a_verifier")

    def test_unrelated_specialty_is_out_of_profile(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade échelle 11",
            "grade": "Administrateur 2ème grade échelle 11",
            "administration": "Administration publique",
            "diploma": "Master",
            "specialty": "Génie civil et hydraulique",
        })
        self.assertEqual(result["status"], "hors_profil")

    def test_irat_is_detected_as_recruitment_category(self):
        result = classify_competition_notice({
            "title": "Concours de recrutement à l'Institut Royal de l'Administration Territoriale",
            "grade": "Cadre territorial",
            "administration": "IRAT",
            "diploma": "Master",
            "specialty": "",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertIn("irat", result["categories"])

    def test_generic_administrator_without_grade_or_scale_is_not_priority_match(self):
        result = classify_competition_notice({
            "title": "Concours administrateur",
            "grade": "Administrateur",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Marketing",
        })
        self.assertEqual(result["status"], "hors_profil")


if __name__ == "__main__":
    unittest.main()
