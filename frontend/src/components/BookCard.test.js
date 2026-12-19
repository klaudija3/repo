import { mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { expect, it } from 'vitest'
import { formatPrice } from '../services/bookService'
import BookCard from './BookCard.vue'

it('renders book data, cover and links to the detail page', () => {
  const book = {
    id: 'book-1',
    title: 'The First Book',
    author: 'Jane Doe',
    category: 'Fiction',
    price: 12.5,
    image: { image_path: '/covers/book-1.jpg', alt_text: 'The First Book cover' },
  }
  const wrapper = mount(BookCard, {
    props: { book },
    global: { plugins: [createPinia()], stubs: { RouterLink: RouterLinkStub } },
  })

  try {
    expect(wrapper.get('h2').text()).toBe(book.title)
    expect(wrapper.get('.book-body p').text()).toBe(book.author)
    expect(wrapper.get('.book-body strong').text()).toBe(formatPrice(book.price))
    expect(wrapper.get('img').attributes()).toMatchObject({
      src: book.image.image_path,
      alt: book.image.alt_text,
    })
    expect(wrapper.findAllComponents(RouterLinkStub).map(link => link.props('to'))).toEqual([
      '/books/book-1',
      '/books/book-1',
    ])
  } finally {
    wrapper.unmount()
  }
})
