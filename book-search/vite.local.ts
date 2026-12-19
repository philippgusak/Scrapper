import { existsSync, readFileSync } from "node:fs";
import { parseEnv } from "node:util";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fetchBooks } from "./lib/books/supabase.mjs";
import sample from "./lib/books/sample.json";

// Keep the assessment path independent of the hosted Worker and its identity service.
const settings = existsSync(".dev.vars") ? parseEnv(readFileSync(".dev.vars", "utf8")) : null;

export default defineConfig({
  server: {
    host: "127.0.0.1",
    port: 5173,
    fs: { deny: [".env", ".env.*", "**/.dev.vars*", "**/*.{crt,pem}", "**/.git/**"] },
  },
  plugins: [
    react(),
    {
      name: "local-book-catalogue",
      configureServer(server) {
        server.middlewares.use("/api/books", async (req, res) => {
          res.setHeader("Content-Type", "application/json");
          res.setHeader("Cache-Control", "no-store");
          if (req.method !== "GET") {
            res.statusCode = 405;
            res.end(JSON.stringify({ error: "Read-only catalogue" }));
            return;
          }
          if (!settings) {
            res.end(JSON.stringify({ books: sample, source: "sample" }));
            return;
          }
          const { SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY } = settings;
          try {
            if (!SUPABASE_PUBLISHABLE_KEY?.startsWith("sb_publishable_")) throw new Error();
            const books = await fetchBooks({ SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY });
            res.end(JSON.stringify({ books, source: "live", fetchedAt: new Date().toISOString() }));
          } catch {
            res.statusCode = 503;
            res.end(JSON.stringify({ error: "Check the public database configuration." }));
          }
        });
      },
    },
  ],
});
