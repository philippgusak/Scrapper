import unittest

from supabase_store import book_payload


class DatabasePayloadTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "upc": "001234abcd", "title": "Sample", "category": "Poetry", "price_gbp": "51.77",
            "rating": "3", "availability": "In stock", "stock_count": "22", "url": "https://books.toscrape.com/",
        }

    def test_numeric_types_and_text_identifier(self):
        book = book_payload(self.row)
        self.assertEqual(book["upc"], "001234abcd")
        self.assertEqual(book["price_gbp"], 51.77)
        self.assertEqual(book["rating"], 3)
        self.assertEqual(book["stock_count"], 22)

    def test_unknown_stock_is_null(self):
        self.row["stock_count"] = ""
        self.assertIsNone(book_payload(self.row)["stock_count"])

    def test_numeric_zero_stock_is_preserved(self):
        self.row["stock_count"] = 0
        self.row["rating"] = 3
        self.assertEqual(book_payload(self.row)["stock_count"], 0)

    def test_invalid_values_rejected(self):
        for field, value in [("price_gbp", "NaN"), ("rating", "6"), ("stock_count", "-1"), ("upc", "")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                book_payload({**self.row, field: value})


if __name__ == "__main__":
    unittest.main()
