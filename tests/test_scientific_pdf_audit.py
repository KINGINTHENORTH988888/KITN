import unittest

from scripts.audit_scientific_pdf_links import classify_pdf_response, select_scientific_pdf_records


class ScientificPdfAuditTests(unittest.TestCase):
    def test_selects_only_scientific_records_with_direct_pdf_urls(self):
        index = {"items": [
            {"id": "a", "type_document": "publication_scientifique", "pdf_direct": "https://example.org/a.pdf"},
            {"id": "b", "type_document": "rapport", "pdf_direct": "https://example.org/b.pdf"},
            {"id": "c", "type_document": "publication_scientifique", "pdf_direct": None},
            {"id": "d", "type_document": "publication_scientifique", "pdf_direct": " "},
        ]}
        self.assertEqual([x["id"] for x in select_scientific_pdf_records(index)], ["a"])

    def test_rejects_invalid_index_shape(self):
        with self.assertRaises(ValueError):
            select_scientific_pdf_records({"items": {}})

    def test_classifies_pdf_by_content_type_or_magic_bytes(self):
        self.assertEqual(classify_pdf_response(200, "application/pdf; charset=binary", b""), "pdf_content_type_unconfirmed")
        self.assertEqual(classify_pdf_response(206, "application/octet-stream", b"%PDF-1.7"), "reachable_pdf")

    def test_does_not_confuse_html_reachability_with_pdf(self):
        self.assertEqual(classify_pdf_response(200, "text/html; charset=utf-8", b"<html>"), "reachable_non_pdf")

    def test_reports_http_and_network_errors(self):
        self.assertEqual(classify_pdf_response(404, "application/pdf", b"%PDF-"), "http_error")
        self.assertEqual(classify_pdf_response(None, "", b""), "network_error")

    def test_keeps_unknown_success_content_distinct(self):
        self.assertEqual(classify_pdf_response(200, "application/octet-stream", b"PK"), "reachable_unknown_content")


if __name__ == "__main__":
    unittest.main()
