"""Regression tests for official Emploi Public competition extraction and qualification."""
import json
import unittest
from pathlib import Path
from urllib.parse import unquote
from unittest.mock import MagicMock, Mock, patch
from urllib.error import URLError

from pipeline.collectors import (
    _PdfTooLargeError,
    _emploi_date,
    _extract_competition_pdf_diploma,
    _fetch_pdf_bytes,
    _fetch_text,
    _is_priority_competition_for_diploma_extraction,
    collect_emploi_public,
)
from pipeline.competition_matching import classify_competition_notice
from pipeline.processors import process_raw_item
from pipeline.run_pipeline import _content_fingerprint, _merge_preserving_rich_fields


DETAIL_URL = "https://www.emploi-public.ma/fr/concours/details/1234567890abcdef1234567890abcdef"


class TestEmploiPublicCompetitionExtraction(unittest.TestCase):
    def test_fetch_text_retries_transient_timeout_before_returning_page(self):
        response = Mock()
        response.read.return_value = b"<html>ok</html>"
        response.headers.get_content_charset.return_value = "utf-8"
        manager = MagicMock()
        manager.__enter__.return_value = response
        with (
            patch("pipeline.collectors.urlopen", side_effect=[
                URLError(TimeoutError("timed out")),
                manager,
            ]),
            patch("pipeline.collectors.time.sleep") as sleep,
            patch("pipeline.collectors._wait_for_openalex_slot"),
        ):
            content = _fetch_text("https://www.emploi-public.ma/fr/concours-liste?page=1")

        self.assertEqual(content, "<html>ok</html>")
        sleep.assert_called_once_with(1)

    def test_listing_timeout_does_not_discard_other_official_listing_pages(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours administrateur</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute : Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        </body></html>
        """
        with patch(
            "pipeline.collectors._fetch_text",
            side_effect=[TimeoutError("listing timeout"), listing, detail],
        ):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "listing_urls": [
                    "https://www.emploi-public.ma/ar/قائمة-المباريات",
                    "https://www.emploi-public.ma/fr/concours-liste?page=1",
                ],
                "max_items": 5,
            })

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["url"], DETAIL_URL)
        self.assertIn("listing timeout", items[0]["statistics_collection_warnings"][0])

    def test_all_listing_timeouts_are_reported_as_a_source_error(self):
        with patch(
            "pipeline.collectors._fetch_text",
            side_effect=[TimeoutError("Arabic timeout"), TimeoutError("French timeout")],
        ):
            with self.assertRaisesRegex(RuntimeError, "Arabic timeout.*French timeout"):
                collect_emploi_public({
                    "id": "emploi_public_maroc",
                    "listing_urls": [
                        "https://www.emploi-public.ma/ar/قائمة-المباريات",
                        "https://www.emploi-public.ma/fr/concours-liste?page=1",
                    ],
                    "max_items": 5,
                })

    def test_extracts_official_requirements_and_preserves_detail_link(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours de recrutement de Ministère X</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute : Ministère de l'Économie et des Finances
        Grade : Administrateur 2ème grade - échelle 11
        Nombre de postes : 12
        Diplôme requis : Master ou diplôme reconnu équivalent
        Spécialité : Gestion, marketing, management ou économie
        Conditions de participation : Nationalité marocaine
        Code du concours : ABC123
        Âge maximum : 45 ans
        Délai de dépôt des candidatures : 15/12/2026
        Date du concours : 20/12/2026
        Date de publication : 01/11/2026
        Téléchargement
        <a href="/media/avis.pdf">Arrêté du concours</a>
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })

        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["url"], DETAIL_URL)
        self.assertEqual(item["concours"]["administration"], "Ministère de l'Économie et des Finances")
        self.assertIn("Master", item["concours"]["diploma"])
        self.assertIn("Gestion", item["concours"]["specialty"])
        self.assertIn("management", item["concours"]["specialty"])
        self.assertIn("Nationalité marocaine", item["concours"]["conditions"])
        self.assertNotIn("ABC123", item["concours"]["conditions"])
        self.assertEqual(item["concours"]["age"], "45 ans")
        self.assertEqual(item["concours"]["posts"], 12)
        self.assertEqual(item["concours"]["code"], "ABC123")
        self.assertEqual(item["concours"]["document_url"], "https://www.emploi-public.ma/media/avis.pdf")
        self.assertTrue(item["texte_integral_disponible"])
        self.assertEqual(item["concours"]["deadline_date"], "2026-12-15")
        self.assertEqual(item["concours"]["published_date"], "01/11/2026")
        self.assertEqual(item["published_date"], "2026-11-01")

    def test_extracts_administration_organisatrice_label_used_by_official_portal(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours administrateur</a></body></html>'
        detail = """
        <html><body>
        Administration organisatrice : Ministère de la Santé et de la Protection sociale
        Description
        Grade : Administrateur 2ème grade - échelle 11
        Spécialité : Gestion et management
        Nombre de postes : 100
        Délai de dépôt des candidatures : 31/12/2026
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })

        self.assertEqual(len(items), 1)
        self.assertEqual(
            items[0]["concours"]["administration"],
            "Ministère de la Santé et de la Protection sociale",
        )
        self.assertEqual(items[0]["concours"]["grade"], "Administrateur 2ème grade - échelle 11")
        self.assertEqual(items[0]["concours"]["posts"], 100)
        self.assertEqual(items[0]["concours"]["deadline_date"], "2026-12-31")

    def test_grade_extraction_stops_before_diploma_and_specialty_fields(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours administrateur</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        Conditions de participation : Nationalité marocaine
        Nombre de postes : 3
        Délai de dépôt des candidatures 15/12/2026
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["concours"]["grade"], "Administrateur 2ème grade - échelle 11")
        self.assertEqual(items[0]["concours"]["diploma"], "Master")
        self.assertEqual(items[0]["concours"]["specialty"], "Gestion")
        self.assertEqual(items[0]["concours"]["conditions"], "Nationalité marocaine")

    def test_missing_official_publication_date_is_not_inferred_from_exam_or_deadline(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours administrateur</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        Délai de dépôt des candidatures 15/12/2026
        Date du concours 20/12/2026
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        self.assertIsNone(items[0]["published_date"])
        self.assertEqual(items[0]["concours"]["deadline_date"], "2026-12-15")

    def test_realistic_employment_portal_layout_stops_specialty_before_post_count_and_captures_spaced_code(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours de recrutement de Administrateur 2ème grade - Echelle 11 Ministère X</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute Ministère X
        Délai de dépôt des candidatures 15 Décembre 2026 - 16:30
        Date du concours 31 Janvier 2027
        Date de publication 24 Novembre 2026
        Téléchargement
        <a href="/media/arrete.pdf">Arrêté d'ouverture du concours</a>
        Description
        Grade : Administrateur 2ème grade - echelle 11
        Spécialité : Gestion administrative et financière / Finance / Marketing stratégique / Communication
        Nombre de postes : 38
        Type de recrutement : Recrutement régulier
        Type de dépôt : dépôt en ligne
        Site de dépôt : https://concoours.agriculture.gov.ma/
        Code du concours : C 44904/26
        Administration organisatrice Ministère X
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["concours"]["specialty"], "Gestion administrative et financière / Finance / Marketing stratégique / Communication")
        self.assertEqual(item["concours"]["posts"], 38)
        self.assertEqual(item["concours"]["code"], "C 44904/26")
        self.assertEqual(item["concours"]["deadline_date"], "2026-12-15")
        self.assertEqual(item["concours"]["exam_date"], "31 Janvier 2027")
        self.assertEqual(item["concours"]["published_date_iso"], "2026-11-24")
        self.assertEqual(item["pdf_url"], "https://www.emploi-public.ma/media/arrete.pdf")

    def test_invalid_publication_date_is_not_shown_as_an_official_date(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute : Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        Date de publication : 31/02/2026
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        self.assertIsNone(items[0]["published_date"])
        self.assertEqual(items[0]["concours"]["published_date"], "")
        self.assertEqual(items[0]["concours"]["published_date_raw"], "31/02/2026")

    def test_invalid_calendar_dates_are_not_normalized(self):
        self.assertIsNone(_emploi_date("31/02/2026"))
        self.assertIsNone(_emploi_date("32 mars 2026"))
        self.assertEqual(_emploi_date("15/12/2026"), "2026-12-15")
        self.assertEqual(_emploi_date("15 décembre 2026"), "2026-12-15")

    def test_arabic_month_names_are_parsed_without_losing_calendar_validation(self):
        self.assertEqual(_emploi_date("15 دجنبر 2026"), "2026-12-15")
        self.assertEqual(_emploi_date("24 نونبر 2026"), "2026-11-24")
        self.assertEqual(_emploi_date("31 فبراير 2026"), None)

    def test_pdf_download_rejects_oversize_content_length_before_reading_body(self):
        response = Mock()
        response.headers = {"Content-Length": "5"}
        response.read = Mock()
        manager = MagicMock()
        manager.__enter__.return_value = response
        with (
            patch("pipeline.collectors.urlopen", return_value=manager),
            patch("pipeline.collectors._wait_for_openalex_slot"),
            self.assertRaises(_PdfTooLargeError),
        ):
            _fetch_pdf_bytes("https://www.emploi-public.ma/notice.pdf", max_bytes=4)
        response.read.assert_not_called()

    def test_pdf_download_bounds_stream_when_content_length_is_missing(self):
        response = Mock()
        response.headers = {}
        response.read.return_value = b"12345"
        manager = MagicMock()
        manager.__enter__.return_value = response
        with (
            patch("pipeline.collectors.urlopen", return_value=manager),
            patch("pipeline.collectors._wait_for_openalex_slot"),
            self.assertRaises(_PdfTooLargeError),
        ):
            _fetch_pdf_bytes("https://www.emploi-public.ma/notice.pdf", max_bytes=4)
        response.read.assert_called_once_with(5)

    def test_oversized_competition_pdf_keeps_explicit_size_diagnostic(self):
        with patch(
            "pipeline.collectors._fetch_pdf_bytes",
            side_effect=_PdfTooLargeError("too large"),
        ):
            result = _extract_competition_pdf_diploma(
                "https://www.emploi-public.ma/ar/تحميل/المباريات/arrete/large",
                "https://www.emploi-public.ma/ar/تفاصيل/المباريات/large",
            )
        self.assertEqual(result["diploma_extraction_status"], "pdf_too_large")

    def test_scanned_official_pdf_without_extractable_text_does_not_invent_a_degree(self):
        pdf_page = Mock()
        pdf_page.extract_text.return_value = ""
        pdf_reader = Mock()
        pdf_reader.pages = [pdf_page]
        with (
            patch("pipeline.collectors._fetch_pdf_bytes", return_value=b"%PDF-image-only"),
            patch("pipeline.collectors.PdfReader", return_value=pdf_reader),
        ):
            result = _extract_competition_pdf_diploma(
                "https://www.emploi-public.ma/ar/تحميل/المباريات/arrete/example",
                "https://www.emploi-public.ma/ar/تفاصيل/المباريات/example",
            )
        self.assertNotIn("diploma", result)
        self.assertEqual(result["diploma_extraction_status"], "no_text_extracted")
        self.assertEqual(result["diploma_pdf_text_chars"], 0)

    def test_readable_official_pdf_without_degree_terms_is_distinct_from_scanned_pdf(self):
        pdf_page = Mock()
        pdf_page.extract_text.return_value = "Avis de concours. Les candidats doivent respecter les conditions."
        pdf_reader = Mock()
        pdf_reader.pages = [pdf_page]
        with (
            patch("pipeline.collectors._fetch_pdf_bytes", return_value=b"%PDF-readable"),
            patch("pipeline.collectors.PdfReader", return_value=pdf_reader),
        ):
            result = _extract_competition_pdf_diploma(
                "https://www.emploi-public.ma/ar/تحميل/المباريات/arrete/readable",
                "https://www.emploi-public.ma/ar/تفاصيل/المباريات/readable",
            )
        self.assertNotIn("diploma", result)
        self.assertEqual(result["diploma_extraction_status"], "no_degree_evidence")
        self.assertGreater(result["diploma_pdf_text_chars"], 0)

    def test_source_configuration_covers_official_arabic_and_french_lists(self):
        config_path = Path(__file__).resolve().parents[1] / "data" / "sources.json"
        sources = json.loads(config_path.read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "emploi_public_maroc")
        self.assertEqual(source["type"], "emploi_public")
        self.assertGreaterEqual(source["max_items"], 20)
        self.assertTrue(any("/ar/" in url and "قائمة" in unquote(url) for url in source["listing_urls"]))
        self.assertEqual(source["listing_urls"][0], "https://www.emploi-public.ma/fr/concours-liste")
        self.assertFalse(any("/fr/concours-liste?page=1" in url for url in source["listing_urls"]))
        self.assertTrue(any("/fr/concours-liste?page=2" in url for url in source["listing_urls"]))
        # The official homepage exposes current competitions and acts as a
        # fallback when the dedicated listing endpoints time out.
        self.assertIn("https://www.emploi-public.ma/fr/", source["listing_urls"])
        self.assertIn("https://www.emploi-public.ma/ar/", source["listing_urls"])

    def test_priority_diploma_extraction_targets_only_requested_competition_categories(self):
        self.assertTrue(_is_priority_competition_for_diploma_extraction(
            "Cadre supérieur", "Concours d'accès à l'IRAT"
        ))
        self.assertTrue(_is_priority_competition_for_diploma_extraction(
            "Commissaire de police", "Concours de recrutement DGSN"
        ))
        self.assertTrue(_is_priority_competition_for_diploma_extraction(
            "Administrateur 2ème grade - échelle 11", "Concours de recrutement"
        ))
        self.assertTrue(_is_priority_competition_for_diploma_extraction(
            "متصرف من الدرجة الثانية - السلم 11", "مباراة توظيف"
        ))
        self.assertFalse(_is_priority_competition_for_diploma_extraction(
            "Administrateur 3ème grade - échelle 10", "Concours de recrutement"
        ))
        self.assertFalse(_is_priority_competition_for_diploma_extraction(
            "Administrateur 2ème grade - échelle 10", "Concours de recrutement"
        ))
        self.assertFalse(_is_priority_competition_for_diploma_extraction(
            "Commissaire Judiciaire 2ème grade - échelle 11",
            "Concours de recrutement",
            "Ministère de la Justice",
        ))
        self.assertFalse(_is_priority_competition_for_diploma_extraction(
            "Technicien de 4ème grade", "Concours de recrutement"
        ))

    def test_commissaire_pdf_target_requires_dgsn_context(self):
        self.assertTrue(_is_priority_competition_for_diploma_extraction(
            "Commissaire principal", "Concours de recrutement",
            "Direction générale de la sûreté nationale",
        ))
        self.assertTrue(_is_priority_competition_for_diploma_extraction(
            "عميد شرطة", "مباراة توظيف",
            "المديرية العامة للأمن الوطني",
        ))
        self.assertFalse(_is_priority_competition_for_diploma_extraction(
            "Commissaire Judiciaire", "Concours de recrutement",
            "Ministère de la Justice",
        ))

    def test_irat_notice_attempts_official_pdf_diploma_extraction(self):
        detail_url = "https://www.emploi-public.ma/fr/concours/details/aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        listing = f'<html><body><a href="{detail_url}">Concours d\'accès à l\'IRAT</a></body></html>'
        detail = """
        <html><body>
        Administration organisatrice : Ministère de l'Intérieur
        Grade : Cadre supérieur - échelle 11
        Délai de dépôt des candidatures : 15/12/2026
        <a href="/media/arrete-irat.pdf">Arrêté d'ouverture du concours</a>
        </body></html>
        """
        pdf_page = Mock()
        pdf_page.extract_text.return_value = "Les candidats doivent être titulaires d'un Master."
        pdf_reader = Mock()
        pdf_reader.pages = [pdf_page]
        with (
            patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]),
            patch("pipeline.collectors._fetch_pdf_bytes", return_value=b"%PDF-IRAT") as fetch_pdf,
            patch("pipeline.collectors.PdfReader", return_value=pdf_reader),
        ):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        fetch_pdf.assert_called_once()
        self.assertEqual(items[0]["concours"]["diploma"], "Master")
        self.assertEqual(items[0]["concours"]["diploma_source"], "pdf_officiel")
        self.assertEqual(items[0]["concours"]["diploma_extraction_status"], "extracted")

    def test_judicial_commissaire_notice_does_not_trigger_dgsn_pdf_extraction(self):
        detail_url = "https://www.emploi-public.ma/fr/concours/details/cccccccc-dddd-eeee-ffff-aaaaaaaaaaaa"
        listing = f'<html><body><a href="{detail_url}">Commissaire Judiciaire 2ème grade - echelle 11</a></body></html>'
        detail = """
        <html><body>
        Administration organisatrice : Ministère de la Justice
        Grade : Commissaire Judiciaire 2ème grade - échelle 11
        Spécialité : Droit
        <a href="/media/arrete.pdf">Arrêté d'ouverture du concours</a>
        </body></html>
        """
        with (
            patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]),
            patch("pipeline.collectors._fetch_pdf_bytes") as fetch_pdf,
        ):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        fetch_pdf.assert_not_called()
        self.assertEqual(
            items[0]["concours"]["diploma_extraction_status"],
            "not_attempted_non_priority",
        )

    def test_diploma_extraction_status_distinguishes_official_page_from_missing_pdf(self):
        detail_url = "https://www.emploi-public.ma/fr/concours/details/bbbbbbbb-cccc-dddd-eeee-ffffffffffff"
        listing = f'<html><body><a href="{detail_url}">Avis de concours administrateur</a></body></html>'
        detail_with_diploma = """
        <html><body>
        Administration organisatrice : Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        </body></html>
        """
        detail_without_diploma = """
        <html><body>
        Administration organisatrice : Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Spécialité : Gestion
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[
            listing, detail_with_diploma, listing, detail_without_diploma
        ]):
            with_diploma = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
            without_diploma = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(
            with_diploma[0]["concours"]["diploma_extraction_status"],
            "extracted_from_official_detail",
        )
        self.assertEqual(
            without_diploma[0]["concours"]["diploma_extraction_status"],
            "no_official_pdf",
        )

    def test_extracts_arabic_official_competition_details_and_pdf(self):
        detail_url = "https://www.emploi-public.ma/ar/تفاصيل/المباريات/a1c6e668-6fb2-470a-818c-6d6b8d5f574d"
        listing = f'<html><body><a href="{detail_url}">مباراة لتوظيف متصرف من الدرجة الثانية - سلم 11 وزارة الفلاحة</a></body></html>'
        detail = """
        <html><body>
        الهيئة : الدرجة : [Select]
        الإدارة المنظمة وزارة الفلاحة والصيد البحري والسيادة الغذائية - قطاع الفلاحة
        آخر أجل لإيداع الترشيحات 15 دجنبر 2026 - 16:30
        تاريخ إجراء المباراة 31 يناير 2027
        تاريخ النشر 24 نونبر 2026
        تحميل الملفات
        <a href="/ar/تحميل/المباريات/arrete/12345678">قرار فتح المباراة</a>
        معلومات عن المباراة
        الدرجة : متصرف من الدرجة الثانية - سُلمْ 11
        تخصص : التدبير الإداري والمالي / التسويق الاستراتيجي / التواصل
        عدد المناصب : 38
        نوع التوظيف : توظيف نظامي
        رمز المباراة :
        C 44904/26
        الإدارة المنظمة وزارة الفلاحة
        </body></html>
        """
        pdf_page = Mock()
        pdf_page.extract_text.return_value = "شروط الترشيح: الحاصلين على شهادة الماستر أو الماستر المتخصص"
        pdf_reader = Mock()
        pdf_reader.pages = [pdf_page]
        with (
            patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]),
            patch("pipeline.collectors._fetch_pdf_bytes", return_value=b"%PDF-test"),
            patch("pipeline.collectors.PdfReader", return_value=pdf_reader),
        ):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/ar/قائمة-المباريات",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["source_lang_hint"], "ar")
        self.assertEqual(item["concours"]["administration"], "وزارة الفلاحة والصيد البحري والسيادة الغذائية - قطاع الفلاحة")
        self.assertIn("متصرف من الدرجة الثانية", item["concours"]["grade"])
        self.assertIn("التسويق الاستراتيجي", item["concours"]["specialty"])
        self.assertEqual(item["concours"]["posts"], 38)
        self.assertEqual(item["concours"]["code"], "C 44904/26")
        self.assertEqual(item["concours"]["deadline_date"], "2026-12-15")
        self.assertEqual(item["concours"]["exam_date"], "31 يناير 2027")
        self.assertEqual(item["concours"]["published_date_iso"], "2026-11-24")
        self.assertEqual(item["pdf_url"], "https://www.emploi-public.ma/ar/تحميل/المباريات/arrete/12345678")
        self.assertEqual(item["concours"]["diploma"], "Master")
        self.assertEqual(item["concours"]["diploma_source"], "pdf_officiel")
        self.assertIn("شهادة الماستر", item["concours"]["diploma_evidence"])
        matching = classify_competition_notice({
            "title": item["title"],
            "grade": item["concours"]["grade"],
            "administration": item["concours"]["administration"],
            "diploma": item["concours"]["diploma"],
            "specialty": item["concours"]["specialty"],
            "conditions": item["concours"]["conditions"],
        })
        self.assertEqual(matching["status"], "correspondance_forte")
        processed = process_raw_item(item, {
            "id": "emploi_public_maroc",
            "name": "Emploi Public — Concours Maroc",
            "type": "emploi_public",
        }, bypass_relevance=True)
        self.assertEqual(processed["concours"]["diploma_source"], "pdf_officiel")
        self.assertEqual(processed["concours"]["matching"]["status"], "correspondance_forte")

    def test_rejects_external_host_even_when_path_looks_like_official_notice(self):
        external_url = "https://attacker.example/fr/concours/details/1234567890abcdef1234567890abcdef"
        listing = f'<html><body><a href="{external_url}">Avis de concours</a></body></html>'
        with patch("pipeline.collectors._fetch_text", return_value=listing) as fetch:
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(items, [])
        fetch.assert_called_once()

    def test_french_and_arabic_listing_links_for_same_notice_are_deduplicated_by_uuid(self):
        notice_id = "1234567890abcdef1234567890abcdef"
        french_detail = f"https://www.emploi-public.ma/fr/concours/details/{notice_id}"
        arabic_detail = f"https://www.emploi-public.ma/ar/تفاصيل/المباريات/{notice_id}"
        french_listing = f'<html><body><a href="{french_detail}">Avis de concours administrateur</a></body></html>'
        arabic_listing = f'<html><body><a href="{arabic_detail}">مباراة توظيف متصرف</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[french_listing, arabic_listing, detail]) as fetch:
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "listing_urls": [
                    "https://www.emploi-public.ma/fr/concours-liste?page=1",
                    "https://www.emploi-public.ma/ar/قائمة-المباريات",
                ],
                "max_items": 10,
            })
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["url"], french_detail)
        self.assertEqual(fetch.call_count, 3)

    def test_external_pdf_link_is_not_published_as_an_official_document(self):
        listing = f'<html><body><a href="{DETAIL_URL}">Avis de concours</a></body></html>'
        detail = """
        <html><body>
        Administration qui recrute : Ministère X
        Grade : Administrateur 2ème grade - échelle 11
        Diplôme requis : Master
        Spécialité : Gestion
        <a href="https://attacker.example/fake-official.pdf">Arrêté du concours</a>
        </body></html>
        """
        with patch("pipeline.collectors._fetch_text", side_effect=[listing, detail]):
            items = collect_emploi_public({
                "id": "emploi_public_maroc",
                "url": "https://www.emploi-public.ma/fr/concours-liste?page=1",
                "max_items": 5,
            })
        self.assertEqual(len(items), 1)
        self.assertIsNone(items[0]["pdf_url"])
        self.assertFalse(items[0]["texte_integral_disponible"])

    def test_refresh_merges_competition_metadata_and_changes_fingerprint(self):
        existing = {"id": "notice-1", "titre_original": "Administrateur 2ème grade", "source_id": "emploi_public_maroc"}
        incoming = {
            "id": "notice-1",
            "titre_original": "Administrateur 2ème grade",
            "source_id": "emploi_public_maroc",
            "concours": {
                "grade": "Administrateur 2ème grade - échelle 11",
                "specialty": "Gestion",
                "matching": {"status": "correspondance_forte"},
            },
        }
        before = _content_fingerprint(existing)
        merged, changed = _merge_preserving_rich_fields(existing, incoming, "2026-11-29T12:00:00Z")
        self.assertTrue(changed)
        self.assertNotEqual(before, _content_fingerprint(merged))
        self.assertEqual(merged["concours"]["matching"]["status"], "correspondance_forte")

    def test_refresh_reclassifies_using_preserved_requirements_when_extraction_is_partial(self):
        existing = {
            "id": "notice-2",
            "titre_original": "Administrateur 2ème grade - échelle 11",
            "source_id": "emploi_public_maroc",
            "concours": {
                "grade": "Administrateur 2ème grade - échelle 11",
                "administration": "Ministère X",
                "diploma": "Master",
                "specialty": "Gestion et marketing",
                "matching": {"status": "correspondance_forte"},
            },
        }
        incoming = {
            "id": "notice-2",
            "titre_original": "Administrateur 2ème grade - échelle 11",
            "source_id": "emploi_public_maroc",
            "concours": {
                "grade": "Administrateur 2ème grade - échelle 11",
                "administration": "Ministère X",
                "diploma": "",
                "specialty": "",
                "matching": {"status": "a_verifier"},
            },
        }
        merged, _changed = _merge_preserving_rich_fields(existing, incoming, "2026-11-29T12:00:00Z")
        self.assertEqual(merged["concours"]["diploma"], "Master")
        self.assertEqual(merged["concours"]["specialty"], "Gestion et marketing")
        self.assertEqual(merged["concours"]["matching"]["status"], "correspondance_forte")

    def test_refresh_persists_reclassified_match_even_when_source_fields_are_unchanged(self):
        existing = {
            "id": "notice-3",
            "titre_original": "Administrateur 2ème grade - échelle 11",
            "source_id": "emploi_public_maroc",
            "concours": {
                "grade": "Administrateur 2ème grade - échelle 11",
                "administration": "Ministère X",
                "diploma": "Master",
                "specialty": "Gestion",
                "matching": {"status": "a_verifier"},
            },
        }
        incoming = {
            "id": "notice-3",
            "titre_original": "Administrateur 2ème grade - échelle 11",
            "source_id": "emploi_public_maroc",
            "concours": {
                "grade": "Administrateur 2ème grade - échelle 11",
                "administration": "Ministère X",
                "diploma": "Master",
                "specialty": "Gestion",
                "matching": {"status": "a_verifier"},
            },
        }
        merged, changed = _merge_preserving_rich_fields(existing, incoming, "2026-11-29T12:00:00Z")
        self.assertTrue(changed)
        self.assertEqual(merged["concours"]["matching"]["status"], "correspondance_forte")

    def test_processed_notice_gets_profile_match_without_claiming_eligibility(self):
        raw = {
            "title": "Administrateur 2ème grade - échelle 11",
            "abstract": "Concours de recrutement de la fonction publique au Maroc. Administration : Ministère X. Grade : Administrateur 2ème grade.",
            "url": DETAIL_URL,
            "default_doc_type": "concours",
            "espace": "academy",
            "concours": {
                "administration": "Ministère X",
                "grade": "Administrateur 2ème grade - échelle 11",
                "diploma": "Master",
                "specialty": "Gestion et marketing",
                "published_date": "",
                "published_date_raw": "31/02/2026",
                "published_date_iso": None,
                "detail_url": DETAIL_URL,
            },
        }
        processed = process_raw_item(raw, {
            "id": "emploi_public_maroc",
            "name": "Emploi Public — Concours Maroc",
            "target_space": "academy",
        }, now_iso="2026-11-29T12:00:00Z")
        self.assertIsNotNone(processed)
        self.assertEqual(processed["concours"]["matching"]["status"], "correspondance_forte")
        self.assertFalse(processed["concours"]["matching"]["eligibility_certified"])
        self.assertEqual(processed["concours"]["published_date_raw"], "31/02/2026")
        self.assertIsNone(processed["concours"]["published_date_iso"])


if __name__ == "__main__":
    unittest.main()
