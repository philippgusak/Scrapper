import unittest
from unittest.mock import patch

from scraper import START_URL, collect_book_links


def catalogue(numbers, next_page=None):
    items = ''.join(f'<article class="product_pod"><h3><a href="/catalogue/book-{i}/index.html">Book</a></h3></article>' for i in numbers)
    if next_page:
        items += f'<li class="next"><a href="{next_page}">next</a></li>'
    return items


class PaginationTests(unittest.TestCase):
    @patch('scraper.time.sleep')
    @patch('scraper.fetch_html')
    def test_next_twenty_skips_first_ten_across_pages(self, fetch, sleep):
        fetch.side_effect = [catalogue(range(20), 'catalogue/page-2.html'), catalogue(range(20, 40))]
        links = collect_book_links(20, offset=10)
        self.assertEqual(links, [f'https://books.toscrape.com/catalogue/book-{i}/index.html' for i in range(10, 30)])
        self.assertEqual(fetch.call_args_list[1].args[0], 'https://books.toscrape.com/catalogue/page-2.html')

    @patch('scraper.time.sleep')
    @patch('scraper.fetch_html')
    def test_hundred_book_batch_after_first_thirty(self, fetch, sleep):
        fetch.side_effect = [catalogue(range(start, start + 20), f'/catalogue/page-{start // 20 + 2}.html') for start in range(0, 140, 20)]
        links = collect_book_links(100, offset=30)
        self.assertEqual(links, [f'https://books.toscrape.com/catalogue/book-{i}/index.html' for i in range(30, 130)])
        self.assertEqual(fetch.call_count, 7)

    @patch('scraper.time.sleep')
    @patch('scraper.fetch_html')
    def test_overlapping_catalogue_links_do_not_duplicate_books(self, fetch, sleep):
        fetch.side_effect = [catalogue([1, 2], 'catalogue/page-2.html'), catalogue([2, 3])]
        self.assertEqual(len(set(collect_book_links(3))), 3)

    @patch('scraper.fetch_html', return_value=catalogue([1]))
    def test_end_of_catalogue_fails_instead_of_returning_short_sample(self, fetch):
        with self.assertRaisesRegex(ValueError, 'Catalogue ended'):
            collect_book_links(2)

    @patch('scraper.fetch_html', return_value=catalogue([1], START_URL))
    def test_pagination_cycle_stops(self, fetch):
        with self.assertRaisesRegex(ValueError, 'repeated page'):
            collect_book_links(2)
        self.assertEqual(fetch.call_count, 1)


if __name__ == '__main__':
    unittest.main()
