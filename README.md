# Book Finder | Books to Scrape

I built a Python scraper and a searchable catalogue for my Applied AI course. I wanted to find books by title, category, price and rating without opening each product page.

## Run Book Finder locally (assessment)

Start with the included 130-book sample or connect to my live Supabase catalogue. Neither route requires a personal database or a ChatGPT login. The hosted site is private.

Use Node.js 24 with npm and internet for installation. Check `node --version` and `npm --version` in a new terminal. On Windows use `npm.cmd` if PowerShell blocks npm scripts.

1. Clone this repository or download and extract its ZIP.
2. Leave `.dev.vars` absent for the sample. For live access, save the separately supplied `Book-Finder-public-config.txt` as `book-search/.dev.vars` without the .txt extension. The [example](book-search/.dev.vars.example) shows the required variable names. Only use a publishable key here.
3. Open a terminal in `book-search` and run:

```sh
npm run install:ci
npm run dev
```

4. Open http://127.0.0.1:5173 and keep the terminal running. The local Vite server needs no login. Press Ctrl+C to stop.

## One-minute demonstration

For a quick [runnable demonstration](book-search/scripts/demo.mjs), run `node book-search/scripts/demo.mjs` from the repository root. It uses the actual filter code and sample data without installing packages. To reproduce it visually, use the browser steps below.

1. Check the source label. **Sample catalogue** uses the snapshot taken from Supabase on 19 December 2026. **Live catalogue** reads the database.
2. Search for **Light**, choose **Poetry**, enter **50** and **55** as GBP bounds and select **3 & up**.
3. Expect one result in the sample, *A Light in the Attic*, at £51.77 with three stars and 22 copies available. Click its title to compare with the original page.
4. Change the minimum to 56 to see the validation message. Reset all filters to restore 130 books. Refresh reloads the selected source.

Use the printed server address if the port changes. Live mode needs an active Supabase project. If it fails, check both settings or remove the local configuration and restart for sample mode. Remote covers and fonts require internet. A missing cover is replaced by an icon.

### Book Finder in action

The screenshots show the live catalogue. The included sample reproduces the same filter example without configuration.

**1. Browse the catalogue.** The count shows 130 books. Scroll through the results to see more titles.

![Book Finder with 130 books, cover images and the unfiltered catalogue](docs/catalogue.png)

**2. Combine search and filters.** Searching for Light in Poetry with a £50–55 range and a minimum of three stars leaves one result.

![A Light in the Attic at £51.77 with three stars and 22 copies available](docs/filtered.png)

**3. Compare the database record.** The first row matches the title, category, price, rating and stock above. This read-only table was prepared for the demonstration from the live Supabase API response via Book Finder’s `/api/books` endpoint. It shows six public fields for ten of the 130 distinct UPCs, ordered by stock. It is separate from the app and the Supabase dashboard.

![Ten live Supabase records with UPC, title, category, price, rating and stock](docs/supabase-records.png)

## How the data moves

[scraper.py](scraper.py) follows product links in `article.product_pod` and the next-page link. It skips repeated links and stops on page cycles. Beautiful Soup takes the full title from the heading, category from the breadcrumb, stars from the rating class and the cover from the gallery. The details table supplies the UPC, price including tax and availability.

[supabase_store.py](supabase_store.py) writes directly to PostgreSQL via Supabase. This lets me search saved results without scraping the site on every visit. The UPC stays as text to preserve leading zeros. A second query checks the uploaded fields. The browser combines case-insensitive search, exact category, inclusive price bounds and minimum rating.

The Python setup below is for running the scraper with an authorized database, not a prerequisite for viewing the existing catalogue.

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

## Try the scraper without credentials

In a second terminal at the repository root, use Python 3.10 or later. Check `python --version` on Windows or `python3 --version` on macOS/Linux. Try `py` on Windows if python opens the Store.

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scraper.py --preview --offset 19 --limit 2
```

macOS / Linux

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scraper.py --preview --offset 19 --limit 2
```

Preview crosses a catalogue page boundary and prints two live records without saving them. Expect *It's Only the Himalayas* and *In Her Wake* while the ordering stays unchanged. On macOS/Linux use `python` in place of the Windows executable below.

## Reproduce writes in your own Supabase project

1. Run `setup_supabase.sql` in your Supabase project's SQL Editor to create the private books table. If you created the table before cover support was added, run `add_book_covers.sql` too.
2. Save `SUPABASE_URL` and `SUPABASE_SECRET_KEY` in your local `.env` file. Git ignores this file.
3. Check the connection:

```powershell
.\.venv\Scripts\python.exe supabase_demo.py --check
```

4. To allow anonymous reading of your own demo books, run [enable_public_book_reads.sql](enable_public_book_reads.sql) **last**. Repeating setup revokes anonymous access, so repeat this step afterwards. Point the interface at your project's URL and publishable key and restart. Never share the secret key. Skip this setup when reviewing the supplied catalogue.

## Run

Collect the first 10 books and upload them directly:

```powershell
.\.venv\Scripts\python.exe scraper.py
```

Repeat the default command. A new table should still contain ten books. To collect the next twenty:

```powershell
.\.venv\Scripts\python.exe scraper.py --limit 20 --offset 10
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

See [Book Finder](book-search/README.md) for interface checks. Refresh in live mode after adding books.

The existing files in `data/` are historical exports and are not used by the scraper, cover updater, or one-book exercise.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

See [the audit record](AUDIT.md) for the initial findings, corrections and remaining limitations.

## How the project evolved

| Step | Decision and evidence |
|---|---|
| [First 10](https://github.com/philippgusak/Scrapper/commit/19c7435) | Start small and compare the extracted fields with the product pages. |
| [Database and search](https://github.com/philippgusak/Scrapper/commit/016f866) | Save the records once and reuse them for filtering. |
| [130 books](https://github.com/philippgusak/Scrapper/commit/174e507) | Add covers and collect additional pages without duplicating products. |
| [Direct upload](https://github.com/philippgusak/Scrapper/commit/4841f3f) | Remove unnecessary intermediate CSV writes. |
| [Read access](https://github.com/philippgusak/Scrapper/commit/5f74481) | Allow the interface to read the catalogue independently of the scraper. |
| [Publication review](AUDIT.md) | Record what failed, what changed and which checks were repeated. |

## What I learned

At the beginning I just wanted to see if I could get five or ten books from a website. Once that worked, my next question was how to get the next 20 without ending up with the same books again. That was when pagination started to make sense to me. The offset tells the scraper where to start. The UPC answers a different question. Has this book already been saved?

One thing that confused me was getting "Success. No rows returned" in Supabase. I expected to see a book straight away. Creating a table and putting a book into it are two separate steps. Saving one book and reading it back helped me understand what the tutorial meant. I also realised that once the scraper could write directly to Supabase, saving a CSV after every run was just an extra step.

The part I underestimated was getting someone else to use it. I could open Book Finder on my laptop, so I initially thought sending the link would be enough. Then the local server stopped, and the hosted version was private. I wanted someone else to be able to search my books without giving them permission to change anything. That is why I kept the write key with the scraper and added read-only access for the interface. Next time I would try a fresh installation much earlier.

## Limitations and assistance

The shop can change its HTML. The sample is fixed and the shared project can pause. The interface loads all rows before filtering, which suits this small catalogue. The backfill script uses listing thumbnails while fresh scrapes use gallery images, so the URLs can differ for the same book.

I followed the Applied AI course tutorial for the scraping and database exercises. I used ChatGPT and OpenAI Codex extensively to explain concepts, generate and revise code, connect Supabase, build the interface, debug errors, run tests and prepare the documentation, including the first draft of this reflection and the audit. I chose the sample sizes, filters and cover images and asked to remove intermediate CSVs and make the project easier to test.

The interface builds on the OpenAI Sites Vinext starter, including its local identity helper, Cloudflare integration and supplied UI components. It uses React, Lucide icons and Google Fonts. The [plugin licence](book-search/scripts/vite/sites-vite-plugin.LICENSE) and [vendored CSS licence](book-search/vendor/shadcn-tailwind-4.13.0.LICENSE.md) are included. Book data and linked images come from Books to Scrape.
