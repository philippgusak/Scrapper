-- Add a cover URL to existing books; safe to run again.
alter table public.books add column if not exists image_url text;
