"""Incomplete official notice metadata must never be treated as proof of ineligibility."""
from __future__ import annotations

import unittest

from pipeline.competition_matching import classify_competition_notice


class TestCompetitionMatchingCompleteness(unittest.TestCase):
    def test_missing_diploma_on_priority_notice_requires_review(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - echelle 11",
            "grade": "Administrateur 2ème grade - echelle 11",
            "administration": "Ministère de l'Intérieur",
            "diploma": "",
            "specialty": "Marketing",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertFalse(result["eligibility_certified"])

    def test_missing_specialty_on_priority_notice_requires_review(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - echelle 11",
            "grade": "Administrateur 2ème grade - echelle 11",
            "administration": "Ministère de l'Intérieur",
            "diploma": "Master",
            "specialty": "",
        })
        self.assertEqual(result["status"], "a_verifier")

    def test_missing_diploma_and_specialty_on_generic_notice_requires_review(self):
        result = classify_competition_notice({
            "title": "Technicien de 3ème grade - echelle 9",
            "grade": "Technicien de 3ème grade - echelle 9",
            "administration": "Ministère de la Santé",
            "diploma": "",
            "specialty": "",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertTrue(any("informations essentielles" in reason.lower() for reason in result["reasons"]))

    def test_placeholder_diploma_and_specialty_require_review(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - echelle 11",
            "grade": "Administrateur 2ème grade - echelle 11",
            "administration": "Ministère de l'Intérieur",
            "diploma": "Non renseigné",
            "specialty": "-",
        })
        self.assertEqual(result["status"], "a_verifier")

    def test_missing_grade_or_administration_requires_review(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - echelle 11",
            "grade": "",
            "administration": "Ministère de l'Intérieur",
            "diploma": "Master",
            "specialty": "Marketing",
        })
        self.assertEqual(result["status"], "a_verifier")

    def test_complete_unrelated_notice_can_be_out_of_profile(self):
        result = classify_competition_notice({
            "title": "Technicien de 3ème grade - echelle 9",
            "grade": "Technicien de 3ème grade - echelle 9",
            "administration": "Ministère de la Santé",
            "diploma": "Baccalauréat",
            "specialty": "Informatique",
        })
        self.assertEqual(result["status"], "hors_profil")

    def test_complete_matching_notice_is_only_a_strong_match_not_certified_eligibility(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - echelle 11",
            "grade": "Administrateur 2ème grade - echelle 11",
            "administration": "Ministère de l'Intérieur",
            "diploma": "Master",
            "specialty": "Marketing",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertFalse(result["eligibility_certified"])


if __name__ == "__main__":
    unittest.main()
