import json
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch
from urllib.error import HTTPError
from email.message import Message
from io import BytesIO
from datetime import datetime, timezone
from email.utils import format_datetime

from pipeline.collectors import (
    _fetch_text,
    _openalex_cursor_url,
    _openalex_rate_limit_reason,
    _retry_delay_seconds,
    collect_openalex,
)


def _work(title):
    return {
        "id": "https://openalex.org/W123",
        "display_name": title,
        "publication_year": 2025,
        "authorships": [],
        "keywords": [],
    }


class TestOpenAlexPagination(unittest.TestCase):
    def test_cursor_url_never_places_api_key_in_query_string(self):
        url = "https://api.openalex.org/works?search=Morocco&api_key=old&per-page=5"
        result = _openalex_cursor_url(url, "*", 10, api_key="new-secret")
        query = parse_qs(urlsplit(result).query)
        self.assertNotIn("api_key", query)
        self.assertEqual(query["per-page"], ["10"])
        self.assertEqual(query["cursor"], ["*"])
        self.assertEqual(query["search"], ["Morocco"])

    def test_all_configured_openalex_sources_request_one_hundred_results_per_call(self):
        sources = json.loads(
            (Path(__file__).resolve().parents[1] / "data" / "sources.json").read_text(encoding="utf-8")
        )
        openalex_sources = [source for source in sources if source.get("type") == "openalex"]
        self.assertEqual(len(openalex_sources), 6)
        for source in openalex_sources:
            query = parse_qs(urlsplit(source["url"]).query)
            self.assertEqual(query["per-page"], ["100"], source["id"])
            self.assertLessEqual(source["max_items"], 100)

    def test_configured_page_size_is_clamped_to_openalex_maximum(self):
        page = {
            "meta": {"next_cursor": None},
            "results": [_work("Résultat avec page size plafonnée")],
        }
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=150",
            "page_size": 150,
            "max_items": 150,
        }

        with (
            patch.dict("os.environ", {"OPENALEX_API_KEY": "test-openalex-key"}),
            patch("pipeline.collectors._fetch_text", return_value=json.dumps(page)) as fetch,
        ):
            collect_openalex(source)

        query = parse_qs(urlsplit(fetch.call_args.args[0]).query)
        self.assertEqual(query["per-page"], ["100"])

    def test_collects_multiple_cursor_pages_up_to_source_limit(self):
        pages = [
            {
                "meta": {"next_cursor": "cursor-page-2"},
                "results": [_work("Étude sur la gouvernance au Maroc")],
            },
            {
                "meta": {"next_cursor": None},
                "results": [_work("Étude sur les finances publiques au Maroc")],
            },
        ]
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=1&filter=type%3Aarticle",
            "max_items": 2,
            "lang_hint": "en",
        }

        with (
            patch.dict("os.environ", {"OPENALEX_API_KEY": "test-openalex-key"}),
            patch(
                "pipeline.collectors._fetch_text",
                side_effect=[json.dumps(page) for page in pages],
            ) as fetch,
        ):
            items = collect_openalex(source)

        self.assertEqual(len(items), 2)
        self.assertEqual(fetch.call_count, 2)
        first_query = parse_qs(urlsplit(fetch.call_args_list[0].args[0]).query)
        second_query = parse_qs(urlsplit(fetch.call_args_list[1].args[0]).query)
        self.assertEqual(first_query["cursor"], ["*"])
        self.assertEqual(first_query["per-page"], ["1"])
        self.assertEqual(second_query["cursor"], ["cursor-page-2"])
        self.assertEqual(second_query["filter"], ["type:article"])
        self.assertNotIn("api_key", first_query)
        self.assertEqual(
            fetch.call_args_list[0].kwargs["extra_headers"],
            {"Authorization": "Bearer test-openalex-key"},
        )

    def test_source_limit_stops_pagination_without_losing_existing_cap(self):
        page = {
            "meta": {"next_cursor": "cursor-page-2"},
            "results": [_work("Premier résultat"), _work("Deuxième résultat")],
        }
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=2",
            "max_items": 2,
        }

        with patch("pipeline.collectors._fetch_text", return_value=json.dumps(page)) as fetch:
            items = collect_openalex(source)

        self.assertEqual(len(items), 2)
        fetch.assert_called_once()

    def test_repeated_cursor_stops_to_prevent_infinite_loop(self):
        page = {
            "meta": {"next_cursor": "same-cursor"},
            "results": [_work("Premier résultat")],
        }
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=1",
            "max_items": 3,
        }

        with (
            patch.dict("os.environ", {"OPENALEX_API_KEY": "test-openalex-key"}),
            patch(
                "pipeline.collectors._fetch_text",
                side_effect=[json.dumps(page), json.dumps(page)],
            ) as fetch,
        ):
            items = collect_openalex(source)

        self.assertEqual(len(items), 2)
        self.assertEqual(fetch.call_count, 2)


    def test_retry_after_seconds_is_respected_with_bounded_jitter(self):
        with patch("pipeline.collectors.random.uniform", return_value=0.5):
            delay = _retry_delay_seconds("10", attempt=0)
        self.assertEqual(delay, 10.5)

    def test_retry_after_http_date_is_parsed(self):
        now = datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc)
        retry_at = datetime(2026, 11, 28, 12, 0, 30, tzinfo=timezone.utc)
        with patch("pipeline.collectors.random.uniform", return_value=0):
            delay = _retry_delay_seconds(format_datetime(retry_at), attempt=0, now=now)
        self.assertEqual(delay, 30)

    def test_retry_after_longer_than_two_minutes_is_not_retried(self):
        self.assertIsNone(_retry_delay_seconds("180", attempt=0))

    def test_invalid_retry_after_uses_bounded_exponential_backoff(self):
        with patch("pipeline.collectors.random.uniform", return_value=0):
            delay = _retry_delay_seconds("not-a-date", attempt=2)
        self.assertEqual(delay, 8)

    def test_openalex_rate_limit_reason_accepts_documented_top_level_and_nested_payloads(self):
        self.assertEqual(_openalex_rate_limit_reason({"reason": " DAILY_BUDGET "}), "daily_budget")
        self.assertEqual(_openalex_rate_limit_reason({"error": {"reason": "requests_per_second"}}), "requests_per_second")
        self.assertEqual(_openalex_rate_limit_reason({"reason": None, "error": "Too Many Requests"}), "")
        self.assertEqual(_openalex_rate_limit_reason({}), "")

    def test_daily_budget_429_opens_circuit_without_sleeping_or_retrying(self):
        headers = Message()
        headers["Retry-After"] = "1"
        body = json.dumps({"reason": "daily_budget"}).encode("utf-8")
        error = HTTPError(
            "https://api.openalex.org/works",
            429,
            "Too Many Requests",
            headers,
            BytesIO(body),
        )
        with (
            patch("pipeline.collectors._wait_for_openalex_slot"),
            patch("pipeline.collectors.urlopen", side_effect=error),
            patch("pipeline.collectors.time.sleep") as sleep,
            patch("pipeline.collectors._openalex_record_rate_limit") as record_limit,
        ):
            with self.assertRaises(HTTPError):
                _fetch_text("https://api.openalex.org/works")

        sleep.assert_not_called()
        record_limit.assert_called_once()

    def test_inactive_api_key_returns_actionable_error_without_leaking_key(self):
        headers = Message()
        body = json.dumps({
            "error": "Forbidden",
            "code": "key_not_activated",
            "message": "Verify your email to activate this key",
        }).encode("utf-8")
        error = HTTPError(
            "https://api.openalex.org/works",
            403,
            "Forbidden",
            headers,
            BytesIO(body),
        )
        with (
            patch("pipeline.collectors._wait_for_openalex_slot"),
            patch("pipeline.collectors.urlopen", side_effect=error),
        ):
            with self.assertRaisesRegex(RuntimeError, "n'est pas activée"):
                _fetch_text("https://api.openalex.org/works")

    def test_shared_circuit_breaker_marks_later_sources_as_deferred(self):
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=1",
            "max_items": 3,
            "lang_hint": "en",
        }
        circuit_error = HTTPError(
            "https://api.openalex.org/",
            429,
            "OpenAlex rate-limit circuit is open; remaining sources were skipped for this run",
            None,
            None,
        )
        with (
            patch.dict("os.environ", {"OPENALEX_API_KEY": "test-openalex-key"}),
            patch("pipeline.collectors._fetch_text", side_effect=circuit_error),
        ):
            items = collect_openalex(source)

        self.assertEqual(len(items), 1)
        self.assertIn("différée", items[0]["statistics_collection_warnings"][0])
        self.assertEqual(items[0]["source_lang_hint"], "en")

    def test_rate_limit_error_includes_provider_reason_retry_and_quota_headers(self):
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=1",
            "max_items": 3,
        }
        headers = Message()
        headers["Retry-After"] = "1"
        headers["X-RateLimit-Remaining"] = "0"
        headers["X-RateLimit-Reset"] = "1200"
        error = HTTPError(
            "https://api.openalex.org/works",
            429,
            "Too Many Requests",
            headers,
            BytesIO(json.dumps({
                "error": "Rate limit exceeded",
                "reason": "daily_budget",
            }).encode("utf-8")),
        )
        error.openalex_payload = {"error": "Rate limit exceeded", "reason": "daily_budget"}

        with (
            patch.dict("os.environ", {}, clear=True),
            patch("pipeline.collectors._fetch_text", side_effect=error),
        ):
            with self.assertRaises(RuntimeError) as caught:
                collect_openalex(source)

        message = str(caught.exception)
        self.assertIn("motif=daily_budget", message)
        self.assertIn("Retry-After=1s", message)
        self.assertIn("quota restant=0", message)
        self.assertIn("réinitialisation dans=1200s", message)
        self.assertIn("OPENALEX_API_KEY", message)
        self.assertNotIn("test-openalex-key", message)

    def test_rate_limit_without_key_reports_required_secret(self):
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=1",
            "max_items": 3,
        }
        error = HTTPError(
            "https://api.openalex.org/works",
            429,
            "Too Many Requests",
            None,
            None,
        )
        with (
            patch.dict("os.environ", {}, clear=True),
            patch("pipeline.collectors._fetch_text", side_effect=error),
        ):
            with self.assertRaisesRegex(RuntimeError, "OPENALEX_API_KEY"):
                collect_openalex(source)

    def test_without_api_key_keeps_keyless_first_page_working(self):
        page = {
            "meta": {"next_cursor": "cursor-page-2"},
            "results": [_work("Résultat accessible sans clé")],
        }
        source = {
            "url": "https://api.openalex.org/works?search=Morocco&per-page=1",
            "max_items": 3,
        }

        with (
            patch.dict("os.environ", {}, clear=True),
            patch("pipeline.collectors._fetch_text", return_value=json.dumps(page)) as fetch,
        ):
            items = collect_openalex(source)

        self.assertEqual(len(items), 1)
        fetch.assert_called_once()
        self.assertIsNone(fetch.call_args.kwargs["extra_headers"])
