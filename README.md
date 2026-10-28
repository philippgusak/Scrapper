# Books to Scrape sample scraper

A small Python scraper for https://books.toscrape.com/index.html. One command collects the first 10 books, saves them to `data/books.csv`, and uploads them to your Supabase `books` table. Every uploaded field is checked with a separate read-back query.

This is a demonstration website: its prices and ratings are randomly assigned.

## Data collected

| Column | Meaning |
| --- | --- |
| title | Full book title from the detail page |
| category | Book category |
| price_gbp | Price including tax, in GBP, with two decimal places |
| rating | Integer star rating from 1 to 5 |
| availability | Availability text from the website |
| stock_count | Available copies; blank if no count is given |
| upc | Product identifier, kept as text |
| url | Link to the book's detail page |
| image_url | Absolute cover-image URL, loaded by Book Finder |

## Setup (Windows PowerShell)

With Python 3.10 or later installed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

An isolated environment is already prepared on the computer where this project was created, so you can use the commands below directly there.

## Run the integrated scraper

```powershell
.\.venv\Scripts\python.exe scraper.py
```

Configure Supabase as described below before the first run. The scraper checks table access before collecting books. It inserts new UPCs and updates existing UPCs, so repeated runs do not create duplicates. If a database upload fails, the command returns an error and keeps the completed CSV so you can retry.

To export CSV without connecting to Supabase:

```powershell
.\.venv\Scripts\python.exe scraper.py --csv-only
```

For a smaller sample (saved to both CSV and Supabase):

```powershell
.\.venv\Scripts\python.exe scraper.py --limit 5 --output data/books_5.csv
```

The scraper supports 1-100 books per run and follows catalogue pagination as needed. Use `--offset` to skip books already collected. It visits each book's detail page, pauses 0.5 seconds between requests, applies a 30-second timeout, and retries temporary network errors up to three attempts. Required fields are checked before any CSV is written. Running it again replaces the chosen output file. Scheduling and other websites are outside this version.

The CSV uses UTF-8 with a BOM for Excel. In Excel, use **Data > From Text/CSV** if double-clicking does not split columns correctly; import UPC as text to preserve leading zeros.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

## Supabase setup

1. In the Supabase dashboard, open **SQL Editor**, start a new query, paste the contents of `setup_supabase.sql`, and run it once. This creates a private `books` table with UPC as its primary key. Public and signed-in app users have no access; the local script uses the server-side secret key.
2. Create a local `.env` file with `SUPABASE_URL` and `SUPABASE_SECRET_KEY`. Never commit this file or share the secret key. Git ignores `.env` files in this project.
3. Install the updated dependencies and check table access:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe supabase_demo.py --check
```

The original one-book tutorial exercise is also available. It saves the first book from `data/books.csv` and reads it back with a separate database query:

```powershell
.\.venv\Scripts\python.exe supabase_demo.py
```

The command verifies that every retrieved field matches the saved book. Repeating it updates the same UPC instead of creating duplicate records. It uploads one book, leaving the CSV available as the original sample.


To collect 20 more books after the original 10, saving them to Supabase and a separate CSV:

```powershell
.\.venv\Scripts\python.exe scraper.py --limit 20 --offset 10 --output data/books_next20.csv
```

## Book search app

The `book-search/` folder contains the private Book Finder web app. It reads the live Supabase catalogue and supports title search, category, GBP price range, and minimum rating filters. See `book-search/README.md` for local development details. The scraper continues adding books to Supabase; use Refresh in the app to load newly added records.


To collect the next 100 books after the first 30:

```powershell
.\.venv\Scripts\python.exe scraper.py --limit 100 --offset 30 --output data/books_next100.csv
```


## Book covers

Future scraper runs include each book's `image_url`. For an existing database, run `add_book_covers.sql` once in Supabase's SQL Editor, then collect and apply cover links:

```powershell
.\.venv\Scripts\python.exe backfill_covers.py
.\.venv\Scripts\python.exe backfill_covers.py --apply
```

The backfill matches cover links to saved book URLs and updates the existing UPCs. It writes `data/book_covers.csv` and an export with all fields at `data/books_with_covers.csv`. Original cover files remain hosted on Books to Scrape.
