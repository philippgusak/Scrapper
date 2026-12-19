"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowUpRight, BookOpen, Check, ChevronDown, RefreshCw, RotateCcw, Search, SlidersHorizontal, X } from "lucide-react";
import { bookCategories, coverImageUrl, filterBooks } from "../lib/books/catalogue.mjs";
import type { Book } from "../lib/books/catalogue.mjs";

const money = new Intl.NumberFormat("en-GB", { style: "currency", currency: "GBP" });

function Rating({ value }: { value: number }) {
  return <span className="stars" aria-label={`${value} out of 5 stars`}><span aria-hidden="true">{Array.from({ length: 5 }, (_, i) => <span key={i} className={i < value ? "filled" : ""}>★</span>)}</span><span className="rating-value" aria-hidden="true">{value}</span></span>;
}

function BookCover({ book, index }: { book: Book; index: number }) {
  const [failed, setFailed] = useState(false);
  const source = coverImageUrl(book.image_url);
  // Covers are remote catalogue thumbnails with a fixed size and a local error fallback.
  return <span className="book-cover">{source && !failed ? (
    // eslint-disable-next-line @next/next/no-img-element -- keep original remote covers without an image proxy
    <img
    src={source}
    alt={`Cover of ${book.title}`}
    width={42}
    height={60}
    loading="lazy"
    decoding="async"
    referrerPolicy="no-referrer"
    onError={() => setFailed(true)}
  />) : <span className={`book-tile tile-${index % 5}`} role="img" aria-label="Cover unavailable"><BookOpen size={21} strokeWidth={1.1} /></span>}</span>;
}

export default function BookExplorer() {
  const [books, setBooks] = useState<Book[]>([]);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [minRating, setMinRating] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [sample, setSample] = useState(false);
  const [updated, setUpdated] = useState<string | null>(null);
  const [revision, setRevision] = useState(0);
  const searchInput = useRef<HTMLInputElement>(null);

  function refresh() {
    setLoading(true);
    setError("");
    setRevision(n => n + 1);
  }

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/books", { cache: "no-store", signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw new Error("Catalogue request failed");
        return await response.json() as { books: Book[]; source: "sample" | "live"; fetchedAt?: string };
      })
      .then(data => {
        if (controller.signal.aborted) return;
        setBooks(data.books);
        setSample(data.source === "sample");
        setUpdated(data.fetchedAt ?? null);
      })
      .catch(() => {
        if (!controller.signal.aborted) setError("Check your connection and Supabase settings, or remove .dev.vars and restart to view the sample.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, [revision]);

  const categories = bookCategories(books);
  const invalidPrice = (minPrice !== "" && Number(minPrice) < 0) || (maxPrice !== "" && Number(maxPrice) < 0) || (minPrice !== "" && maxPrice !== "" && Number(minPrice) > Number(maxPrice));
  const filtered = invalidPrice ? [] : filterBooks(books, { query, category, minPrice: minPrice === "" ? null : Number(minPrice), maxPrice: maxPrice === "" ? null : Number(maxPrice), minRating });
  const activeCount = Number(Boolean(category)) + Number(minPrice !== "" || maxPrice !== "") + Number(minRating > 0);
  const hasFilters = activeCount > 0 || query !== "";
  function reset() { setQuery(""); setCategory(""); setMinPrice(""); setMaxPrice(""); setMinRating(0); }

  return <div className="app-shell">
    <header className="topbar"><Link className="brand" href="/" aria-label="Book Finder home"><span className="brand-icon"><BookOpen size={21} strokeWidth={1.6} /></span><span>book<span className="brand-italic">finder</span><span className="brand-dot">.</span></span></Link><div className="topbar-right"><span className="private-label"><span />{loading ? "Loading" : error ? "Unavailable" : sample ? "Sample catalogue" : "Live catalogue"}</span></div></header>
    <main>
      <section className="intro"><div><p className="eyebrow"><span /> THE READING ROOM</p><h1>A little curiosity.<br /><em>A good book.</em></h1><p className="intro-copy">Explore Books to Scrape. Find a story worth getting lost in.</p></div><div className="collection-mark"><BookOpen size={30} strokeWidth={1} /><span className="collection-number">{loading && !books.length ? "—" : books.length.toString().padStart(2, "0")}</span><span>books in the catalogue</span></div></section>
      <div className="workspace">
        <aside className="filters" aria-label="Filter books"><div className="filter-heading"><h2><SlidersHorizontal size={16} /> Refine your search</h2>{activeCount > 0 && <span className="filter-count">{activeCount}</span>}</div>
          <div className="filter-section"><label htmlFor="category">Category</label><div className="select-wrap"><select id="category" value={category} onChange={e => setCategory(e.target.value)}><option value="">All categories</option>{categories.map(c => <option key={c} value={c}>{c}</option>)}</select><ChevronDown size={14} /></div></div>
          <div className="filter-section"><label htmlFor="price-min">Price range <span className="label-note">GBP</span></label><div className="price-inputs"><div><span>£</span><input id="price-min" aria-label="Minimum price in GBP" type="number" min="0" step="0.01" placeholder="Min" value={minPrice} onChange={e => setMinPrice(e.target.value)} aria-invalid={invalidPrice} aria-describedby={invalidPrice ? "price-error" : undefined} /></div><span className="price-dash">—</span><div><span>£</span><input id="price-max" aria-label="Maximum price in GBP" type="number" min="0" step="0.01" placeholder="Max" value={maxPrice} onChange={e => setMaxPrice(e.target.value)} aria-invalid={invalidPrice} aria-describedby={invalidPrice ? "price-error" : undefined} /></div></div>{invalidPrice ? <p className="input-error" id="price-error">Use positive prices, with the minimum no higher than the maximum.</p> : <p className="field-hint">Find a read within your budget.</p>}</div>
          <fieldset className="filter-section rating-filter"><legend>Minimum rating</legend>{[0, 5, 4, 3, 2, 1].map(r => <label className={`rating-option ${minRating === r ? "selected" : ""}`} key={r}><input type="radio" name="rating" value={r} checked={minRating === r} onChange={() => setMinRating(r)} /><span className="radio-mark">{minRating === r && <span />}</span>{r === 0 ? <span>Any rating</span> : <><span aria-hidden="true" className="filter-stars">{"★".repeat(r)}<span>{"★".repeat(5-r)}</span></span><span className="rating-description">{r === 5 ? "5 stars" : `${r} & up`}</span><span className="sr-only">{r} stars or higher</span></>}</label>)}</fieldset>
          <button className="reset-button" onClick={reset} disabled={!hasFilters}><RotateCcw size={14} />Reset all filters</button>
          <div className="shelf-note"><span className="note-line" /><BookOpen size={22} strokeWidth={1.1} /><p>Your next favourite<br />might be one filter away.</p></div>
        </aside>
        <section className="results" aria-label="Book catalogue"><div className="search-row"><div className="search-box"><Search size={19} strokeWidth={1.6} /><input ref={searchInput} aria-label="Search book titles" placeholder="Search for a book title…" value={query} onChange={e => setQuery(e.target.value)} />{query && <button onClick={() => { setQuery(""); searchInput.current?.focus(); }} aria-label="Clear search"><X size={16} /></button>}</div><button className={`refresh-button ${loading ? "is-loading" : ""}`} onClick={refresh} disabled={loading} aria-label="Refresh books"><RefreshCw size={16} /><span>Refresh</span></button></div>
          <div className="results-heading"><p role="status" aria-live="polite">{loading ? "Loading your collection…" : error ? "Library unavailable" : <><strong>{filtered.length}</strong> {hasFilters ? `of ${books.length} books` : "books"}<span className="muted"> {hasFilters ? "match your search" : "in the catalogue"}</span></>}</p><span className="results-order">A—Z by title</span></div>
          {error ? <div className="empty-state" role="alert"><BookOpen size={38} strokeWidth={1} /><h2>Let’s get your library back.</h2><p>{error}</p><button className="solid-button" onClick={refresh}>Try again</button></div> : loading ? <div className="skeleton-list" aria-label="Loading books">{[0,1,2,3,4].map(i => <div className="skeleton-row" key={i}><span /><div><span /><span /></div><span /><span /></div>)}</div> : filtered.length === 0 ? <div className="empty-state"><Search size={36} strokeWidth={1} /><h2>{books.length ? "No books on this shelf." : "Your shelf is ready for its first book."}</h2><p>{invalidPrice ? "Adjust the price range to continue your search." : books.length ? "Try a different title or give your filters a little more room." : "Run your scraper, then refresh the collection."}</p>{hasFilters && <button className="solid-button" onClick={reset}>Clear search & filters</button>}</div> : <div className="table-scroll"><table><caption className="sr-only">Books matching your search and filters</caption><thead><tr><th scope="col" className="book-column">Book title</th><th scope="col">Category</th><th scope="col" className="price-column">Price</th><th scope="col">Rating</th><th scope="col" className="stock-column">Stock</th></tr></thead><tbody>{filtered.map((book, i) => <tr key={book.upc}><td className="title-cell"><a href={book.url} target="_blank" rel="noopener noreferrer" className="book-link"><BookCover key={book.image_url || book.upc} book={book} index={i} /><span className="book-title" title={book.title}>{book.title}</span><ArrowUpRight className="external-arrow" size={15} /><span className="sr-only"> (opens original book page in a new tab)</span></a></td><td><span className="category-tag">{book.category}</span></td><td className="price-cell">{money.format(book.price_gbp)}</td><td><Rating value={book.rating} /></td><td className="stock-cell">{book.stock_count === null ? <span className="muted">{book.availability}</span> : book.stock_count > 0 ? <span><span className="stock-dot" />{book.stock_count} <span className="stock-word">available</span></span> : <span className="muted">Out of stock</span>}</td></tr>)}</tbody></table></div>}
          <footer className="results-footer"><span><Check size={12} /> {updated ? `Updated ${new Date(updated).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}` : sample ? "Saved sample · 19 Dec 2026" : "No live update yet"}</span><span>Source: Books to Scrape <ArrowUpRight size={11} /></span></footer>
        </section>
      </div>
      <footer className="page-footer"><span>A collection for the curious.</span><span>Demo catalogue · Prices & ratings are sample data</span></footer>
    </main>
  </div>;
}
