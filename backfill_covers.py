"""Collect cover links for saved books, then apply them after the column migration."""

import argparse
import csv
import time
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from scraper import START_URL, FIELDS, fetch_html
from supabase_store import get_client, save_books

PLAN = Path(__file__).resolve().parent / "data" / "book_covers.csv"


def catalogue_covers(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    covers = {}
    for article in soup.select("article.product_pod"):
        link, image = article.select_one("h3 a[href]"), article.select_one("img[src]")
        if link is not None and image is not None:
            covers[urljoin(page_url, link["href"])] = urljoin(page_url, image["src"])
    next_link = soup.select_one("li.next a[href]")
    return covers, urljoin(page_url, next_link["href"]) if next_link else None


def all_books(client):
    books = []
    for offset in range(0, 100000, 1000):
        page = client.table("books").select("*").order("upc").range(offset, offset + 999).execute().data
        books.extend(page)
        if len(page) < 1000:
            return books
    raise ValueError("Catalogue exceeds the backfill size limit")


def prepare(client):
    books = all_books(client)
    needed = {book["url"] for book in books}
    covers, visited = {}, set()
    page_url = START_URL
    while needed - covers.keys():
        if not page_url or page_url in visited:
            raise ValueError(f"Could not find covers for {len(needed - covers.keys())} saved books")
        if visited:
            time.sleep(0.5)
        visited.add(page_url)
        found, page_url = catalogue_covers(fetch_html(page_url), page_url)
        covers.update(found)
        print(f"Catalogue page {len(visited)}: found {len(needed & covers.keys())}/{len(needed)} saved book covers", flush=True)
    PLAN.parent.mkdir(parents=True, exist_ok=True)
    with PLAN.open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.DictWriter(output, fieldnames=["upc", "url", "image_url"])
        writer.writeheader()
        writer.writerows({"upc": book["upc"], "url": book["url"], "image_url": covers[book["url"]]} for book in books)
    print(f"Prepared {len(books)} book-cover URLs in {PLAN}")


def apply(client):
    # Verify the new column before making any changes.
    client.table("books").select("image_url").limit(1).execute()
    with PLAN.open(encoding="utf-8-sig", newline="") as source:
        plan = list(csv.DictReader(source))
    existing = {book["upc"]: book for book in all_books(client)}
    updates = []
    for cover in plan:
        book = existing.get(cover["upc"])
        if not book or book["url"] != cover["url"]:
            raise ValueError("A saved book changed since cover collection; prepare a new cover plan")
        updates.append({**book, "image_url": cover["image_url"]})
    saved = []
    for start in range(0, len(updates), 100):
        saved.extend(save_books(updates[start:start + 100], client))
    with PLAN.with_name("books_with_covers.csv").open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(saved)
    print(f"Saved and independently verified covers for {len(saved)} books.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply an existing plan after running add_book_covers.sql")
    args = parser.parse_args()
    client = get_client()
    apply(client) if args.apply else prepare(client)
