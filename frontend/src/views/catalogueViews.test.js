import { enableAutoUnmount, flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { setLanguage, t } from '../i18n'
import BookDetailsView from './BookDetailsView.vue'
import BooksView from './BooksView.vue'

const { get } = vi.hoisted(() => ({ get: vi.fn() }))
vi.mock('axios', () => ({ default: { create: () => ({ get }) } }))
enableAutoUnmount(afterEach)

const category = { id: 'finance', name: 'Finance' }
const cover = { id: 'cover', image_path: '/covers/book.jpg', alt_text: 'Original book jacket' }
const book = {
  id: 'book-1',
  title: 'The Psychology of Money',
  author: 'Morgan Housel',
  description: 'A practical guide to money.',
  category,
  price_cents: 1950,
  format: 'paperback',
  is_available: true,
  image: cover,
  images: [cover],
}

function mountList() {
  return mount(BooksView, {
    global: { plugins: [createPinia()], stubs: { RouterLink: RouterLinkStub } },
  })
}

async function mountDetails() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/books', component: BooksView },
      { path: '/books/:id', component: BookDetailsView },
    ],
  })
  await router.push('/books/book-1')
  return {
    router,
    wrapper: mount(BookDetailsView, { global: { plugins: [createPinia(), router] } }),
  }
}

beforeEach(() => {
  setLanguage('sl')
  get.mockReset()
  get.mockImplementation(async (url, { params } = {}) => {
    const localized = params?.lang === 'sl' ? { ...book, title: 'Psihologija denarja' } : book
    if (url === '/books/categories') return { data: { categories: [category] } }
    if (url === '/books') return { data: { books: [localized], pagination: { pages: 2 } } }
    return { data: localized }
  })
})

afterEach(() => {
  vi.useRealTimers()
  setLanguage('sl')
})

describe('BooksView', () => {
  it('renders the returned books and reloads them when the language changes', async () => {
    const wrapper = mountList()
    expect(wrapper.get('[role="status"]').text()).toContain('Nalaganje knjig')
    await flushPromises()
    expect(wrapper.get('h2').text()).toBe('Psihologija denarja')
    expect(wrapper.get('img').attributes('alt')).toBe(cover.alt_text)
    await wrapper.get('img').trigger('error')
    expect(wrapper.find('img').exists()).toBe(false)
    expect(wrapper.get('.cover').text()).toContain('Psihologija denarja')

    setLanguage('en')
    await flushPromises()

    expect(get).toHaveBeenLastCalledWith('/books', expect.objectContaining({
      params: expect.objectContaining({ lang: 'en' }),
    }))
    expect(wrapper.get('h2').text()).toBe(book.title)
  })

  it('sends search, category, price, sorting and pagination from the controls', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    const wrapper = mountList()
    await flushPromises()

    await wrapper.get('input[aria-label="Iskanje knjig"]').setValue(' denar ')
    await vi.advanceTimersByTimeAsync(250)
    await wrapper.get('select[aria-label="Kategorija"]').setValue(category.id)
    await wrapper.get('select[aria-label="Razvrsti knjige"]').setValue('price_cents:asc')
    const [minimum, maximum] = wrapper.findAll('input[type="number"]')
    await minimum.setValue('9.5')
    await maximum.setValue('25')
    await wrapper.get('form').trigger('submit')
    await flushPromises()

    await wrapper.get('.pagination button:last-child').trigger('click')
    await flushPromises()

    expect(get).toHaveBeenLastCalledWith('/books', expect.objectContaining({
      params: {
        page: 2, page_size: 20, lang: 'sl', search: 'denar', category_id: category.id,
        min_price: 950, max_price: 2500, sort_by: 'price_cents', sort_order: 'asc',
      },
    }))
  })

  it('shows an error when the API is unreachable', async () => {
    get.mockRejectedValue(new Error('Network Error'))
    const wrapper = mountList()
    await flushPromises()

    expect(wrapper.get('[role="alert"]').text()).toBe('Knjig ni bilo mogoče naložiti.')
    expect(wrapper.find('.grid').exists()).toBe(false)
  })
})

describe('BookDetailsView', () => {
  it('loads the route ID and reloads after the route or language changes', async () => {
    const { router, wrapper } = await mountDetails()
    await flushPromises()

    expect(get).toHaveBeenLastCalledWith('/books/book-1', expect.objectContaining({ params: { lang: 'sl' } }))
    expect(wrapper.get('h1').text()).toBe('Psihologija denarja')
    expect(wrapper.text()).toContain(book.description)
    expect(wrapper.text()).toContain('Mehka vezava')
    expect(wrapper.text()).toContain('Na zalogi')
    expect(wrapper.get('img').attributes('alt')).toBe(cover.alt_text)

    await router.push('/books/book-2')
    await flushPromises()
    expect(get).toHaveBeenLastCalledWith('/books/book-2', expect.objectContaining({ params: { lang: 'sl' } }))

    setLanguage('en')
    await flushPromises()
    expect(get).toHaveBeenLastCalledWith('/books/book-2', expect.objectContaining({ params: { lang: 'en' } }))
    expect(wrapper.get('h1').text()).toBe(book.title)
  })

  it('shows the not-found message when the API returns 404', async () => {
    get.mockRejectedValue({ response: { status: 404 } })
    const { wrapper } = await mountDetails()
    await flushPromises()

    expect(wrapper.text()).toContain('Knjiga ne obstaja.')
    expect(wrapper.find('.detail').exists()).toBe(false)
  })

  it('shows an error when the API is unreachable', async () => {
    get.mockRejectedValue(new Error('Network Error'))
    const { wrapper } = await mountDetails()
    await flushPromises()

    expect(wrapper.get('[role="alert"]').text()).toBe(t('Knjige ni bilo mogoče naložiti.'))
    expect(wrapper.find('.detail').exists()).toBe(false)
  })
})
