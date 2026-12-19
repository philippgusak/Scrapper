/** Fetches only book columns through Supabase's REST API; never returns credentials. */
export async function fetchBooks(config, request = fetch) {
  const url = config.SUPABASE_URL;
  const key = config.SUPABASE_PUBLISHABLE_KEY || config.SUPABASE_SECRET_KEY;
  if (!url || !key) throw new Error('Database connection is not configured.');
  const rows = [];
  const pageSize = 1000;
  for (let offset = 0; ; offset += pageSize) {
    const endpoint = new URL('/rest/v1/books', url);
    endpoint.searchParams.set('select', 'upc,title,category,price_gbp,rating,availability,stock_count,url,image_url');
    endpoint.searchParams.set('order', 'title.asc,upc.asc');
    endpoint.searchParams.set('limit', String(pageSize));
    endpoint.searchParams.set('offset', String(offset));
    const headers = { apikey: key, Accept: 'application/json', Prefer: 'count=exact' };
    if (!key.startsWith('sb_secret_') && !key.startsWith('sb_publishable_')) headers.Authorization = `Bearer ${key}`;
    const response = await request(endpoint, { headers, cache: 'no-store', signal: AbortSignal.timeout(20000) });
    if (!response.ok) throw new Error('The book catalogue could not be loaded.');
    const page = await response.json();
    if (!Array.isArray(page)) throw new Error('Unexpected catalogue response.');
    rows.push(...page);
    // Content-Range also handles projects with a server page cap below 1000.
    const totalText = response.headers.get('content-range')?.split('/')[1];
    const total = totalText && totalText !== '*' ? Number(totalText) : null;
    if (!page.length || (total != null ? rows.length >= total : page.length < pageSize)) break;
    // Advance by the actual returned size if the server enforces a smaller cap.
    offset += page.length - pageSize;
  }
  return rows;
}
