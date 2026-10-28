/** @typedef {{ upc:string, title:string, category:string, price_gbp:number, rating:number, availability:string, stock_count:number|null, url:string, image_url?:string|null }} Book */
/** @typedef {{ query?:string, category?:string, minPrice?:number|null, maxPrice?:number|null, minRating?:number }} Filters */

/** @param {Book[]} books @param {Filters} filters @returns {Book[]} */
export function filterBooks(books, filters = {}) {
  const query = (filters.query || '').trim().toLocaleLowerCase();
  return books.filter(book =>
    (!query || book.title.toLocaleLowerCase().includes(query)) &&
    (!filters.category || book.category === filters.category) &&
    (filters.minPrice == null || book.price_gbp >= filters.minPrice) &&
    (filters.maxPrice == null || book.price_gbp <= filters.maxPrice) &&
    book.rating >= (filters.minRating || 0)
  );
}

/** @param {Book[]} books @returns {string[]} */
export function bookCategories(books) {
  return [...new Set(books.map(book => book.category))].sort((a, b) => a.localeCompare(b));
}

/** @param {string|null|undefined} value @returns {string|null} */
export function coverImageUrl(value) {
  if (!value) return null;
  try {
    const url = new URL(value);
    return url.origin === 'https://books.toscrape.com' && !url.username && !url.password && url.pathname.startsWith('/media/') ? url.href : null;
  } catch {
    return null;
  }
}
