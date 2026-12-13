import os
import unittest
from unittest.mock import Mock, patch

import requests

from app import app


class StockAnalyserTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        env = patch.dict(os.environ, {"ALPHA_VANTAGE_API_KEY": "unit-test-placeholder"})
        env.start()
        self.addCleanup(env.stop)
        http = patch("utils.stock_utils.requests.get")
        self.http = http.start()
        self.addCleanup(http.stop)

    def reply(self, payload, status=200):
        self.http.return_value = Mock(status_code=status)
        self.http.return_value.json.return_value = payload

    def test_search_shows_quote(self):
        self.reply({"Global Quote": {"05. price": "123.45"}})
        response = self.client.post("/", data={"symbol": " aapl "}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"123.45", response.data)
        self.assertIn(b"/graph/AAPL", response.data)
        params = self.http.call_args.kwargs["params"]
        self.assertEqual(params["symbol"], "AAPL")
        self.assertEqual(params["apikey"], "unit-test-placeholder")
        self.assertNotIn(b"unit-test-placeholder", response.data)

    def test_graph_sorts_dates(self):
        self.reply({"Time Series (Daily)": {
            "2026-12-11": {"4. close": "12.0"},
            "2026-12-10": {"4. close": "10.0"},
        }})
        response = self.client.get("/graph/AAPL")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'["2026-12-10", "2026-12-11"]', response.data)
        self.assertIn(b"[10.0, 12.0]", response.data)

    def test_missing_key_does_not_call_provider(self):
        with patch.dict(os.environ, {}, clear=True):
            for url in ("/result/AAPL", "/graph/AAPL"):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 503)
                self.assertIn(b"Set ALPHA_VANTAGE_API_KEY", response.data)
        self.http.assert_not_called()

    def test_rate_limit_with_json_or_http_status(self):
        for payload, status in (({"Information": "Our standard API rate limit is 25 requests per day."}, 200),
                                ({"Note": "Call frequency exceeded"}, 200), ({}, 429)):
            with self.subTest(status=status, payload=payload):
                self.reply(payload, status)
                self.assertEqual(self.client.get("/result/AAPL").status_code, 429)

    def test_timeout_never_displays_secret_url(self):
        self.http.side_effect = requests.Timeout("https://example.org/?apikey=unit-test-placeholder")
        response = self.client.get("/result/AAPL")
        self.assertEqual(response.status_code, 502)
        self.assertNotIn(b"unit-test-placeholder", response.data)

    def test_invalid_key_message_is_not_passed_to_browser(self):
        self.reply({"Information": "Invalid API key: unit-test-placeholder"})
        response = self.client.get("/result/AAPL")
        self.assertEqual(response.status_code, 503)
        self.assertIn(b"Check the configured key", response.data)
        self.assertNotIn(b"unit-test-placeholder", response.data)

    def test_malformed_price_gets_safe_error(self):
        self.reply({"Global Quote": {"05. price": "NaN"}})
        self.assertEqual(self.client.get("/result/AAPL").status_code, 502)

    def test_unknown_symbol(self):
        self.reply({"Global Quote": {}})
        self.assertEqual(self.client.get("/result/UNKNOWN").status_code, 404)
