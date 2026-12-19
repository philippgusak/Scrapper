# Book Finder

This React interface displays Books to Scrape results. The [project guide](../README.md) includes the one-minute demonstration, scraping instructions, learning reflection, sources and limitations.

## Run locally

In this directory with Node.js 24 and npm, run the following commands.

```sh
npm run install:ci
npm run dev
```

Open http://127.0.0.1:5173 in a normal browser. Keep the terminal open. The local server uses Vite without a login. The separately hosted private app is not required.

- **Sample catalogue** opens when no database settings are present. It displays the 130 records in [sample.json](lib/books/sample.json), captured on 19 December 2026.
- **Live catalogue** reads the nine permitted fields from Supabase. Save the two lines supplied separately as `.dev.vars` in this directory and restart the server. Use [.dev.vars.example](.dev.vars.example) for the variable names. Never add a secret key to a shared configuration. The local server only uses the publishable key. The separate hosted Worker has its own configuration.

Refresh requests the selected source again. A configuration or network error does not silently substitute the sample. Stop the server, remove the local configuration and restart to return to sample mode. The table can scroll horizontally on small screens.

## Checks

```sh
node --test scripts/test-books.mjs
npm run lint
npx tsc --noEmit
npm run build
npm audit
```

The development server is intended for local use. The starter includes Cloudflare and Vinext tooling. The active routes are the home page and the read-only books endpoint. Supabase SQL in the project root defines the database. The starter's D1 examples do not supply the catalogue.
