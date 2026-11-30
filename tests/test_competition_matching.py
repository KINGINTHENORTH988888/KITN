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

    def test_business_administration_speciality_matches_management_profile(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade",
            "grade": "Administrateur 2ème grade",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Administration des entreprises",
        })
        self.assertEqual(result["status"], "correspondance_forte")

    def test_second_grade_administrator_without_specialty_is_review_even_if_scale_is_not_spelled_out(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade",
            "grade": "Administrateur 2ème grade",
            "administration": "Ministère X",
            "diploma": "Master",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertIn("administrateur_echelle_11", result["categories"])

    def test_dgsn_category_requires_commissaire_context(self):
        result = classify_competition_notice({
            "title": "Concours de recrutement de commissaire de police",
            "grade": "Commissaire de police",
            "administration": "Direction Générale de la Sûreté Nationale",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("commissaire_dgsn", result["categories"])

    def test_missing_diploma_or_specialty_is_review_not_strong_match(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade échelle 11",
            "grade": "Administrateur 2ème grade échelle 11",
            "administration": "Administration publique",
        })
        self.assertEqual(result["status"], "a_verifier")

    def test_conditions_keywords_do_not_substitute_for_missing_diploma_or_speciality(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade - échelle 11",
            "grade": "Administrateur 2ème grade - échelle 11",
            "administration": "Ministère X",
            "diploma": "",
            "specialty": "",
            "conditions": "Le candidat doit avoir un Master en gestion ou marketing.",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertFalse(result["eligibility_certified"])

    def test_speciality_keyword_in_conditions_cannot_fake_a_speciality_match(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade - échelle 11",
            "grade": "Administrateur 2ème grade - échelle 11",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "",
            "conditions": "Une expérience en gestion et marketing est souhaitée.",
        })
        self.assertEqual(result["status"], "a_verifier")

    def test_economics_speciality_requires_manual_equivalence_review(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade - échelle 11",
            "grade": "Administrateur 2ème grade - échelle 11",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Sciences économiques",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertIn("Spécialité proche à confirmer", " ".join(result["reasons"]))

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

    def test_dgsn_employer_alone_does_not_make_an_unrelated_job_a_commissioner_notice(self):
        result = classify_competition_notice({
            "title": "Concours de recrutement d'un technicien",
            "grade": "Technicien",
            "administration": "Direction Générale de la Sûreté Nationale",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("commissaire_dgsn", result["categories"])

    def test_first_grade_administrator_is_not_misclassified_as_scale_11(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 1er grade - échelle 12",
            "grade": "Administrateur 1er grade - échelle 12",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_commissaire_title_without_dgsn_employer_is_not_dgsn_category(self):
        result = classify_competition_notice({
            "title": "Concours de recrutement de commissaire principal",
            "grade": "Commissaire principal",
            "administration": "Administration publique",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("commissaire_dgsn", result["categories"])

    def test_first_grade_ordinal_variant_is_excluded(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 1ère grade - échelle 12",
            "grade": "Administrateur 1ère grade - échelle 12",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_explicit_non_11_scale_overrides_second_grade_assumption(self):
        result = classify_competition_notice({
            "title": "Concours administrateur 2ème grade - échelle 12",
            "grade": "Administrateur 2ème grade - échelle 12",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_scale_11_is_recognized_explicitly(self):
        result = classify_competition_notice({
            "title": "Concours administrateur - échelle 11",
            "grade": "Administrateur - échelle 11",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("administrateur_echelle_11", result["categories"])

    def test_arabic_echelle_11_administrator_and_speciality_match(self):
        result = classify_competition_notice({
            "title": "مباراة توظيف متصرف من الدرجة الثانية - السلم 11",
            "grade": "متصرف من الدرجة الثانية - السلم 11",
            "administration": "وزارة الاقتصاد والمالية",
            "diploma": "شهادة الماستر",
            "specialty": "التسيير والتسويق",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("administrateur_echelle_11", result["categories"])

    def test_arabic_first_grade_administrator_is_excluded(self):
        result = classify_competition_notice({
            "title": "مباراة توظيف متصرف من الدرجة الأولى",
            "grade": "متصرف من الدرجة الأولى",
            "administration": "وزارة X",
            "diploma": "الماستر",
            "specialty": "التسيير",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_arabic_irat_and_management_profile_are_detected(self):
        result = classify_competition_notice({
            "title": "مباراة ولوج المعهد الملكي للإدارة الترابية",
            "grade": "متدرب",
            "administration": "المعهد الملكي للإدارة الترابية",
            "diploma": "الإجازة",
            "specialty": "التدبير",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("irat", result["categories"])

    def test_arabic_dgsn_commissaire_title_is_detected(self):
        result = classify_competition_notice({
            "title": "مباراة توظيف عميد شرطة",
            "grade": "عميد شرطة",
            "administration": "المديرية العامة للأمن الوطني",
            "diploma": "الماستر",
            "specialty": "إدارة المقاولات",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("commissaire_dgsn", result["categories"])

    def test_third_grade_scale_10_administrator_is_not_echelle_11(self):
        result = classify_competition_notice({
            "title": "Administrateur 3ème grade - échelle 10",
            "grade": "Administrateur 3ème grade - échelle 10",
            "administration": "Ministère de la Santé",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_commissaire_judiciaire_is_not_a_dgsn_commissaire(self):
        result = classify_competition_notice({
            "title": "Commissaire Judiciaire 2ème grade - échelle 11",
            "grade": "Commissaire Judiciaire 2ème grade - échelle 11",
            "administration": "Ministère de la Justice",
            "diploma": "Master",
            "specialty": "Sciences juridiques",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("commissaire_dgsn", result["categories"])

    def test_arabic_second_grade_with_scale_12_is_not_scale_11(self):
        result = classify_competition_notice({
            "title": "مباراة توظيف متصرف من الدرجة الثانية - السلم 12",
            "grade": "متصرف من الدرجة الثانية - السلم 12",
            "administration": "وزارة الصحة",
            "diploma": "الماستر",
            "specialty": "التسيير",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_arabic_indic_digits_scale_12_are_not_assumed_to_be_scale_11(self):
        result = classify_competition_notice({
            "title": "مباراة توظيف متصرف من الدرجة الثانية - السلم ١٢",
            "grade": "متصرف من الدرجة الثانية - السلم ١٢",
            "administration": "وزارة الصحة",
            "diploma": "الماستر",
            "specialty": "التسيير",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_arabic_indic_digits_scale_11_are_recognized_without_grade_token(self):
        result = classify_competition_notice({
            "title": "مباراة توظيف متصرف - السلم ١١",
            "grade": "متصرف",
            "administration": "وزارة الاقتصاد والمالية",
            "diploma": "الماستر",
            "specialty": "التسيير",
        })
        self.assertEqual(result["status"], "correspondance_forte")
        self.assertIn("administrateur_echelle_11", result["categories"])

    def test_conflicting_explicit_scales_are_not_guessed_as_scale_11(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - échelle 11",
            "grade": "Administrateur 2ème grade - échelle 12",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Gestion",
        })
        self.assertEqual(result["status"], "hors_profil")
        self.assertNotIn("administrateur_echelle_11", result["categories"])

    def test_generic_administrator_without_grade_or_scale_is_not_priority_match(self):
        result = classify_competition_notice({
            "title": "Concours administrateur",
            "grade": "Administrateur",
            "administration": "Ministère X",
            "diploma": "Master",
            "specialty": "Marketing",
        })
        self.assertEqual(result["status"], "hors_profil")


    def test_missing_official_grade_or_administration_is_review_not_out_of_profile(self):
        for missing in ("grade", "administration"):
            notice = {
                "title": "Avis officiel de recrutement",
                "grade": "Administrateur 2ème grade - échelle 11",
                "administration": "Ministère X",
                "diploma": "Master",
                "specialty": "Gestion",
            }
            notice[missing] = ""
            result = classify_competition_notice(notice)
            self.assertEqual(result["status"], "a_verifier")
            self.assertFalse(result["eligibility_certified"])


    def test_marketing_speciality_without_confirmed_diploma_stays_in_manual_review(self):
        result = classify_competition_notice({
            "title": "Administrateur 2ème grade - échelle 11",
            "grade": "Administrateur 2ème grade - échelle 11",
            "administration": "Ministère de l’Agriculture",
            "diploma": "",
            "specialty": "Marketing stratégique",
        })
        self.assertEqual(result["status"], "a_verifier")
        self.assertIn("administrateur_echelle_11", result["categories"])
        self.assertIn("Spécialité compatible détectée", " ".join(result["reasons"]))
        self.assertIn("Niveau de diplôme requis non confirmé", " ".join(result["reasons"]))
        self.assertFalse(result["eligibility_certified"])


if __name__ == "__main__":
    unittest.main()
