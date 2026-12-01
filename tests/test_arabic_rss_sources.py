import json
import unittest
from pathlib import Path
from unittest.mock import patch

from pipeline.collectors import collect_rss_atom
from scripts.validate_alalam_rss_live import inspect_rss_payload


class TestArabicPressSources(unittest.TestCase):
    def test_alalam_ar_source_is_configured_as_filtered_arabic_watch_feed(self):
        path = Path(__file__).resolve().parents[1] / "data" / "sources.json"
        sources = json.loads(path.read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "alalam_ar")

        self.assertTrue(source["enabled"])
        self.assertEqual(source["type"], "rss_atom")
        self.assertEqual(source["target_space"], "veille")
        self.assertEqual(source["lang_hint"], "ar")
        self.assertEqual(source["default_doc_type"], "article_presse")
        self.assertEqual(source["url"], "https://www.alalam.ma/xml/syndication.rss")
        self.assertEqual(source["domain"], "www.alalam.ma")
        self.assertEqual(source["max_items"], 25)
        self.assertIn("الأمن", source["include_title_tokens"])
        self.assertIn("رياضة", source["exclude_title_tokens"])

    def test_live_rss_inspector_counts_entries_and_applies_watch_filters(self):
        source = {
            "include_title_tokens": ["الأمن", "الميزانية"],
            "exclude_title_tokens": ["رياضة"],
        }
        payload = """<?xml version="1.0" encoding="UTF-8"?>
        <rss><channel>
          <item><title>الأمن الوطني في المغرب</title><description>تقرير</description></item>
          <item><title>أخبار رياضة</title><description>مباراة</description></item>
          <item><title>مقال ثقافي</title><description>فن</description></item>
        </channel></rss>"""
        self.assertEqual(
            inspect_rss_payload(payload, source),
            {"feed_entries": 3, "relevant_entries": 1, "filtered_entries": 2},
        )

    def test_live_rss_inspector_handles_atom_namespaces(self):
        payload = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry><title>الميزانية العمومية</title><summary>الحكومة</summary></entry>
        </feed>"""
        self.assertEqual(
            inspect_rss_payload(payload, {"include_title_tokens": ["الميزانية"]}),
            {"feed_entries": 1, "relevant_entries": 1, "filtered_entries": 0},
        )

    def test_live_rss_inspector_reports_empty_feed(self):
        self.assertEqual(
            inspect_rss_payload("<rss><channel /></rss>", {}),
            {"feed_entries": 0, "relevant_entries": 0, "filtered_entries": 0},
        )

    def test_alalam_feed_keeps_relevant_arabic_public_affairs_and_excludes_sports(self):
        config_path = Path(__file__).resolve().parents[1] / "data" / "sources.json"
        sources = json.loads(config_path.read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "alalam_ar")
        feed = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel>
          <item>
            <title>الشرطة في فاس توقف جانحا</title>
            <link>https://www.alalam.ma/article-security.html</link>
            <description>بلاغ حول تدخل أمني في فاس</description>
            <pubDate>Fri, 27 Nov 2026 10:26:00 +0100</pubDate>
          </item>
          <item>
            <title>فوز فريق في مباراة كرة القدم</title>
            <link>https://www.alalam.ma/article-sport.html</link>
            <description>أخبار رياضية</description>
            <pubDate>Fri, 27 Nov 2026 10:20:00 +0100</pubDate>
          </item>
        </channel></rss>"""

        with patch("pipeline.collectors._fetch_text", return_value=feed):
            items = collect_rss_atom(source)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "الشرطة في فاس توقف جانحا")
        self.assertEqual(items[0]["source_lang_hint"], "ar")
        self.assertEqual(items[0]["espace"], "veille")
        self.assertEqual(items[0]["default_doc_type"], "article_presse")
        self.assertEqual(items[0]["published_date"], "2026-11-27")
        self.assertIn("تدخل أمني", items[0]["abstract"])


    def test_hespress_fr_is_preserved_but_suspended_while_official_feed_returns_403(self):
        config_path = Path(__file__).resolve().parents[1] / "data" / "sources.json"
        sources = json.loads(config_path.read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "hespress_fr")

        self.assertFalse(source["enabled"])
        self.assertFalse(source.get("validation_candidate", False))
        self.assertEqual(source["url"], "https://fr.hespress.com/feed")
        self.assertEqual(source["domain"], "fr.hespress.com")
        self.assertEqual(source["target_space"], "veille")
        self.assertIn("gouvernement", source["include_title_tokens"])
        self.assertIn("football", source["exclude_title_tokens"])

    def test_hespress_ar_uses_official_rss_and_keeps_public_affairs_filters(self):
        config_path = Path(__file__).resolve().parents[1] / "data" / "sources.json"
        sources = json.loads(config_path.read_text(encoding="utf-8"))
        source = next(item for item in sources if item.get("id") == "hespress_ar")

        # Hespress currently answers HTTP 403 from CI; keep the source definition
        # and filters, but do not schedule a feed that cannot be fetched.
        self.assertFalse(source["enabled"])
        self.assertEqual(source["type"], "rss_atom")
        self.assertEqual(source["url"], "https://www.hespress.com/feed")
        self.assertEqual(source["domain"], "www.hespress.com")
        self.assertEqual(source["target_space"], "veille")
        self.assertEqual(source["lang_hint"], "ar")
        self.assertEqual(source["default_doc_type"], "article_presse")
        self.assertIn("الشرطة", source["include_title_tokens"])
        self.assertIn("الميزانية", source["include_title_tokens"])
        self.assertIn("كرة القدم", source["exclude_title_tokens"])

        feed = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel>
          <item>
            <title>الشرطة تعلن إجراءات جديدة لتعزيز الأمن في المدن</title>
            <link>https://www.hespress.com/security-example.html</link>
            <description>إجراءات مرتبطة بالأمن والسلامة العامة.</description>
            <pubDate>Mon, 30 Nov 2026 02:20:00 +0000</pubDate>
          </item>
          <item>
            <title>مباراة كرة القدم تنتهي بفوز الفريق المحلي</title>
            <link>https://www.hespress.com/sport-example.html</link>
            <description>تفاصيل اللقاء الرياضي.</description>
            <pubDate>Mon, 30 Nov 2026 02:10:00 +0000</pubDate>
          </item>
          <item>
            <title>مقال ثقافي حول السينما المغربية</title>
            <link>https://www.hespress.com/culture-example.html</link>
            <description>قراءة في الإنتاج السينمائي.</description>
            <pubDate>Mon, 30 Nov 2026 02:00:00 +0000</pubDate>
          </item>
        </channel></rss>"""

        with patch("pipeline.collectors._fetch_text", return_value=feed):
            items = collect_rss_atom(source)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "الشرطة تعلن إجراءات جديدة لتعزيز الأمن في المدن")
        self.assertEqual(items[0]["url"], "https://www.hespress.com/security-example.html")
        self.assertEqual(items[0]["source_lang_hint"], "ar")
        self.assertEqual(items[0]["espace"], "veille")
        self.assertEqual(items[0]["default_doc_type"], "article_presse")
        self.assertEqual(items[0]["published_date"], "2026-11-30")


if __name__ == "__main__":
    unittest.main()
