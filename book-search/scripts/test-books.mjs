import test from 'node:test';
import assert from 'node:assert/strict';
import { filterBooks, bookCategories, coverImageUrl } from '../lib/books/catalogue.mjs';
import { fetchBooks } from '../lib/books/supabase.mjs';

const books = [
  { upc:'a',title:'A Light in the Attic',category:'Poetry',price_gbp:51.77,rating:3,stock_count:22 },
  { upc:'b',title:'The Black Maria',category:'Poetry',price_gbp:52.15,rating:1,stock_count:19 },
  { upc:'c',title:'Sapiens',category:'History',price_gbp:54.23,rating:5,stock_count:0 },
];
test('search is case-insensitive and trims whitespace', () => assert.deepEqual(filterBooks(books,{query:' LIGHT '}),[books[0]]));
test('category, inclusive price bounds, rating, and search all combine', () => assert.deepEqual(filterBooks(books,{query:'attic',category:'Poetry',minPrice:51.77,maxPrice:51.77,minRating:3}),[books[0]]));
test('minimum rating and no matches', () => {
  assert.deepEqual(filterBooks(books,{minRating:4}),[books[2]]);
  assert.deepEqual(filterBooks(books,{category:'History',maxPrice:10}),[]);
  assert.deepEqual(filterBooks(books,{minPrice:60,maxPrice:10}),[]);
});
test('clearing filters restores all books; category list is unique and sorted', () => {
  assert.deepEqual(filterBooks(books,{}),books);
  assert.deepEqual(bookCategories(books),['History','Poetry']);
});
test('server fetch follows actual page sizes and only sends the key upstream', async () => {
  const calls=[];
  const request=async (url,options) => {
    calls.push({url,options});
    return Response.json(calls.length===1?books.slice(0,2):books.slice(2),{headers:{'content-range':calls.length===1?'0-1/3':'2-2/3'}});
  };
  const result=await fetchBooks({SUPABASE_URL:'https://example.supabase.co',SUPABASE_SECRET_KEY:'sb_secret_test'},request);
  assert.equal(result.length,3);
  assert.equal(calls[1].url.searchParams.get('offset'),'2');
  assert.equal(calls[0].options.headers.apikey,'sb_secret_test');
  assert.equal(JSON.stringify(result).includes('sb_secret_test'),false);
});
test('upstream errors do not expose response content or the key', async () => {
  await assert.rejects(fetchBooks({SUPABASE_URL:'https://example.supabase.co',SUPABASE_SECRET_KEY:'sb_secret_test'},async()=>new Response('private diagnostics',{status:403})),{message:'The book catalogue could not be loaded.'});
});

test('cover URLs allow source artwork and reject other hosts or unsafe schemes', () => {
  assert.equal(coverImageUrl('https://books.toscrape.com/media/cache/cover.jpg'), 'https://books.toscrape.com/media/cache/cover.jpg');
  for (const value of [null, '', 'javascript:alert(1)', 'https://example.com/image.jpg', 'https://books.toscrape.com/catalogue/index.html', 'https://user:pass@books.toscrape.com/media/a.jpg']) {
    assert.equal(coverImageUrl(value), null);
  }
});


test('publishable key is preferred and is not used as a bearer token', async () => {
  const result = await fetchBooks({ SUPABASE_URL: 'https://example.supabase.co', SUPABASE_PUBLISHABLE_KEY: 'sb_publishable_test', SUPABASE_SECRET_KEY: 'sb_secret_unused' }, async (_url, options) => {
    assert.equal(options.headers.apikey, 'sb_publishable_test');
    assert.equal(options.headers.Authorization, undefined);
    return Response.json(books);
  });
  assert.deepEqual(result, books);
});
