"""Save one scraped book in Supabase and read it back. Reads credentials from .env."""

import argparse
import csv
import json
import sys
from decimal import InvalidOperation

from postgrest.exceptions import APIError
from supabase_store import PROJECT_DIR, book_payload, check_table, get_client, save_books


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check table access without saving a book")
    args = parser.parse_args()
    try:
        client = get_client()
        check_table(client)
        print("Connected to Supabase; books table is accessible.")
        if args.check:
            return 0
        with (PROJECT_DIR / "data" / "books.csv").open(encoding="utf-8-sig", newline="") as source:
            row = next(csv.DictReader(source), None)
        if row is None:
            raise ValueError("data/books.csv has no books; run scraper.py first")
        saved = save_books([row], client)
        print("Saved one book and independently read back matching data:")
        print(json.dumps(saved[0], indent=2, ensure_ascii=False))
        return 0
    except APIError as error:
        if str(error.code) in {"PGRST205", "42P01"}:
            print("The books table is missing. Run setup_supabase.sql in your Supabase SQL Editor, then retry.", file=sys.stderr)
        else:
            print(f"Supabase request failed (code {error.code}). Check the table schema and key permissions.", file=sys.stderr)
        return 1
    except (OSError, ValueError, InvalidOperation, KeyError) as error:
        print(f"Setup or data error: {error}", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"Connection failed ({type(error).__name__}); check your connection and local settings.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
