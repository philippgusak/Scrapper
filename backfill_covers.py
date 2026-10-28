"""Collect cover links and update saved books directly, without local data files."""

import time
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from scraper import START_URL, fetch_html
from supabase_store import get_client, save_books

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
    updates = [{**book, "image_url": covers[book["url"]]} for book in books]
    print(f"Collected {len(updates)} book-cover URLs in memory.")
    return updates


def apply(client, updates):
    saved = []
    for start in range(0, len(updates), 100):
        saved.extend(save_books(updates[start:start + 100], client))
    print(f"Saved and independently verified covers for {len(saved)} books.")
    return saved


if __name__ == "__main__":
    client = get_client()
    # Check the migration before collecting covers or changing any records.
    client.table("books").select("image_url").limit(1).execute()
    apply(client, prepare(client))
