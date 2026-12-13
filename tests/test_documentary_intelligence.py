import hashlib
import unittest
from pipeline.intelligence import build_documentary_intelligence

class DocumentaryIntelligenceTests(unittest.TestCase):
    def test_french_extracts_summaries_facts_numbers_and_institutions(self):
        item = {
            "titre_original": "Le HCP publie les résultats de l'emploi au Maroc",
            "resume": "Le Haut-Commissariat au Plan a publié les résultats de l'enquête. Le taux de chômage atteint 13,2 % au troisième trimestre 2026. Le gouvernement annonce une nouvelle mesure pour soutenir l'emploi.",
            "langue_originale": "fr",
        }
        result = build_documentary_intelligence(item)
        self.assertTrue(result["resume_court"].startswith("Le Haut-Commissariat"))
        self.assertEqual(result["resume_court_fr"], result["resume_court"])
        self.assertEqual(result["resume_court_langue"], "fr")
        self.assertTrue(result["faits_cles"])
        self.assertTrue(any("13,2 %" in row["valeur_extraite"] for row in result["chiffres_cles"]))
        self.assertEqual(result["institutions_mentionnees"][0]["id"], "hcp")
        self.assertEqual(result["intelligence_statut"], "a_verifier")


    def test_french_original_resume_fr_is_used_when_primary_resume_is_empty(self):
        source = "Le HCP a publié les résultats. Le taux de chômage atteint 13,2 % au troisième trimestre."
        result = build_documentary_intelligence({
            "titre_original": "Le HCP publie les résultats",
            "resume": "",
            "resume_fr": source,
            "resume_traduction_statut": "a_verifier",
            "langue_originale": "fr",
        })
        self.assertTrue(result["resume_court"].startswith("Le HCP"))
        self.assertEqual(result["resume_court_langue"], "fr")
        self.assertEqual(result["intelligence_provenance"]["champ_source"], "resume_fr")
        self.assertEqual(
            result["intelligence_source_sha256"],
            hashlib.sha256(source.encode("utf-8")).hexdigest(),
        )
        self.assertTrue(result["chiffres_cles"])

    def test_arabic_source_is_not_mislabeled_as_french(self):
        item = {
            "titre_original": "المندوبية السامية للتخطيط",
            "resume": "أعلنت المندوبية السامية للتخطيط عن نتائج جديدة لسوق الشغل بالمغرب. وبلغ معدل البطالة 13 بالمائة خلال سنة 2026.",
            "langue_originale": "ar",
        }
        result = build_documentary_intelligence(item)
        self.assertEqual(result["resume_court_langue"], "ar")
        self.assertEqual(result["resume_court_fr"], "")
        self.assertEqual(result["institutions_mentionnees"][0]["id"], "hcp")
        self.assertTrue(result["chiffres_cles"])

    def test_only_verified_translation_can_fill_french_summary(self):
        item = {
            "titre_original": "خبر",
            "resume": "أعلنت الحكومة عن برنامج جديد لدعم التشغيل بالمغرب. وسيشمل البرنامج عدة مناطق.",
            "langue_originale": "ar",
            "resume_fr": "Le gouvernement annonce un nouveau programme de soutien à l'emploi.",
            "resume_traduction_statut": "a_verifier",
        }
        self.assertEqual(build_documentary_intelligence(item)["resume_court_fr"], "")
        item["resume_traduction_statut"] = "verifiee"
        self.assertEqual(build_documentary_intelligence(item)["resume_court_fr"], "Le gouvernement annonce un nouveau programme de soutien à l'emploi.")

    def test_no_source_text_never_creates_summary_from_title(self):
        result = build_documentary_intelligence({
            "titre_original": "Le gouvernement adopte un projet de loi",
            "resume": "",
            "langue_originale": "fr",
        })
        self.assertNotIn("resume_court", result)
        self.assertNotIn("faits_cles", result)
        self.assertEqual(result["intelligence_statut"], "texte_insuffisant")


    def test_similar_titles_become_review_candidates_not_merged_records(self):
        first = {
            "id": "a", "espace": "veille", "titre_original": "Le gouvernement annonce une réforme du marché du travail",
            "date_publication": "2026-12-10", "pole": "emploi_travail",
            "url_publication": "https://example.org/a", "source_nom": "Source A",
        }
        second = {
            "id": "b", "espace": "veille", "titre_original": "Le gouvernement annonce la réforme du marché du travail",
            "date_publication": "2026-12-12", "pole": "emploi_travail",
            "url_publication": "https://example.org/b", "source_nom": "Source B",
        }
        far = {
            "id": "c", "espace": "veille", "titre_original": "Le gouvernement annonce une réforme du marché du travail",
            "date_publication": "2026-11-01", "pole": "emploi_travail",
            "url_publication": "https://example.org/c",
        }
        from pipeline.intelligence import link_similar_veille_publications
        linked = [first, second, far]
        count = link_similar_veille_publications(linked)
        self.assertEqual(count, 2)
        self.assertEqual(first["publications_similaires_auto"][0]["id"], "b")
        self.assertEqual(first["publications_similaires_auto"][0]["statut"], "candidat_a_verifier")
        self.assertEqual(second["publications_similaires_auto"][0]["id"], "a")
        self.assertEqual(far["publications_similaires_auto"], [])
        self.assertEqual(len(linked), 3)

    def test_date_anomaly_is_not_linked_as_an_event_candidate(self):
        first = {
            "id": "a", "espace": "veille", "titre_original": "Le gouvernement annonce une réforme du marché du travail",
            "date_publication": "2026-12-10", "pole": "emploi_travail",
        }
        second = {
            "id": "b", "espace": "veille", "titre_original": "Le gouvernement annonce la réforme du marché du travail",
            "date_publication": "2026-12-12", "date_anomalie": True, "pole": "emploi_travail",
        }
        from pipeline.intelligence import link_similar_veille_publications
        self.assertEqual(link_similar_veille_publications([first, second]), 0)
        self.assertEqual(first["publications_similaires_auto"], [])
        self.assertEqual(second["publications_similaires_auto"], [])

    def test_extraction_is_traceable_to_exact_source_text(self):
        source = "Le ministère annonce une réforme importante. Le texte sera publié prochainement."
        result = build_documentary_intelligence({"titre_original": "Réforme", "resume": source, "langue_originale": "fr"})
        self.assertEqual(result["intelligence_source_sha256"], hashlib.sha256(source.encode("utf-8")).hexdigest())
        self.assertEqual(result["intelligence_provenance"]["champ_source"], "resume")

if __name__ == "__main__":
    unittest.main()
