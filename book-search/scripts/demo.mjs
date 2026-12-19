// Short, repeatable demonstration using the same filtering code as Book Finder.
import { readFileSync } from 'node:fs';
import { filterBooks } from '../lib/books/catalogue.mjs';

const books = JSON.parse(readFileSync(new URL('../lib/books/sample.json', import.meta.url), 'utf8'));
const filters = {};
console.log('Books in the Supabase snapshot:', books.length);
for (const [label, change] of [
  ['Title contains "Light"', { query: 'Light' }],
  ['Poetry', { category: 'Poetry' }],
  ['GBP 50 to 55', { minPrice: 50, maxPrice: 55 }],
  ['At least 3 stars', { minRating: 3 }],
]) {
  Object.assign(filters, change);
  console.log(label, '->', filterBooks(books, filters).length, 'matches');
}
for (const book of filterBooks(books, filters)) {
  console.log(book.title, '| GBP', book.price_gbp.toFixed(2), '|', book.rating, 'stars |', book.stock_count, 'available');
  console.log(book.url);
}
console.log('Reset ->', filterBooks(books, {}).length, 'books');
