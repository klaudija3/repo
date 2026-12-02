import { defineStore } from 'pinia'
export const useCartStore = defineStore('cart', {
  state: () => ({ items: [] }),
  getters: {
    count: state => state.items.reduce((sum, item) => sum + item.quantity, 0),
    total: state => state.items.reduce((sum, item) => sum + item.price * item.quantity, 0)
  },
  actions: {
    add(book) {
      const item = this.items.find(item => item.id === book.id)
      if (item) item.quantity++
      else this.items.push({ ...book, quantity: 1 })
    },
    decrease(id) {
      const item = this.items.find(item => item.id === id)
      if (!item) return
      if (item.quantity > 1) item.quantity--
      else this.remove(id)
    },
    remove(id) { this.items = this.items.filter(item => item.id !== id) },
    clear() { this.items = [] }
  }
})
