"""Extract a small sample from Books to Scrape and save it as an Excel-friendly CSV."""

import argparse
import csv
import re
import sys
import time
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

START_URL = "https://books.toscrape.com/index.html"
FIELDS = ["title", "category", "price_gbp", "rating", "availability", "stock_count", "upc", "url"]
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def fetch_html(url):
    """Retry temporary network/server failures; stop after three attempts."""
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "BooksSampleScraper/1.0 (learning project)"})
            with urlopen(request, timeout=30) as response:
                # This site's HTML is UTF-8 despite its HTTP charset declaration.
                return response.read().decode("utf-8")
        except HTTPError as error:
            if error.code not in {429, 500, 502, 503, 504} or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** (attempt + 1))
    raise RuntimeError("Could not fetch page")


def book_links(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    links = [urljoin(page_url, link["href"]) for link in soup.select("article.product_pod h3 a[href]")]
    return list(dict.fromkeys(links))


def parse_book(html, url):
    """Read a detail page and fail clearly if required fields change."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.select_one(".product_main h1")
    categories = soup.select(".breadcrumb li a")
    rating_node = soup.select_one(".product_main .star-rating")
    if title is None or len(categories) < 3 or rating_node is None:
        raise ValueError(f"Missing title, category, or rating on {url}")
    title_text = title.get_text(" ", strip=True)
    category_text = categories[-1].get_text(" ", strip=True)
    if not title_text or not category_text:
        raise ValueError(f"Empty title or category on {url}")

    info = {}
    for row in soup.select("table.table tr"):
        label, value = row.find("th"), row.find("td")
        if label is not None and value is not None:
            info[label.get_text(strip=True)] = value.get_text(" ", strip=True)
    for field in ["UPC", "Price (incl. tax)", "Availability"]:
        if not info.get(field):
            raise ValueError(f"Missing {field} on {url}")

    price = info["Price (incl. tax)"]
    if not re.fullmatch(r"£\d+\.\d{2}", price):
        raise ValueError(f"Unexpected GBP price {price!r} on {url}")
    rating = next((RATINGS[name] for name in rating_node.get("class", []) if name in RATINGS), None)
    if rating is None:
        raise ValueError(f"Unrecognized star rating on {url}")
    availability = info["Availability"]
    stock_match = re.search(r"\((\d+) available\)", availability)
    # Unknown stock is blank, not a misleading zero.
    stock = int(stock_match.group(1)) if stock_match else (0 if availability.lower() == "out of stock" else "")
    return {
        "title": title_text,
        "category": category_text,
        "price_gbp": format(Decimal(price[1:]), ".2f"),
        "rating": rating,
        "availability": availability,
        "stock_count": stock,
        "upc": info["UPC"],
        "url": url,
    }


def scrape(limit=10, delay=0.5):
    links = book_links(fetch_html(START_URL), START_URL)
    if len(links) < limit:
        raise ValueError(f"Found only {len(links)} books on the first page; requested {limit}")
    books = []
    for index, url in enumerate(links[:limit], start=1):
        time.sleep(delay)
        book = parse_book(fetch_html(url), url)
        books.append(book)
        print(f"[{index}/{limit}] {book['title']}")
    if len({book["upc"] for book in books}) != len(books):
        raise ValueError("Duplicate book identifiers found")
    return books


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, choices=range(1, 21), metavar="1-20", default=10,
                        help="Number of books from the first page (default: 10)")
    parser.add_argument("--output", type=Path, default=Path("data/books.csv"), help="CSV output path")
    args = parser.parse_args()
    try:
        books = scrape(args.limit)
        # Collect and validate every record before opening the output file.
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", newline="", encoding="utf-8-sig") as output:
            writer = csv.DictWriter(output, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(books)
        print(f"Saved {len(books)} books to {args.output.resolve()}")
    except (OSError, ValueError) as error:
        print(f"Scraping failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
