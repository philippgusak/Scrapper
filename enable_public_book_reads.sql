-- Allow public reading of the demonstration catalogue only.
-- Run once in this project's Supabase SQL Editor.
begin;
alter table public.books enable row level security;
grant usage on schema public to anon;
revoke all on table public.books from anon;
grant select (upc, title, category, price_gbp, rating, availability, stock_count, url, image_url)
    on table public.books to anon;
drop policy if exists books_public_read on public.books;
create policy books_public_read on public.books for select to anon using (true);
commit;
