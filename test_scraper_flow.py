"""Checks for direct database uploads without local data-file reads or writes."""

import contextlib
import io
import unittest
from unittest.mock import patch

import scraper
import supabase_demo

BOOK = {
    "upc": "sample-upc", "title": "Sample", "category": "Poetry", "price_gbp": "12.34",
    "rating": 3, "availability": "In stock", "stock_count": 0, "url": "https://books.toscrape.com/",
}


class ScraperFlowTests(unittest.TestCase):
    def test_preview_skips_database(self):
        with patch("sys.argv", ["scraper.py", "--preview", "--limit", "1"]), patch("scraper.get_client", side_effect=AssertionError("No database")), patch("scraper.scrape", return_value=[{"title":"Preview"}]) as scrape, contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(scraper.main(), 0)
            scrape.assert_called_once_with(1, offset=0)
            self.assertIn("Preview", output.getvalue())

    def test_scraper_uploads_directly_without_opening_files(self):
        with patch("sys.argv", ["scraper.py", "--limit", "20", "--offset", "130"]), patch("scraper.get_client") as connect, patch("scraper.check_table"), patch("scraper.scrape", return_value=[BOOK]) as collect, patch("scraper.save_books", return_value=[BOOK]) as save, patch("builtins.open", side_effect=AssertionError("No local data files")), patch("pathlib.Path.open", side_effect=AssertionError("No local data files")), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(scraper.main(), 0)
        collect.assert_called_once_with(20, offset=130)
        save.assert_called_once_with([BOOK], connect.return_value)

    def test_database_failure_returns_error_without_writing_a_fallback_file(self):
        with patch("sys.argv", ["scraper.py"]), patch("scraper.get_client"), patch("scraper.check_table"), patch("scraper.scrape", return_value=[BOOK]), patch("scraper.save_books", side_effect=ValueError("Verification failed")), patch("builtins.open", side_effect=AssertionError("No fallback files")), patch("pathlib.Path.open", side_effect=AssertionError("No fallback files")), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(scraper.main(), 1)

    def test_invalid_connection_stops_before_scraping(self):
        with patch("sys.argv", ["scraper.py"]), patch("scraper.get_client", side_effect=ValueError("Missing credentials")), patch("scraper.scrape") as collect, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(scraper.main(), 1)
        collect.assert_not_called()

    def test_one_book_demo_no_longer_needs_a_csv(self):
        with patch("sys.argv", ["supabase_demo.py"]), patch("supabase_demo.get_client") as connect, patch("supabase_demo.check_table"), patch("supabase_demo.scrape", return_value=[BOOK]) as collect, patch("supabase_demo.save_books", return_value=[BOOK]) as save, patch("builtins.open", side_effect=AssertionError("No local data files")), patch("pathlib.Path.open", side_effect=AssertionError("No local data files")), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(supabase_demo.main(), 0)
        collect.assert_called_once_with(limit=1)
        save.assert_called_once_with([BOOK], connect.return_value)


if __name__ == "__main__":
    unittest.main()
