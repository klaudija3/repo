import assert from 'node:assert/strict'
import { afterEach, test } from 'vitest'
import api from '../services/api'
import { getBook, getBooks, getCategories } from '../services/bookService'

const defaultAdapter = api.defaults.adapter
afterEach(() => { api.defaults.adapter = defaultAdapter })

const category = { id: 'finance', name: 'Finance' }
const book = { id: 'book-1', title: '[SI] Psihologija denarja', category, price_cents: 1950 }

test('catalogue forwards filters and normalizes prices and titles', async () => {
  const params = {
    lang: 'sl', search: 'denar', category_id: category.id, page: 2, page_size: 20,
    min_price: 950, max_price: 2500, sort_by: 'price_cents', sort_order: 'asc',
  }
  const { signal } = new AbortController()
  const pagination = { page: 2, pages: 3 }
  api.defaults.adapter = async request => {
    assert.equal(request.url, '/books')
    assert.deepEqual(request.params, params)
    assert.equal(request.signal, signal)
    return { data: { books: [book], pagination } }
  }

  const result = await getBooks(params, signal)
  assert.deepEqual(result, {
    books: [{ ...book, title: 'Psihologija denarja', category: 'Finance', price: 19.5 }],
    pagination,
  })
})

test('book details request uses the route ID and language', async () => {
  api.defaults.adapter = async request => {
    assert.equal(request.url, '/books/book%2F1')
    assert.deepEqual(request.params, { lang: 'en' })
    return { data: { ...book, description: 'A practical guide to money.' } }
  }

  const result = await getBook('book/1', 'en')
  assert.equal(result.description, 'A practical guide to money.')
  assert.equal(result.price, 19.5)
})

test('categories are returned from the categories endpoint', async () => {
  api.defaults.adapter = async request => {
    assert.equal(request.url, '/books/categories')
    return { data: { categories: [category] } }
  }

  assert.deepEqual(await getCategories(), [category])
})
