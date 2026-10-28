# Books to Scrape scraper

Collect books from https://books.toscrape.com/index.html and save them directly to the Supabase `books` table. No intermediate CSV files or local exports are created. Every uploaded field is verified with a separate database read.

This is a demonstration website: its prices and ratings are randomly assigned.

## Data collected

| Column | Meaning |
| --- | --- |
| title | Full book title |
| category | Book category |
| price_gbp | Price including tax, in GBP |
| rating | Integer star rating from 1 to 5 |
| availability | Availability text from the website |
| stock_count | Available copies; null in Supabase if unknown |
| upc | Product identifier, kept as text |
| url | Link to the book's detail page |
| image_url | Absolute cover-image URL displayed in Book Finder |

## Setup (Windows PowerShell)

With Python 3.10 or later installed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

1. Run `setup_supabase.sql` in your Supabase project's SQL Editor to create the private books table. If you created the table before cover support was added, run `add_book_covers.sql` too.
2. Save `SUPABASE_URL` and `SUPABASE_SECRET_KEY` in your local `.env` file. Git ignores this file.
3. Check the connection:

```powershell
.\.venv\Scripts\python.exe supabase_demo.py --check
```

The isolated environment and Supabase connection are already configured on the computer where this project was created.

## Run

Collect the first 10 books and upload them directly:

```powershell
.\.venv\Scripts\python.exe scraper.py
```

Collect 20 books after the first 130:

```powershell
.\.venv\Scripts\python.exe scraper.py --limit 20 --offset 130
```

The scraper supports 1-100 books per run. `--offset` skips catalogue entries and pagination is followed automatically. Requests pause for 0.5 seconds, use a 30-second timeout, and retry temporary failures up to three attempts.

Supabase access is checked before collection. UPC identifies each book, so repeating a successful command updates existing records rather than duplicating them. On a failed upload, the command reports an error; retry it to collect and save the batch again. `--output` and `--csv-only` have been removed.

## One-book exercise

Scrape one book, upload it, and read it back without using any local data file:

```powershell
.\.venv\Scripts\python.exe supabase_demo.py
```

## Book covers

Future scraper runs include cover URLs. To refresh covers for books already in Supabase:

```powershell
.\.venv\Scripts\python.exe backfill_covers.py
```

The updater collects cover links in memory, matches them to saved book URLs, and updates Supabase directly. It no longer needs separate prepare/apply runs or writes CSV exports. Original cover files remain hosted on Books to Scrape.

## Book Finder

`book-search/` contains the private search app with category, price-range, and minimum-rating filters. It reads Supabase directly; click Refresh after adding books. See `book-search/README.md` for app development details.

The existing files in `data/` are historical exports and are not used by the scraper, cover updater, or one-book exercise.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```
