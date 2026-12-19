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

export async function getBooks(params, signal) {
  const { data } = await api.get('/books', { params, signal })
  return { books: data.books.map(toBook), pagination: data.pagination }
}

export async function getCategories(signal) {
  const { data } = await api.get('/books/categories', { signal })
  return data.categories
}

export async function getBook(id, lang, signal) {
  const { data } = await api.get(`/books/${encodeURIComponent(id)}`, { params: { lang }, signal })
  return toBook(data)
}

export const formatPrice = value => new Intl.NumberFormat(locale.value === 'en' ? 'en-IE' : 'sl-SI', { style: 'currency', currency: 'EUR' }).format(value)
