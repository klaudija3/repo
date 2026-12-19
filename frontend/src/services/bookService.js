import api from './api'
import { locale } from '../i18n'

function toBook(book) {
  return {
    ...book,
    title: book.title.replace(/^\[SI\]\s+/u, ''),
    category: book.category?.name ?? '',
    price: book.price_cents / 100,
  }
}

/**
 * GET /api/books. List books with server-side filtering and pagination.
 * @param {Object} params Query parameters.
 * @param {number} [params.page] Page number, starting at 1.
 * @param {number} [params.page_size] Books per page, up to 100.
 * @param {string} [params.search] Search term.
 * @param {string} [params.category_id] Category UUID.
 * @param {number} [params.min_price] Minimum price in cents.
 * @param {number} [params.max_price] Maximum price in cents.
 * @param {string} [params.sort_by] Field to sort by.
 * @param {'asc'|'desc'} [params.sort_order] Sort direction.
 * @param {string} [params.lang] Language code for localized book content.
 * @param {AbortSignal} [signal] Cancels an outdated request.
 * @returns {Promise<{books: Object[], pagination: Object}>}
 */
export async function getBooks(params, signal) {
  const { data } = await api.get('/books', { params, signal })
  return { books: data.books.map(toBook), pagination: data.pagination }
}

/**
 * GET /api/books/categories. Load the catalogue categories.
 * @param {AbortSignal} [signal] Cancels the request.
 * @returns {Promise<Object[]>}
 */
export async function getCategories(signal) {
  const { data } = await api.get('/books/categories', { signal })
  return data.categories
}

/**
 * GET /api/books/{id}. Load one localized product by UUID.
 * @param {string} id Book UUID.
 * @param {string} lang Language code for localized book content.
 * @param {AbortSignal} [signal] Cancels an outdated request.
 * @returns {Promise<Object>}
 */
export async function getBook(id, lang, signal) {
  const { data } = await api.get(`/books/${encodeURIComponent(id)}`, { params: { lang }, signal })
  return toBook(data)
}

export const formatPrice = value => new Intl.NumberFormat(locale.value === 'en' ? 'en-IE' : 'sl-SI', { style: 'currency', currency: 'EUR' }).format(value)
