"""Shared Supabase connection, book conversion, and verified database writes."""

import os
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from supabase import create_client

PROJECT_DIR = Path(__file__).resolve().parent
FIELDS = "upc,title,category,price_gbp,rating,availability,stock_count,url,image_url"


def book_payload(row):
    """Accept CSV strings or scraper values, preserving zero and unknown stock."""
    price = Decimal(str(row["price_gbp"]))
    rating = int(row["rating"])
    stock_value = row["stock_count"]
    stock = None if stock_value in (None, "") else int(stock_value)
    if not price.is_finite() or price < 0 or not 1 <= rating <= 5 or (stock is not None and stock < 0):
        raise ValueError("Invalid price, rating, or stock count in book data")
    for field in ("upc", "title", "category", "availability", "url"):
        if not row[field].strip():
            raise ValueError(f"Missing {field} in book data")
    payload = {
        "upc": row["upc"], "title": row["title"], "category": row["category"],
        "price_gbp": float(price), "rating": rating, "availability": row["availability"],
        "stock_count": stock, "url": row["url"],
    }
    # Older CSVs have no cover field; omit it to preserve an existing database cover.
    if "image_url" in row:
        image_url = row["image_url"] or None
        if image_url:
            parsed = urlparse(image_url)
            if parsed.scheme != "https" or parsed.hostname != "books.toscrape.com" or not parsed.path.startswith("/media/"):
                raise ValueError("Unexpected cover image URL")
        payload["image_url"] = image_url
    return payload


def get_client():
    # Accept .env files saved by PowerShell with a UTF-8 BOM.
    load_dotenv(PROJECT_DIR / ".env", encoding="utf-8-sig")
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_SECRET_KEY", "").strip()
    if not url.startswith("https://") or not key:
        raise ValueError("Set SUPABASE_URL and SUPABASE_SECRET_KEY in the local .env file")
    if key.startswith("sb_publishable_"):
        raise ValueError("Use your server-side secret key in SUPABASE_SECRET_KEY")
    return create_client(url, key)


def check_table(client):
    client.table("books").select("upc").limit(1).execute()


def save_books(books, client):
    """Upsert by UPC, then verify every field using an independent read."""
    payload = [book_payload(book) for book in books]
    if not payload:
        raise ValueError("No books to save")
    upcs = [book["upc"] for book in payload]
    if len(set(upcs)) != len(upcs):
        raise ValueError("Duplicate book identifiers in upload")
    client.table("books").upsert(payload, on_conflict="upc").execute()
    result = client.table("books").select(FIELDS).in_("upc", upcs).execute()
    saved = {book["upc"]: book for book in result.data}
    if len(result.data) != len(payload) or any(any(saved.get(book["upc"], {}).get(field) != value for field, value in book.items()) for book in payload):
        raise ValueError("Database read-back did not match all uploaded book fields")
    return [saved[upc] for upc in upcs]
