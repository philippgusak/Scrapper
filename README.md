# Books to Scrape sample scraper

A small Python scraper for https://books.toscrape.com/index.html. It collects the first 10 books by default and saves them to `data/books.csv`.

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

## Setup (Windows PowerShell)

With Python 3.10 or later installed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

An isolated environment is already prepared on the computer where this project was created, so you can use the commands below directly there.

## Run

```powershell
.\.venv\Scripts\python.exe scraper.py
```

For a smaller sample:

```powershell
.\.venv\Scripts\python.exe scraper.py --limit 5 --output data/books_5.csv
```

The scraper supports 1-20 books from the first catalogue page. It visits each book's detail page, pauses 0.5 seconds between requests, applies a 30-second timeout, and retries temporary network errors up to three attempts. Required fields are checked before any CSV is written. Running it again replaces the chosen output file. Pagination, scheduling, and other websites are outside this first version.

The CSV uses UTF-8 with a BOM for Excel. In Excel, use **Data > From Text/CSV** if double-clicking does not split columns correctly; import UPC as text to preserve leading zeros.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```
