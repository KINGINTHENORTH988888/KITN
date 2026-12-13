import json
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from pipeline.collectors import _extract_date_hint, _openalex_publication_date, collect_html_links
from pipeline.processors import classify_document, evaluate_morocco_relevance, process_raw_item, validate_publication_date
from pipeline.run_pipeline import _apply_veille_classification, _clear_generic_summary_placeholders, _deduplicate_veille_items, _detect_morocco_link, _is_doi_enrichment_candidate, _merge_preserving_rich_fields, _needs_crossref_enrichment, _normalize_for_matching


class Lot4DataQualityRegressionTests(unittest.TestCase):
    def test_repository_aggregators_are_not_presented_as_publication_venues(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        repository_sources = {"hal_maroc", "hal_science_morocco", "openalex_maroc", "openalex_morocco", "openalex_morocco_economy", "openalex_morocco_social"}
        for item in payload["items"]:
            venue = (item.get("revue_ou_institution") or "").casefold()
            source_name = (item.get("source_nom") or "").casefold()
            if item.get("source_id") in repository_sources:
                self.assertFalse(venue.startswith(("hal archives ouvertes", "openalex -")))
                self.assertNotEqual(venue.replace("—", "-").replace("–", "-"), source_name.replace("—", "-").replace("–", "-"))


    def test_hal_book_reviews_keep_original_host_separate_from_repository_archive(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in payload["items"]}
        expected = {"kitn_b36c48fb0a9b351c", "kitn_64e18d7a65e03c24", "kitn_d892d1fff882faba"}
        for item_id in expected:
            item = by_id[item_id]
            self.assertEqual(item["revue_ou_institution"], "Académie des sciences d'outre-mer (CaRASOM)")
            self.assertTrue(item["url_publication"].startswith("https://hal.science/"))
            self.assertTrue(item["url_source_originale"].startswith("https://www.academieoutremer.fr/"))
            self.assertEqual(item["verification_bibliographique"]["statut"], "verifiee")
            expected_dates = {
                "kitn_b36c48fb0a9b351c": "2026-10",
                "kitn_64e18d7a65e03c24": "2026-09",
                "kitn_d892d1fff882faba": "2026-10",
            }
            self.assertEqual(item["date_publication"], expected_dates[item_id])
            self.assertEqual(item["date"], expected_dates[item_id])
            self.assertEqual(item["date_statut"], "date_partielle")
            self.assertFalse(item["date_anomalie"])
            self.assertEqual(item["verification_date_publication"]["statut"], "verifiee")

    def test_verified_online_publication_dates_override_future_issue_dates(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_6781e69e5a1cb6c1": ("2026-09-29", "2027-04"),
            "kitn_7f99c3295c5cc84c": ("2026-07-22", "2027-03"),
        }
        for item_id, (online_date, issue_date) in expected.items():
            item = by_id[item_id]
            self.assertEqual(item["date_publication"], online_date)
            self.assertEqual(item["date_publication_en_ligne"], online_date)
            self.assertEqual(item["date_publication_numero"], issue_date)
            self.assertEqual(item["date_statut"], "date_confirmee")
            self.assertFalse(item["date_anomalie"])

    def test_collector_name_is_not_misrepresented_as_publication_venue(self):
        item = process_raw_item(
            {
                "title": "Literacy policy and human development in Morocco",
                "abstract": "This study examines education policy and human development.",
                "authors": ["A. Researcher"],
                "published_date": "2000",
                "url": "https://example.org/research",
            },
            {
                "id": "openalex_morocco_social",
                "name": "OpenAlex - Morocco human development social policy",
                "target_space": "science",
                "default_doc_type": "publication_scientifique",
                "lang_hint": "en",
            },
            now_iso="2026-12-13T00:00:00Z",
            bypass_relevance=True,
        )
        self.assertIsNotNone(item)
        self.assertEqual(item["revue_ou_institution"], "")
        self.assertEqual(item["source_nom"], "OpenAlex - Morocco human development social policy")

    def test_bare_arabic_moroccan_demonyms_are_relevance_signals(self):
        result = evaluate_morocco_relevance("انتكاسة مغربية في الملف", "", source={"id": "alalam_ar"})
        self.assertTrue(result["is_relevant"])
        self.assertIn("مغربية", result["signals"])

    def test_existing_derived_morocco_link_is_recomputed_from_evidence(self):
        direct_item = {
            "id": "kitn_test_recompute_direct",
            "titre_original": "Forum économique à Rabat",
            "resume": "Une rencontre institutionnelle réunit plusieurs acteurs.",
            "resume_fr": "Un forum économique se tient à Rabat.",
            "resume_traduction_statut": "original_fr",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "indirect_comparatif",
            "score_pertinence": 4,
        }
        result = _apply_veille_classification(
            direct_item, is_official=False, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(result["lien_maroc"], "direct")

        unrelated_item = {
            "id": "kitn_test_recompute_none",
            "titre_original": "Un débat international sur les institutions",
            "resume": "Une analyse générale sans référence territoriale identifiable.",
            "resume_fr": "Une analyse générale sans référence territoriale identifiable.",
            "resume_traduction_statut": "original_fr",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "direct",
            "score_pertinence": 4,
        }
        result = _apply_veille_classification(
            unrelated_item, is_official=False, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(result["lien_maroc"], "aucun")

    def test_explicit_editorial_morocco_link_override_is_respected(self):
        item = {
            "id": "kitn_test_manual_morocco_override",
            "titre_original": "Analyse sans référence au Maroc",
            "resume": "Un contenu général.",
            "resume_fr": "Un contenu général.",
            "resume_traduction_statut": "original_fr",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "aucun",
            "lien_maroc_override": "direct",
        }
        result = _apply_veille_classification(
            item, is_official=False, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(result["lien_maroc"], "direct")

    def test_morocco_link_detection_uses_exact_markers_and_major_cities(self):
        self.assertEqual(_detect_morocco_link("madame la ministre annonce une réforme", "", False), "aucun")
        self.assertEqual(_detect_morocco_link("un salon professionnel ouvre à Marrakech", "", False), "direct")
        self.assertEqual(_detect_morocco_link(_normalize_for_matching("الأمن الجهوي بالحسيمة يحتفي بالتميز", "ar"), "", False), "direct")
        self.assertEqual(_detect_morocco_link(_normalize_for_matching("اجتماع وبالمغرب حول التنمية", "ar"), "", False), "direct")
        self.assertEqual(_detect_morocco_link(_normalize_for_matching("لقاء بالرباط حول الاستثمار", "ar"), "", False), "direct")
        self.assertEqual(_detect_morocco_link("اجتماع بمدينة مراكش حول التنمية", "", False), "direct")
        self.assertEqual(_detect_morocco_link(_normalize_for_matching("انتكاسة مغربية في الملف", "ar"), "", False), "direct")
        self.assertEqual(_detect_morocco_link("comparaison internationale des politiques publiques", "", False), "aucun")
        self.assertEqual(_detect_morocco_link("une actualité sans lien territorial identifiable", "", False), "aucun")
        self.assertEqual(_detect_morocco_link("une actualité générale", "", True), "aucun")

    def test_editorial_taxonomy_recognizes_underrepresented_strategic_topics(self):
        cases = (
            ("Le Maroc vise 26 millions de touristes en 2030", "fr", "economie_finances_publiques"),
            ("Le FOMICC valorise les industries culturelles et créatives", "fr", "economie_finances_publiques"),
            ("Urbanisme : l'agence urbaine examine la loi 34.21", "fr", "administration_territoriale"),
            ("L'économie du care et la prise en charge sociale", "fr", "societe_developpement_humain"),
            ("Violence contre les enseignants dans l'école publique", "fr", "societe_developpement_humain"),
            ("L'intelligence artificielle stimule l'innovation technologique", "fr", "economie_finances_publiques"),
            ("Gastronomie et restauration touristique à Marrakech", "fr", "economie_finances_publiques"),
            ("Spectacle vivant et industries culturelles et créatives", "fr", "economie_finances_publiques"),
            ("L'humour sans filtre de Naïm à Rabat et Casablanca", "fr", "societe_developpement_humain"),
            ("ضريبة الخمور تثير سجالا بالبرلمان.. بوانو يسخر ولقجع ينفي الضغوط", "ar", "economie_finances_publiques"),
            ("Les relations franco-algériennes et la diplomatie bilatérale", "fr", "relations_internationales_diplomatie"),
            ("الأمن الجهوي يحتفي بأبناء أسرة الأمن الوطني", "ar", "securite_affaires_interieures"),
            ("Marine Le Pen et Tebboune : relations franco-algériennes", "fr", "relations_internationales_diplomatie"),
            ("Assemblée générale des Nations Unies et résolution 2797", "fr", "relations_internationales_diplomatie"),
            ("المديرية العامة للأمن الوطني تحقق في تزوير الوثائق الأمنية", "ar", "securite_affaires_interieures"),
            ("المجلس الوطني للصحافة يحتفي بتجربة التنظيم الذاتي", "ar", "institutions_gouvernance"),
            ("الانتخابات التشريعية ونتائج الانتخابات بالمغرب", "ar", "institutions_gouvernance"),
            ("الطاقات المتجددة والهيدروجين الأخضر بالمغرب", "ar", "economie_finances_publiques"),
            ("التعاون العسكري المغربي السنغالي وتبادل الخبرات", "ar", "relations_internationales_diplomatie"),
            ("محكمة التحكيم الرياضي والجامعة الملكية المغربية لكرة القدم", "ar", "relations_internationales_diplomatie"),
            ("المدرسة العمومية والاعتداءات على الأطر التربوية", "ar", "societe_developpement_humain"),
            ("تمويل مشاريع الماء والشراكات المالية الدولية", "ar", "economie_finances_publiques"),
            ("إعادة المهاجرين السنغاليين والهجرة الدولية", "ar", "relations_internationales_diplomatie"),
            ("مصفاة النفط وتكرير النفط بالمغرب", "ar", "economie_finances_publiques"),
            ("SOMALEV et la logistique industrielle de levage", "fr", "economie_finances_publiques"),
            ("وكالة الأنباء الجزائرية واتهامات الجزائر للمغرب", "ar", "relations_internationales_diplomatie"),
        )
        for title, language, expected_pole in cases:
            with self.subTest(title=title):
                item = {
                    "id": "taxonomy_regression",
                    "titre_original": title,
                    "resume": title,
                    "langue_originale": language,
                    "espace": "veille",
                    "type_document": "article_presse",
                    "pole": "institutions_gouvernance",
                    "lien_maroc": "direct",
                    "score_pertinence": 10,
                }
                result = _apply_veille_classification(
                    item, is_official=False, now_iso="2026-12-13T00:00:00Z"
                )
                self.assertEqual(result["pole"], expected_pole)
                self.assertIn(result["confiance_classification"], ("moyen", "eleve"))
                self.assertEqual(result["classification_statut"], "classement_etaye")

    def test_openalex_year_only_dates_do_not_gain_a_fake_january_first(self):
        self.assertEqual(
            _openalex_publication_date({"publication_date": "2000-01-01", "publication_year": 2000}),
            "2000",
        )
        self.assertEqual(
            _openalex_publication_date({"publication_date": "2000-01-02", "publication_year": 2000}),
            "2000-01-02",
        )
        self.assertEqual(
            _openalex_publication_date({"publication_date": "2000-01-01", "publication_year": 1999}),
            "2000-01-01",
        )
        self.assertEqual(_openalex_publication_date({"publication_year": 2000}), "2000")

    def test_openalex_year_only_imports_remain_partial_in_the_index(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        migrated = [
            item for item in payload["items"]
            if item.get("date_precision_motif", "").startswith("OpenAlex fournit une date au 1er janvier")
        ]
        self.assertEqual(len(migrated), 26)
        for item in migrated:
            year = item["date_source_initiale"][:4]
            self.assertEqual(item["date_publication"], year)
            self.assertEqual(item["date"], year)
            if int(year) > 2026:
                self.assertEqual(item["date_statut"], "date_future_a_verifier")
                self.assertTrue(item["date_anomalie"])
            else:
                self.assertEqual(item["date_statut"], "date_partielle")
                self.assertFalse(item["date_anomalie"])
        illiteracy = next(item for item in migrated if item["id"] == "kitn_b5f725f1650913e6")
        self.assertEqual(illiteracy["date_publication"], "2000")
        self.assertEqual(illiteracy["date_statut"], "date_partielle")

    def test_title_year_is_not_mistaken_for_publication_date(self):
        self.assertIsNone(
            _extract_date_hint(
                "La Chambre adopte le Projet de Loi de Finances 2027",
                "https://example.ma/actualites/plf-2027",
            )
        )
        self.assertEqual(
            _extract_date_hint("Publié le 2026-12-12", "https://example.ma/actualites"),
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
            "resume_court": "Publication ou donnée statistique du Haut-Commissariat au Plan (HCP): Notice importante.",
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

    def test_cg_listing_excludes_permanent_navigation_pages(self):
        listing = (
            '<a href="/fr/biographie-du-chef-du-gouvernement">Biographie de la Cheffe du Gouvernement</a>'
            '<a href="/fr/activites-du-chef-du-gouvernement/article-test">La Cheffe du gouvernement reçoit une délégation syndicale</a>'
        )
        source = {
            "id": "cg_quality_test",
            "name": "Chef du Gouvernement",
            "url": "https://www.cg.gov.ma/fr/communiques-de-presse",
            "type": "html_links",
            "listing_urls": ["https://www.cg.gov.ma/fr/communiques-de-presse"],
            "exclude_title_exact": ["Biographie de la Cheffe du Gouvernement"],
            "max_items": 10,
            "fetch_details": False,
            "lang_hint": "fr",
            "default_doc_type": "article_presse",
        }
        with patch("pipeline.collectors._fetch_text", return_value=listing):
            items = collect_html_links(source)
        self.assertEqual(len(items), 1)
        self.assertIn("reçoit une délégation", items[0]["title"])

    def test_cg_and_mef_sources_enable_detail_extraction(self):
        root = Path(__file__).resolve().parents[1]
        sources = json.loads((root / "data" / "sources.json").read_text(encoding="utf-8"))
        cg = next(item for item in sources if item.get("id") == "chefs_gouvernement_maroc")
        mef = next(item for item in sources if item.get("id") == "mef_maroc_actualites")
        self.assertTrue(cg["fetch_details"])
        self.assertEqual(cg["default_doc_type"], "article_presse")
        self.assertEqual(len(cg["exclude_title_exact"]), 9)
        self.assertTrue(mef["fetch_details"])

    def test_cg_article_dates_are_verified_and_permanent_pages_are_not_dated(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected_dates = {
            "kitn_2df3b21eb431204f": "2026-12-08",
            "kitn_515e14b96aa3c05f": "2026-11-30",
            "kitn_d22dda68e9d3fa01": "2026-11-25",
            "kitn_2e8a1a6db2b9dc3f": "2026-11-24",
            "kitn_1e0e88acc0c0384b": "2026-11-19",
            "kitn_eb399a08ec0c62ba": "2026-11-14",
            "kitn_c5683c546d15c498": "2026-11-04",
            "kitn_b349ace1b58e720b": "2026-10-29",
            "kitn_e1fbb8c502ac5a59": "2026-10-28",
            "kitn_64b4799b16b9554e": "2026-10-17",
            "kitn_99db608bca87ab56": "2026-10-22",
        }
        for item_id, expected in expected_dates.items():
            self.assertEqual(items[item_id]["date_publication"], expected)
            self.assertEqual(items[item_id]["date_statut"], "date_confirmee")
            self.assertEqual(items[item_id]["date_verification_humaine"]["statut"], "verifiee")
        permanent_ids = (
            "kitn_f15483b5eca21f30", "kitn_385cc55fd3f713f6", "kitn_a4dc13a2017747a5",
            "kitn_c327399e6fc27690", "kitn_4b440d3bbc5297e6", "kitn_74c328785319a1cd",
            "kitn_17ad8650f9bec15a", "kitn_1af3b203282874c0", "kitn_08fbbba8326d50a4",
        )
        for item_id in permanent_ids:
            self.assertEqual(items[item_id]["type_document"], "page_institutionnelle")
            self.assertEqual(items[item_id]["date_statut"], "non_applicable")
            self.assertEqual(items[item_id]["nature_contenu"], "page_permanente")

    def test_hcp_press_releases_have_a_dedicated_veille_source(self):
        root = Path(__file__).resolve().parents[1]
        sources = json.loads((root / "data" / "sources.json").read_text(encoding="utf-8"))
        legacy = next(item for item in sources if item.get("id") == "hcp_maroc")
        press = next(item for item in sources if item.get("id") == "hcp_press_releases")
        self.assertNotIn("Communiques-de-presse_r7.html", " ".join(legacy.get("listing_urls", [])))
        self.assertEqual(press["target_space"], "veille")
        self.assertEqual(press["default_doc_type"], "article_presse")
        self.assertTrue(press["fetch_details"])

    def test_hcp_press_releases_are_reclassified_and_require_human_review(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_af6dd924d155ea7e": ("2026-11-25", "relations_internationales_diplomatie"),
            "kitn_24aa4740f86634cf": ("2026-11-17", "institutions_gouvernance"),
            "kitn_8980673046cb93bd": ("2026-11-23", "institutions_gouvernance"),
        }
        for item_id, (date_value, pole) in expected.items():
            item = items[item_id]
            self.assertEqual(item["espace"], "veille")
            self.assertEqual(item["source_id"], "hcp_press_releases")
            self.assertEqual(item["type_document"], "article_presse")
            self.assertEqual(item["date_publication"], date_value)
            self.assertEqual(item["pole"], pole)
            self.assertEqual(item["statut_validation"], "a_verifier")
            self.assertEqual(item["statut_validation_precedent"], "valide")
        self.assertEqual(items["kitn_8980673046cb93bd"]["titre_original"], "M. Khalil Saïd prend ses fonctions de Directeur de l’École des Sciences de l’Information")

    def test_hcp_reference_pages_and_bam_series_use_non_applicable_publication_dates(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        hcp_pages = (
            "kitn_842c01a25fb6baae", "kitn_663030db19803e95", "kitn_9ce262338e72b152",
            "kitn_8ec11637bca10f6c", "kitn_4c2dd6f6fdfe563a", "kitn_b0ba09ef9b2d4008",
            "kitn_a4acb8316ca27134", "kitn_06e2f38f311636c0",
        )
        for item_id in hcp_pages:
            self.assertEqual(items[item_id]["type_document"], "page_institutionnelle")
            self.assertEqual(items[item_id]["date_statut"], "non_applicable")
        bam_series = (
            "kitn_979fca38fe3e4ea6", "kitn_82e2bed1b3ecff97", "kitn_abae3ae2512bad57",
            "kitn_ad439bec3674784d", "kitn_5b55c2d0af3eb5c7", "kitn_282f88b7f04df0fa",
        )
        for item_id in bam_series:
            self.assertEqual(items[item_id]["nature_contenu"], "serie_statistique")
            self.assertEqual(items[item_id]["periode_reference"], "2026-08")
            self.assertEqual(items[item_id]["date_statut"], "non_applicable")
        crossref = items["kitn_ce836fd2c278ec33"]
        self.assertEqual(crossref["date_publication"], "2012")
        self.assertEqual(crossref["date_statut"], "date_confirmee")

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

    def test_doi_enrichment_only_targets_scientific_publications(self):
        self.assertTrue(_is_doi_enrichment_candidate({"espace": "science", "type_document": "publication_scientifique"}))
        self.assertFalse(_is_doi_enrichment_candidate({"espace": "science", "type_document": "statistique"}))
        self.assertFalse(_is_doi_enrichment_candidate({"espace": "science", "type_document": "page_institutionnelle"}))
        self.assertFalse(_is_doi_enrichment_candidate({"espace": "bibliotheque", "type_document": "rapport_institutionnel"}))

    def test_plf_terms_classify_as_public_finance(self):
        item = {
            "id": "kitn_test_plf",
            "titre_original": "Adoption du PLF 2027 en deuxième lecture par la Commission des finances et du développement économique de la Chambre des représentants",
            "resume": "",
            "resume_fr": "",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "direct",
            "score_pertinence": 50,
        }
        _apply_veille_classification(item, is_official=True, now_iso="2026-12-13T00:00:00Z")
        self.assertEqual(item["pole"], "economie_finances_publiques")
        self.assertIn("institutions_gouvernance", item["poles_secondaires"])
        self.assertEqual(item["confiance_classification"], "moyen")
        self.assertEqual(item["priorite_veille"], "elevee")

    def test_mef_actualites_source_uses_press_article_type(self):
        root = Path(__file__).resolve().parents[1]
        sources = json.loads((root / "data" / "sources.json").read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "mef_maroc_actualites")
        self.assertEqual(source["default_doc_type"], "article_presse")

    def test_official_plf_dates_are_confirmed_with_provenance(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        for item_id in ("kitn_a9642d585738bb19", "kitn_0062b93edb00d8d6"):
            item = items[item_id]
            self.assertEqual(item["date_publication"], "2026-12-07")
            self.assertEqual(item["date_statut"], "date_confirmee")
            self.assertFalse(item["date_anomalie"])
            self.assertEqual(item["date_verification_humaine"]["statut"], "verifiee")
            self.assertEqual(item["date_verification_humaine"]["source_url"], item["url_publication"])
        validated = validate_publication_date("2026-12-07", reference_date=date(2026, 12, 13))
        self.assertEqual(validated["date_statut"], "date_confirmee")
        self.assertFalse(validated["date_anomalie"])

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

    def test_future_volume_dates_are_replaced_by_verified_first_online_dates(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_14a588891d984fae": ("2026-11-02", "2027-03"),
            "kitn_d930c50d8def075c": ("2026-10-28", "2027-02"),
            "kitn_fb05b5753cd5e7d7": ("2026-11-14", "2027-03"),
            "kitn_596955e4514d6561": ("2026-08-10", "2027-02"),
            "kitn_57cdbe68937dd5cd": ("2026-08-05", "2027-02"),
            "kitn_3eea47cf75e66827": ("2026-11-11", "2027-02-02"),
            "kitn_f09b56973133c464": ("2026-11-19", "2027-02"),
        }
        for item_id, (online_date, imported_date) in expected.items():
            item = items[item_id]
            self.assertEqual(item["date_publication"], online_date)
            self.assertEqual(item["date"], online_date)
            self.assertEqual(item["date_source_initiale"], imported_date)
            self.assertEqual(item["date_statut"], "date_confirmee")
            self.assertFalse(item["date_anomalie"])
            self.assertEqual(item["date_verification_humaine"]["statut"], "verifiee")
            self.assertEqual(item["date_verification_humaine"]["date_publication_confirmee"], online_date)
            self.assertEqual(item["date_verification_humaine"]["date_publication_source_initiale"], imported_date)
            self.assertTrue(item["date_verification_humaine"]["source_url"].startswith("https://"))

    def test_public_search_index_mirror_matches_canonical_index(self):
        root = Path(__file__).resolve().parents[1]
        canonical = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        public = json.loads((root / "public" / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        self.assertEqual(canonical, public)

    def test_missing_doi_triggers_title_lookup_even_when_other_metadata_is_complete(self):
        item = {
            "type_document": "publication_scientifique",
            "titre_original": "A sufficiently long scientific publication title for matching",
            "resume": "A complete abstract.",
            "auteurs": ["Author One"],
            "revue_ou_institution": "Journal of Moroccan Studies",
            "date_publication": "2026-10-01",
            "doi": "",
        }
        self.assertTrue(_needs_crossref_enrichment(item))

    def test_complete_doi_record_does_not_trigger_redundant_crossref_enrichment(self):
        item = {
            "type_document": "publication_scientifique",
            "titre_original": "A sufficiently long scientific publication title for matching",
            "resume": "A complete abstract.",
            "auteurs": ["Author One"],
            "revue_ou_institution": "Journal of Moroccan Studies",
            "date_publication": "2026-10-01",
            "doi": "10.1234/example",
        }
        self.assertFalse(_needs_crossref_enrichment(item))

    def test_mendeley_embargo_dates_are_not_used_as_publication_dates(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_abe0401f4c9c3bfa": ("2026-10-12", "2027-10-12", "https://data.mendeley.com/datasets/yn282n5kr9/1"),
            "kitn_a07bf9ea8631e9ff": ("2026-09-09", "2027-09-07", "https://data.mendeley.com/datasets/d2zjdkhbg6/1"),
        }
        for item_id, (published, imported, source_url) in expected.items():
            item = items[item_id]
            self.assertEqual(item["date_publication"], published)
            self.assertEqual(item["date"], published)
            self.assertEqual(item["date_source_initiale"], imported)
            self.assertEqual(item["date_statut"], "date_confirmee")
            self.assertFalse(item["date_anomalie"])
            self.assertEqual(item["date_verification_humaine"]["statut"], "verifiee")
            self.assertEqual(item["date_verification_humaine"]["source_url"], source_url)

    def test_permanent_institutional_pages_are_not_classified_as_veille(self):
        item = {
            "id": "permanent-page",
            "type_document": "page_institutionnelle",
            "nature_contenu": "page_permanente",
            "espace": "veille",
            "titre_original": "Composition du gouvernement",
        }
        result = _apply_veille_classification(item, is_official=True, now_iso="2026-12-13T00:00:00Z")
        self.assertEqual(result["espace"], "bibliotheque")
        self.assertEqual(result["espace_classement_motif"], "page_institutionnelle_permanente")
        self.assertEqual(result["id"], "permanent-page")

    def test_existing_permanent_pages_keep_their_records_in_library(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        pages = [item for item in payload["items"] if item.get("espace_classement_motif") == "page_institutionnelle_permanente"]
        self.assertGreaterEqual(len(pages), 9)
        self.assertTrue(all(item["espace"] == "bibliotheque" for item in pages))


    def test_fifteen_empty_veille_summaries_are_replaced_only_by_sourced_editorial_syntheses(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected_ids = [
        "kitn_a9642d585738bb19",
        "kitn_0062b93edb00d8d6",
        "kitn_2df3b21eb431204f",
        "kitn_af6dd924d155ea7e",
        "kitn_24aa4740f86634cf",
        "kitn_8980673046cb93bd",
        "kitn_515e14b96aa3c05f",
        "kitn_d22dda68e9d3fa01",
        "kitn_2e8a1a6db2b9dc3f",
        "kitn_1e0e88acc0c0384b",
        "kitn_eb399a08ec0c62ba",
        "kitn_c5683c546d15c498",
        "kitn_b349ace1b58e720b",
        "kitn_e1fbb8c502ac5a59",
        "kitn_99db608bca87ab56"
]
        for item_id in expected_ids:
            item = items[item_id]
            self.assertTrue(item["resume_fr"].strip())
            self.assertTrue(item["resume_court"].strip())
            self.assertEqual(item["resume_nature"], "synthese_editoriale")
            self.assertEqual(item["resume_qualite_statut"], "synthese_source_verifiee")
            self.assertEqual(item["resume_source_url"], item["url_publication"])
            self.assertEqual(item["resume_verifie_le"], "2026-12-13")
            self.assertFalse(item.get("resume", "").strip())
        unresolved = items["kitn_64b4799b16b9554e"]
        self.assertFalse(unresolved.get("resume_fr", "").strip())
        self.assertEqual(unresolved.get("resume_qualite_statut"), "placeholder_rejete")


    def test_six_missing_dois_are_added_only_with_human_source_provenance(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_fc27c13d91af4b2e": "10.5281/zenodo.18195516",
            "kitn_6d50ddaa418fdacd": "10.48379/IMIST.PRSM/mjqr-v8i3.72235",
            "kitn_f79f5bb2574691e0": "10.51185/journals/rhca.2026.1001",
            "kitn_95fc011cfd77faee": "10.5281/9wt8qz74",
            "kitn_77d8e499c2b8bf6f": "10.48395/IMIST.PRSM/rek-N32.70147",
            "kitn_6b4e3eb9fededf9c": "10.5281/zenodo.18729712",
            "kitn_fc8d85fcd3af6230": "10.5281/zenodo.15394238",
            "kitn_cfdf419b2399751e": "10.5281/zenodo.12917792",
            "kitn_17921fbe306e816a": "10.5281/zenodo.13685669",
        }
        for item_id, doi in expected.items():
            item = items[item_id]
            self.assertEqual(item["doi"], doi)
            self.assertEqual(item["doi_statut"], "valide")
            self.assertEqual(item["doi_verification_humaine"]["statut"], "verifiee")
            self.assertTrue(item["doi_verification_humaine"]["source_url"].startswith("https://"))


    def test_six_additional_dois_are_added_only_with_human_source_provenance(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_bff77b5e11418077": ("10.5281/zenodo.7630993", "https://www.ijafame.org/index.php/ijafame/article/download/936/839"),
            "kitn_67278608baef2ef5": ("10.5281/zenodo.7892494", "https://mail.africanscientificjournal.com/index.php/AfricanScientificJournal/article/view/388"),
            "kitn_b3efe7b762cfc477": ("10.5281/zenodo.10123771", "https://www.africanscientificjournal.com/index.php/AfricanScientificJournal/article/view/568"),
            "kitn_7c07e9034f9363d3": ("10.5281/zenodo.10292264", "https://ijafame.org/index.php/ijafame/article/download/1205/1204/2542"),
            "kitn_9cd2c957fcde58f7": ("10.48375/IMIST.PRSM/remses-v6i2.26451", "https://revues.imist.ma/index.php/REMSES/fr_CA/article/view/26451"),
            "kitn_d9a1a9d576597fc8": ("10.3917/afco.223.0309", "https://www.cairn.info/load_pdf.php?ID_ARTICLE=AFCO_223_0309&download=1"),
        }
        for item_id, (doi, source_url) in expected.items():
            item = items[item_id]
            self.assertEqual(item["doi"], doi)
            self.assertEqual(item["doi_statut"], "valide")
            self.assertEqual(item["doi_source_url"], source_url)
            self.assertEqual(item["doi_verification_humaine"]["statut"], "verifiee")
            self.assertEqual(item["doi_verification_humaine"]["source_url"], source_url)


    def test_identical_titles_with_distinct_urls_are_not_auto_grouped(self):
        items = [
            {
                "id": "event-a",
                "espace": "veille",
                "titre_original": "Le gouvernement annonce une réforme importante",
                "date_publication": "2026-12-01",
                "url_publication": "https://example.ma/a",
                "source_id": "source_a",
            },
            {
                "id": "event-b",
                "espace": "veille",
                "titre_original": "Le gouvernement annonce une réforme importante",
                "date_publication": "2026-12-01",
                "url_publication": "https://example.ma/b",
                "source_id": "source_b",
            },
        ]
        grouped = _deduplicate_veille_items(items)
        self.assertEqual(grouped, 0)
        self.assertTrue(all("doublon_de" not in item for item in items))
        self.assertTrue(all(len(item["sources_liees"]) == 1 for item in items))

    def test_exact_url_duplicates_are_linked_without_removing_records(self):
        items = [
            {
                "id": "source-a",
                "espace": "veille",
                "titre_original": "Annonce officielle",
                "url_publication": "https://example.ma/actualite/123",
                "source_id": "source_a",
            },
            {
                "id": "source-b",
                "espace": "veille",
                "titre_original": "Titre reformulé par une autre source",
                "url_publication": "https://example.ma/actualite/123",
                "source_id": "source_b",
            },
        ]
        grouped = _deduplicate_veille_items(items)
        self.assertEqual(grouped, 1)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[1]["doublon_de"], "source-a")
        self.assertEqual(len(items[0]["sources_liees"]), 2)
        self.assertEqual(items[0]["doublons_detectes"], 1)


    def test_distinct_plf_steps_and_russia_africa_activities_are_not_grouped_as_duplicates(self):
        items = [
            {
                "id": "plf-plenary",
                "espace": "veille",
                "titre_original": "La Chambre des représentants adopte en deuxième lecture le Projet de Loi de Finances 2027",
                "date_publication": "2026-12-07",
                "url_publication": "https://www.finances.gov.ma/fr/Pages/detail-actualite.aspx?fiche=7909",
                "source_id": "mef_maroc_actualites",
            },
            {
                "id": "plf-commission",
                "espace": "veille",
                "titre_original": "Adoption du PLF 2027, en deuxième lecture par la Commission des finances et du développement économique de la chambre des Représentants",
                "date_publication": "2026-12-07",
                "url_publication": "https://www.finances.gov.ma/fr/Pages/detail-actualite.aspx?fiche=7904",
                "source_id": "mef_maroc_actualites",
            },
            {
                "id": "summit-plenary",
                "espace": "veille",
                "titre_original": "La Cheffe du gouvernement, Mme Fatima Ezzahra El Mansouri, participe à la séance plénière du troisième Sommet Russie-Afrique en tant que représentante de Sa Majesté le Roi Mohammed VI, que Dieu L'assiste.",
                "date_publication": "2026-10-29",
                "url_publication": "https://www.cg.gov.ma/fr/node/13068",
                "source_id": "chefs_gouvernement_maroc",
            },
            {
                "id": "summit-reception",
                "espace": "veille",
                "titre_original": "Mme El Mansouri prend part à la réception solennelle offerte par le Président russe en l'honneur des chefs d'Etat et de gouvernement participant au 3e Sommet Russie-Afrique",
                "date_publication": "2026-10-28",
                "url_publication": "https://www.cg.gov.ma/fr/node/13067",
                "source_id": "chefs_gouvernement_maroc",
            },
        ]
        grouped = _deduplicate_veille_items(items)
        self.assertEqual(grouped, 0)
        self.assertTrue(all("doublon_de" not in item for item in items))
        self.assertTrue(all(len(item["sources_liees"]) == 1 for item in items))



    def test_digital_transformation_article_metadata_uses_publisher_pdf_and_keeps_partial_date(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        item = next(entry for entry in payload["items"] if entry["id"] == "kitn_0e35daf8b71aac9b")
        self.assertEqual(
            item["auteurs"],
            ["Souhaila ElBachiri", "Hind Lehim", "Linda ElHammioui", "Oumaima Saidi", "Daoui Driss"],
        )
        self.assertEqual(item["date_publication"], "2024")
        self.assertEqual(item["date"], "2024")
        self.assertEqual(item["date_statut"], "date_partielle")
        self.assertEqual(item["verification_bibliographique"]["statut"], "verifiee")
        self.assertEqual(
            item["verification_bibliographique"]["source_url"],
            "https://www.revue-isg.com/index.php/home/article/download/1929/1509",
        )



    def test_moroccan_economic_diplomacy_uses_publisher_doi_and_complete_authors(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        item = next(entry for entry in payload["items"] if entry["id"] == "kitn_cd3be40d6892392e")
        self.assertEqual(item["doi"], "10.9790/0837-2407066574")
        self.assertEqual(item["doi_statut"], "valide")
        self.assertEqual(item["auteurs"], ["Mohammed ELKHALDI", "Radouane AZENNAR"])
        self.assertEqual(item["revue_ou_institution"], "IOSR Journal of Humanities and Social Science")
        self.assertEqual(item["url_publication"], "https://doi.org/10.9790/0837-2407066574")
        self.assertEqual(item["archive_url"], "https://zenodo.org/records/3908777")
        self.assertEqual(item["doi_verification_humaine"]["statut"], "verifiee")



    def test_rites_genre_et_pouvoir_uses_publisher_publication_date_not_hal_deposit_year(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        item = next(entry for entry in payload["items"] if entry["id"] == "kitn_578b4e240866e883")
        self.assertEqual(item["date_publication"], "2022-12-15")
        self.assertEqual(item["date"], "2022-12-15")
        self.assertEqual(item["date_source_initiale"], "2025")
        self.assertEqual(item["nature_document"], "ouvrage_scientifique")
        self.assertEqual(item["revue_ou_institution"], "Éditions L'Harmattan")
        self.assertEqual(item["archive_url"], "https://hal.science/hal-04879229v1")
        self.assertEqual(item["verification_bibliographique"]["statut"], "verifiee")



    def test_moroccan_cultural_diplomacy_uses_correct_publisher_article_url(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        item = next(entry for entry in payload["items"] if entry["id"] == "kitn_1160575274473c34")
        self.assertEqual(
            item["url_publication"],
            "https://www.rmprs.com/index.php/rmprs/en/article/view/374",
        )
        self.assertEqual(item["url_source_initiale"], "https://rmprs.com/index.php/rmprs/article/view/357")
        self.assertEqual(item["date_publication"], "2026-07-30")
        self.assertEqual(item["verification_bibliographique"]["statut"], "verifiee")


    def test_verified_no_doi_records_have_explicit_document_natures(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_b36c48fb0a9b351c": "recension_ouvrage",
            "kitn_64e18d7a65e03c24": "recension_ouvrage",
            "kitn_d892d1fff882faba": "recension_ouvrage",
            "kitn_4e98e9f0ac04c864": "these_doctorat",
            "kitn_e59bd045873432cf": "these_doctorat",
            "kitn_75d8196e4174b44c": "these_doctorat",
            "kitn_f47bb0f69a6560a8": "these_doctorat",
            "kitn_21bcfd06c254cec0": "these_doctorat",
            "kitn_447a4c70536680c0": "these_doctorat",
            "kitn_0147fc2c32a699b7": "atlas_scientifique",
            "kitn_e756763756c1af9e": "projet_honours",
            "kitn_b5a4a034f85d5964": "document_de_travail",
            "kitn_46ac7728f5513013": "document_de_travail",
            "kitn_612b9228dedf6f86": "document_de_recherche",
            "kitn_85b4413f62904f59": "article_revue",
            "kitn_9efe248a85d43ef7": "communication_congres",
            "kitn_9bc874a36dcb3e6c": "communication_congres",
            "kitn_8c3d7114c319df33": "article_revue",
            "kitn_4bf5d5fe1324ef1a": "article_revue",
            "kitn_d43efe5eccc1f047": "chapitre_ouvrage",
            "kitn_c52fa7ab360ed415": "communication_congres",
            "kitn_fcd9514b7bf1be5f": "article_revue",
            "kitn_26dff15ce5b62926": "article_revue",
            "kitn_aece5c00b8d6e250": "document_de_travail",
            "kitn_b1150525c59421d4": "recension_ouvrage",
            "kitn_7663c92287dea965": "chapitre_ouvrage",
            "kitn_19ec967e7fef7ba5": "communication_congres",
            "kitn_95d5a9c023bea374": "article_revue",
            "kitn_87bbab58d1dcd4d6": "article_revue",
            "kitn_e85a393ea1b81b3e": "communication_congres",
            "kitn_c620daca09afb30a": "communication_congres",
            "kitn_cddf07f282609358": "chapitre_ouvrage",
            "kitn_1103d7302fc3c745": "document_de_recherche",
            "kitn_ac1a467bfe2dfdab": "article_revue",
            "kitn_eb092fcb96f80f75": "numero_special_revue",
        }
        for item_id, nature in expected.items():
            item = items[item_id]
            self.assertEqual(item["nature_document"], nature)
            self.assertEqual(item["verification_bibliographique"]["statut"], "verifiee")
            self.assertEqual(item["verification_bibliographique"]["date_verification"], "2026-12-13")
            self.assertFalse(item.get("doi"))

    def test_verified_entrepreneurial_governance_article_has_matching_doi(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        item = next(entry for entry in payload["items"] if entry["id"] == "kitn_520309abdf56e024")
        self.assertEqual(item["doi"], "10.5281/zenodo.8386597")
        self.assertEqual(item["doi_statut"], "valide")
        self.assertEqual(item["date_verification_humaine"], "2026-12-13")

    def test_hal_collector_keeps_publication_production_submission_and_release_dates_separate(self):
        import json as json_module

        payload = {
            "response": {
                "docs": [{
                    "title_s": ["Recension de l'ouvrage : Exemple"],
                    "abstract_s": ["Compte rendu de lecture."],
                    "authFullName_s": ["Auteur Exemple"],
                    "producedDateY_i": 2027,
                    "producedDate_tdate": "2027-01-01T00:00:00Z",
                    "publicationDate_s": "2027",
                    "submittedDate_tdate": "2026-11-18T10:12:00Z",
                    "releasedDate_tdate": "2026-11-18T10:12:00Z",
                    "docType_s": "ART",
                    "journalTitle_s": "Revue Exemple",
                    "uri_s": "https://hal.science/hal-test-v1",
                }]
            }
        }
        source = {
            "id": "hal_quality_test",
            "name": "HAL test",
            "url": "https://api.archives-ouvertes.fr/search/?wt=json",
            "type": "hal_api",
            "max_items": 5,
            "lang_hint": "fr",
            "default_doc_type": "publication_scientifique",
        }
        with patch("pipeline.collectors._fetch_text", return_value=json_module.dumps(payload)):
            from pipeline.collectors import collect_hal_api
            raw_items = collect_hal_api(source)
        self.assertEqual(len(raw_items), 1)
        raw = raw_items[0]
        self.assertEqual(raw["published_date"], "2027")
        self.assertEqual(raw["hal_produced_date"], "2027-01-01T00:00:00Z")
        self.assertEqual(raw["hal_submitted_date"], "2026-11-18T10:12:00Z")
        self.assertEqual(raw["hal_released_date"], "2026-11-18T10:12:00Z")
        self.assertEqual(raw["hal_doc_type"], "ART")
        processed = process_raw_item(raw, source, now_iso="2026-12-13T00:00:00Z", bypass_relevance=True)
        self.assertEqual(processed["date_publication"], "2027")
        self.assertEqual(processed["date_statut"], "date_future_a_verifier")
        self.assertEqual(
            processed["hal_metadata"]["submitted_date"],
            "2026-11-18T10:12:00Z",
        )
        self.assertEqual(
            processed["hal_metadata"]["produced_date"],
            "2027-01-01T00:00:00Z",
        )
        self.assertEqual(processed["hal_metadata"]["document_type"], "ART")

    def test_hal_source_requests_distinct_publication_and_deposit_metadata(self):
        root = Path(__file__).resolve().parents[1]
        sources = json.loads((root / "data" / "sources.json").read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "hal_science_morocco")
        url = source["url"]
        self.assertIn("producedDateY_i", url)
        self.assertIn("producedDate_tdate", url)
        self.assertIn("publicationDate_s", url)
        self.assertIn("submittedDate_tdate", url)
        self.assertIn("releasedDate_tdate", url)
        self.assertIn("docType_s", url)
        self.assertIn("journalTitle_s", url)

    def test_current_veille_event_sequences_remain_separate_records(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}

        # PLF: commission review and plenary adoption are different procedural steps.
        # Russia-Africa: the official reception and summit plenary are distinct activities.
        # TAS: the decision, the federation's appeal, and the request for clarification
        # are separate developments, not interchangeable duplicate reports.
        separate_groups = (
            ("kitn_a9642d585738bb19", "kitn_0062b93edb00d8d6"),
            ("kitn_b349ace1b58e720b", "kitn_e1fbb8c502ac5a59"),
            ("kitn_7551cfa47217c47f", "kitn_258a8f77693582dd", "kitn_42c3f2bc688d145a"),
        )
        for group in separate_groups:
            records = [items[item_id] for item_id in group]
            self.assertEqual(len({item["url_publication"] for item in records}), len(records))
            self.assertTrue(all(item.get("doublon_de") is None for item in records))
            self.assertTrue(all(len(item.get("sources_liees") or []) == 1 for item in records))

        # Abu Dhabi water-conference coverage distinguishes the royal representation
        # at the conference opening from the minister's separate financing meetings.
        water_opening = items["kitn_2df3b21eb431204f"]
        minister_meetings = items["veille_6a584ee9a385ae"]
        self.assertNotEqual(water_opening["url_publication"], minister_meetings["url_publication"])
        self.assertIsNone(water_opening.get("doublon_de"))
        self.assertIsNone(minister_meetings.get("doublon_de"))

    def test_arabic_source_abstract_is_never_mislabelled_as_french_translation(self):
        item = process_raw_item(
            {
                "title": "الحوار الاجتماعي بقطاع التعليم",
                "abstract": "قرارات مالية ومهنية تعيد ملفات الشغيلة التعليمية إلى الواجهة.",
                "url": "https://example.ma/article",
                "source_lang_hint": "ar",
            },
            {"id": "arabic_press_test", "name": "Arabic press", "lang_hint": "ar"},
            now_iso="2026-12-13T00:00:00Z",
            bypass_relevance=True,
        )
        self.assertIsNotNone(item)
        self.assertEqual(item["langue_originale"], "ar")
        self.assertEqual(item["resume"], "قرارات مالية ومهنية تعيد ملفات الشغيلة التعليمية إلى الواجهة.")
        self.assertEqual(item["resume_fr"], "")
        self.assertEqual(item["resume_traduction_statut"], "absente")

    def test_current_veille_index_never_labels_arabic_text_as_french(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = [item for item in payload["items"] if item.get("espace") == "veille"]
        for item in items:
            french_summary = item.get("resume_fr") or ""
            if french_summary.strip():
                self.assertFalse(any("\\u0600" <= char <= "\\u06FF" for char in french_summary), item.get("id"))
                if item.get("langue_originale") == "ar":
                    self.assertIn(
                        item.get("resume_traduction_statut"),
                        ("a_verifier", "verifiee"),
                        item.get("id"),
                    )

    def test_valid_french_translation_of_an_arabic_notice_is_preserved_for_review(self):
        item = {
            "id": "kitn_test_arabic_translation",
            "titre_original": "الحوار الاجتماعي بقطاع التعليم",
            "resume": "قرارات مالية ومهنية تعيد ملفات الشغيلة التعليمية إلى الواجهة.",
            "resume_fr": "Le dialogue social dans le secteur de l'éducation porte sur des mesures financières et professionnelles.",
            "resume_traduction_statut": "a_verifier",
            "langue_originale": "ar",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "direct",
            "score_pertinence": 10,
        }
        result = _apply_veille_classification(
            item, is_official=False, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(
            result["resume_fr"],
            "Le dialogue social dans le secteur de l'éducation porte sur des mesures financières et professionnelles.",
        )
        self.assertEqual(result["resume_traduction_statut"], "a_verifier")
        self.assertFalse(any("\\u0600" <= char <= "\\u06FF" for char in result["resume_fr"]))


    def test_low_confidence_classification_is_flagged_separately_from_editorial_validation(self):
        item = process_raw_item(
            {
                "title": "Une information locale sans signal thématique identifiable",
                "abstract": "Un court texte descriptif sans mot-clé de classement.",
                "url": "https://example.ma/local-news",
                "statut_validation": "valide",
            },
            {"id": "generic_local_press", "name": "Presse locale", "lang_hint": "fr", "default_doc_type": "article_presse"},
            now_iso="2026-12-13T00:00:00Z",
            bypass_relevance=True,
        )
        self.assertIsNotNone(item)
        self.assertEqual(item["statut_validation"], "valide")
        self.assertEqual(item["confiance_classification"], "faible")
        self.assertEqual(item["classification_statut"], "a_revoir")

    def test_supported_classification_gets_distinct_classification_status(self):
        item = process_raw_item(
            {
                "title": "Le gouvernement adopte une réforme des finances publiques",
                "abstract": "La réforme budgétaire et la gouvernance des finances publiques.",
                "url": "https://example.ma/budget",
            },
            {"id": "test_source", "name": "Test", "lang_hint": "fr", "default_doc_type": "article_presse"},
            now_iso="2026-12-13T00:00:00Z",
            bypass_relevance=True,
        )
        self.assertIsNotNone(item)
        self.assertIn(item["confiance_classification"], ("moyen", "eleve"))
        self.assertEqual(item["classification_statut"], "classement_etaye")


    def test_veille_low_confidence_classification_is_flagged_without_changing_editorial_status(self):
        item = {
            "id": "veille_low_confidence_test",
            "titre_original": "Une rencontre locale autour de la vie associative",
            "resume": "Un événement local décrit sans signal thématique institutionnel identifiable.",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "statut_validation": "valide",
            "lien_maroc": "direct",
            "score_pertinence": 5,
        }
        result = _apply_veille_classification(item, is_official=False, now_iso="2026-12-13T00:00:00Z")
        self.assertEqual(result["confiance_classification"], "faible")
        self.assertEqual(result["classification_statut"], "a_revoir")
        self.assertEqual(result["statut_validation"], "valide")

    def test_veille_supported_classification_is_marked_as_sufficiently_supported(self):
        item = {
            "id": "veille_supported_classification_test",
            "titre_original": "Le gouvernement annonce une réforme de la politique publique",
            "resume": "La réforme administrative et la gouvernance sont au cœur de cette annonce.",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "direct",
        }
        result = _apply_veille_classification(item, is_official=False, now_iso="2026-12-13T00:00:00Z")
        self.assertIn(result["confiance_classification"], ("moyen", "eleve"))
        self.assertEqual(result["classification_statut"], "classement_etaye")

    def test_classification_review_status_survives_record_merge(self):
        existing = {
            "id": "veille_merge_classification_test",
            "confiance_classification": "faible",
            "classification_statut": "classement_etaye",
        }
        incoming = {
            "id": "veille_merge_classification_test",
            "confiance_classification": "faible",
            "classification_statut": "a_revoir",
        }
        merged, changed = _merge_preserving_rich_fields(existing, incoming, "2026-12-13T00:00:00Z")
        self.assertTrue(changed)
        self.assertEqual(merged["classification_statut"], "a_revoir")


    def test_current_low_confidence_veille_records_reclassify_when_evidence_exists(self):
        root = Path(__file__).resolve().parents[1]
        payload = json.loads((root / "data" / "index" / "search-index.json").read_text(encoding="utf-8"))
        items = {item["id"]: item for item in payload["items"]}
        expected = {
            "kitn_96061aaa3191a3e4": "securite_affaires_interieures",
            "kitn_aba69a514cc49408": "relations_internationales_diplomatie",
            "kitn_e7a579956a227ad0": "economie_finances_publiques",
            "kitn_a82ce519c4c7002a": "economie_finances_publiques",
            "kitn_551341cc4a8f6753": "administration_territoriale",
            "kitn_9a388152bae92e0e": "economie_finances_publiques",
            "kitn_7a2db48a52d8a293": "societe_developpement_humain",
            "kitn_9eba1702a53d3da9": "economie_finances_publiques",
            "kitn_40c3d4090cf06ccf": "relations_internationales_diplomatie",
            "kitn_0e83fdf4444db9ab": "institutions_gouvernance",
            "kitn_2e02ce77d15a7491": "economie_finances_publiques",
            "kitn_14d7a3f2f2438fd0": "societe_developpement_humain",
            "kitn_095920727ea094f0": "institutions_gouvernance",
            "kitn_01f290a7ce2805cc": "securite_affaires_interieures",
            "kitn_13f1180a8387a410": "economie_finances_publiques",
            "kitn_8562d3692c3da3c2": "societe_developpement_humain",
            "kitn_e2de67696b909b61": "relations_internationales_diplomatie",
            "kitn_8219aea4ca9fc7ac": "societe_developpement_humain",
            "kitn_fe0387dcecfd6c19": "relations_internationales_diplomatie",
            "kitn_258a8f77693582dd": "relations_internationales_diplomatie",
            "kitn_7551cfa47217c47f": "relations_internationales_diplomatie",
            "kitn_42c3f2bc688d145a": "relations_internationales_diplomatie",
            "kitn_fc964579495b1134": "institutions_gouvernance",
            "kitn_66d373ee91a7a1b9": "institutions_gouvernance",
            "veille_6a584ee9a385ae": "economie_finances_publiques",
            "kitn_6ee690abf6e43a54": "relations_internationales_diplomatie",
            "kitn_39e92d493bd309ed": "societe_developpement_humain",
            "kitn_f621c8d14a9358a5": "securite_affaires_interieures",
            "kitn_6a4459444c9d2935": "relations_internationales_diplomatie",
            "kitn_f8e188d4961999a4": "economie_finances_publiques",
            "kitn_85e8a228b10cc3df": "economie_finances_publiques",
            "kitn_bff673fa6e8be482": "economie_finances_publiques",
            "kitn_8f4f0685971e8c03": "economie_finances_publiques",
            "kitn_810f1e348067979e": "economie_finances_publiques",
            "kitn_cb07029a91c9f882": "relations_internationales_diplomatie",
            "kitn_edbe0608cbf506e3": "economie_finances_publiques",
            "kitn_393a4657365a4a3f": "economie_finances_publiques",
            "kitn_d014b7f67a6379ea": "relations_internationales_diplomatie",
            "kitn_cfde4b80381705b1": "securite_affaires_interieures",
            "kitn_a7a44e9592a47485": "securite_affaires_interieures",
            "kitn_0014b05b8810e8b9": "emploi_travail",
            "kitn_890022c59fc38e69": "emploi_travail",
            "kitn_79299331a8ee54b6": "securite_affaires_interieures",
            "kitn_29c8ecccb45aff06": "institutions_gouvernance",
            "kitn_29e017b09e13b132": "relations_internationales_diplomatie",
            "kitn_8488211ae1b53337": "economie_finances_publiques",
        }
        for item_id, expected_pole in expected.items():
            with self.subTest(item_id=item_id):
                result = _apply_veille_classification(
                    dict(items[item_id]), is_official=False, now_iso="2026-12-13T00:00:00Z"
                )
                self.assertEqual(result["pole"], expected_pole)
                self.assertIn(result["confiance_classification"], ("moyen", "eleve"))


    def test_keyword_refresh_preserves_previously_evidenced_confidence_when_pole_is_unchanged(self):
        item = {
            "id": "kitn_test_preserve_evidenced_confidence",
            "titre_original": "Notice de recherche au Maroc",
            "resume": "Présentation générale d'une démarche documentaire.",
            "resume_fr": "Présentation générale d'une démarche documentaire.",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "poles_secondaires": [],
            "lien_maroc": "direct",
            "confiance_classification": "eleve",
            "classification_statut": "classement_etaye",
        }
        result = _apply_veille_classification(
            item, is_official=False, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(result["pole"], "institutions_gouvernance")
        self.assertEqual(result["confiance_classification"], "eleve")
        self.assertEqual(result["classification_statut"], "classement_etaye")

    def test_official_moroccan_source_has_minimum_medium_confidence_without_thematic_keywords(self):
        item = {
            "id": "kitn_test_official_source_confidence_floor",
            "titre_original": "Une cérémonie institutionnelle au Maroc",
            "resume": "Une cérémonie officielle est organisée.",
            "resume_fr": "Une cérémonie officielle est organisée.",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "institutions_gouvernance",
            "lien_maroc": "direct",
        }
        result = _apply_veille_classification(
            item, is_official=True, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertIn(result["confiance_classification"], ("moyen", "eleve"))
        self.assertEqual(result["classification_statut"], "classement_etaye")



    def test_classifier_uses_french_abstract_when_original_resume_is_empty(self):
        item = {
            "id": "kitn_test_hcp_statistics_denmark_abstract",
            "titre_original": "Le Haut-Commissariat au Plan et Statistics Denmark consolident leur partenariat",
            "resume": "",
            "resume_fr": (
                "Le HCP et Statistics Denmark ont évalué leur coopération institutionnelle "
                "et confirmé une troisième phase pour 2027-2029."
            ),
            "resume_traduction_statut": "original_fr",
            "langue_originale": "fr",
            "espace": "veille",
            "type_document": "article_presse",
            "pole": "relations_internationales_diplomatie",
            "poles_secondaires": ["institutions_gouvernance"],
            "lien_maroc": "direct",
            "confiance_classification": "eleve",
            "classification_statut": "classement_etaye",
        }
        result = _apply_veille_classification(
            item, is_official=True, now_iso="2026-12-13T00:00:00Z"
        )
        self.assertEqual(result["pole"], "relations_internationales_diplomatie")
        self.assertIn("institutions_gouvernance", result["poles_secondaires"])
        self.assertEqual(result["confiance_classification"], "eleve")


if __name__ == "__main__":
    unittest.main()
