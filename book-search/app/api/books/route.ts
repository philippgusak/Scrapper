import sample from "../../../lib/books/sample.json";
import { env } from "cloudflare:workers";
import { getChatGPTUser } from "../../chatgpt-auth";
import { fetchBooks } from "../../../lib/books/supabase.mjs";

export const dynamic = "force-dynamic";

export async function GET() {
  if (!(await getChatGPTUser())) {
    return Response.json({ error: "Please sign in to view your library." }, { status: 401, headers: { "Cache-Control": "no-store" } });
  }
  const config = env as Cloudflare.Env;
  if (!config.SUPABASE_URL && !config.SUPABASE_PUBLISHABLE_KEY && !config.SUPABASE_SECRET_KEY) {
    return Response.json({ books: sample, source: "sample" }, { headers: { "Cache-Control": "no-store" } });
  }
  try {
    const books = await fetchBooks(config);
    return Response.json({ books, source: "live", fetchedAt: new Date().toISOString() }, { headers: { "Cache-Control": "private, no-store" } });
  } catch {
    return Response.json({ error: "We couldn't load your library. Please try refreshing in a moment." }, { status: 503, headers: { "Cache-Control": "no-store" } });
  }
}
