import unittest

from scraper import START_URL, book_links, parse_book

HTML = """
<ul class="breadcrumb"><li><a>Home</a></li><li><a>Books</a></li><li><a>Poetry</a></li></ul>
<div class="product_main"><h1>A Book &amp; More</h1><p class="star-rating Three"></p></div>
<div id="product_gallery"><img src="../../media/cache/cover.jpg" /></div>
<table class="table">
<tr><th>UPC</th><td>001234567890abcd</td></tr>
<tr><th>Price (incl. tax)</th><td>£51.77</td></tr>
<tr><th>Availability</th><td>In stock (22 available)</td></tr>
</table>
"""


class ParserTests(unittest.TestCase):
    def test_detail_fields(self):
        book = parse_book(HTML, START_URL)
        self.assertEqual(book, {
            "title": "A Book & More", "category": "Poetry", "price_gbp": "51.77",
            "rating": 3, "availability": "In stock (22 available)", "stock_count": 22,
            "upc": "001234567890abcd", "url": START_URL,
            "image_url": "https://books.toscrape.com/media/cache/cover.jpg",
        })

    def test_missing_cover_is_allowed(self):
        html = HTML.replace('<div id="product_gallery"><img src="../../media/cache/cover.jpg" /></div>', '')
        self.assertIsNone(parse_book(html, START_URL)["image_url"])

    def test_unknown_stock_is_not_zero(self):
        self.assertEqual(parse_book(HTML.replace(" (22 available)", ""), START_URL)["stock_count"], "")
        self.assertEqual(parse_book(HTML.replace("In stock (22 available)", "Out of stock"), START_URL)["stock_count"], 0)

    def test_changed_fields_fail_clearly(self):
        for before, after in [("Three", "Unknown"), ("£51.77", "$51.77"), ("<th>UPC</th>", "<th>Changed</th>")]:
            with self.subTest(field=before), self.assertRaises(ValueError):
                parse_book(HTML.replace(before, after), START_URL)

    def test_relative_links_and_duplicates(self):
        html = '<article class="product_pod"><h3><a href="catalogue/book/index.html">Book</a><a href="catalogue/book/index.html">Book</a></h3></article>'
        self.assertEqual(book_links(html, START_URL), ["https://books.toscrape.com/catalogue/book/index.html"])


if __name__ == "__main__":
    unittest.main()
