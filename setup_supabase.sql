-- Run once in your Supabase project's SQL Editor.
-- Stores scraped books privately; the local secret key can read and write.
begin;

create table if not exists public.books (
    upc text primary key,
    title text not null,
    category text not null,
    price_gbp numeric(10, 2) not null check (price_gbp >= 0),
    rating smallint not null check (rating between 1 and 5),
    availability text not null,
    stock_count integer check (stock_count >= 0),
    url text not null,
    image_url text,
    created_at timestamptz not null default now()
);

alter table public.books enable row level security;
revoke all on table public.books from anon, authenticated;
grant usage on schema public to service_role;
grant select, insert, update on table public.books to service_role;

commit;
