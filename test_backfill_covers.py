import contextlib
import io
import unittest
from unittest.mock import patch

import backfill_covers


class CoverBackfillTests(unittest.TestCase):
    def test_covers_are_matched_to_books_and_uploaded_without_files(self):
        book = {"upc": "sample", "url": "https://books.toscrape.com/catalogue/book/index.html"}
        html = '<article class="product_pod"><h3><a href="catalogue/book/index.html">Book</a></h3><img src="media/cover.jpg"></article>'
        with patch("backfill_covers.all_books", return_value=[book]), patch("backfill_covers.fetch_html", return_value=html), patch("backfill_covers.save_books", side_effect=lambda books, client: books) as save, patch("builtins.open", side_effect=AssertionError("No intermediate files")), patch("pathlib.Path.open", side_effect=AssertionError("No intermediate files")), contextlib.redirect_stdout(io.StringIO()):
            updates = backfill_covers.prepare("client")
            saved = backfill_covers.apply("client", updates)
        self.assertEqual(saved, [{**book, "image_url": "https://books.toscrape.com/media/cover.jpg"}])
        save.assert_called_once_with(updates, "client")

    def test_missing_cover_stops_before_uploading(self):
        with patch("backfill_covers.all_books", return_value=[{"upc": "sample", "url": "https://books.toscrape.com/missing"}]), patch("backfill_covers.fetch_html", return_value="<html></html>"), patch("backfill_covers.save_books") as save, contextlib.redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
            backfill_covers.prepare("client")
        save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
