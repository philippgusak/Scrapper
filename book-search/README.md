# Book Finder

A private web app that reads the `public.books` table in Supabase. Search titles and combine category, inclusive minimum/maximum GBP price, and minimum star-rating filters. Refresh reloads the live catalogue; no book data is edited by this app.

## Configuration

Production runtime secrets are managed by Sites: `SUPABASE_URL` and `SUPABASE_SECRET_KEY`. The key is only read by the server endpoint and is never sent to browsers. The endpoint rejects requests without the Sites user identity, and the hosting audience is private.

For local development, put these values in an ignored `.dev.vars` file. Install dependencies using the Sites install helper, then run `npm run dev`. The starter provides local mock sign-in for development only. Run `node --test scripts/test-books.mjs` for the search and database-read checks, and `npm run build` to build the app.

This app fetches only book columns with GET requests. The stored Supabase secret is an elevated credential; only the read route uses it. Do not expose it in client code or add general-purpose database routes.

Prices and ratings come from Books to Scrape's demonstration catalogue and are randomly assigned.


Book covers are read from `books.image_url` and loaded directly from Books to Scrape. They load lazily, preserve their original proportions, and fall back to a book icon if absent or unavailable. Run the root project's `add_book_covers.sql` migration and `backfill_covers.py` commands to populate existing records.
