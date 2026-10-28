"""Checks for the combined command without making network requests."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import scraper

BOOK = {
    "upc": "sample-upc", "title": "Sample", "category": "Poetry", "price_gbp": "12.34",
    "rating": 3, "availability": "In stock", "stock_count": 0, "url": "https://books.toscrape.com/",
}


class ScraperFlowTests(unittest.TestCase):
    def test_csv_only_does_not_need_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "books.csv"
            with patch("sys.argv", ["scraper.py", "--csv-only", "--output", str(output)]), patch("scraper.scrape", return_value=[BOOK]), patch("scraper.get_client") as connect, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(scraper.main(), 0)
            connect.assert_not_called()
            with output.open(encoding="utf-8-sig", newline="") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(rows[0]["stock_count"], "0")

    def test_database_failure_retains_csv_and_returns_error(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "books.csv"
            with patch("sys.argv", ["scraper.py", "--output", str(output)]), patch("scraper.get_client"), patch("scraper.check_table"), patch("scraper.scrape", return_value=[BOOK]), patch("scraper.save_books", side_effect=ValueError("Verification failed")), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(scraper.main(), 1)
            self.assertTrue(output.exists())

    def test_invalid_connection_stops_before_scraping(self):
        with patch("sys.argv", ["scraper.py"]), patch("scraper.get_client", side_effect=ValueError("Missing credentials")), patch("scraper.scrape") as collect, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(scraper.main(), 1)
        collect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
