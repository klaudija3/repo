import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { useCartStore } from './cart'

const book = { id: 'book-1', title: 'The First Book', price: 12.5 }
const anotherBook = { id: 'book-2', title: 'The Second Book', price: 7 }

describe('cart store', () => {
  let cart

  beforeEach(() => {
    setActivePinia(createPinia())
    cart = useCartStore()
  })

  it('adds books and increases quantity when the same book is added again', () => {
    cart.add(book)
    cart.add(book)
    cart.add(anotherBook)

    expect(cart.items).toEqual([
      { ...book, quantity: 2 },
      { ...anotherBook, quantity: 1 },
    ])
    expect(cart.count).toBe(3)
    expect(cart.total).toBe(32)
  })

  it('decreases quantity and drops the item at zero', () => {
    cart.add(book)
    cart.add(book)

    cart.decrease(book.id)
    expect(cart.items[0].quantity).toBe(1)
    expect(cart.total).toBe(12.5)

    cart.decrease(book.id)
    expect(cart.items).toEqual([])
    expect(cart.count).toBe(0)
  })

  it('removes all copies of the selected book', () => {
    cart.add(book)
    cart.add(book)
    cart.add(anotherBook)

    cart.remove(book.id)

    expect(cart.items).toEqual([{ ...anotherBook, quantity: 1 }])
    expect(cart.count).toBe(1)
    expect(cart.total).toBe(7)
  })

  it('clears the cart and resets its getters', () => {
    cart.add(book)
    cart.add(anotherBook)

    cart.clear()

    expect(cart.items).toEqual([])
    expect(cart.count).toBe(0)
    expect(cart.total).toBe(0)
  })
})
