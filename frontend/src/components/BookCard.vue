<script setup>
import { useCartStore } from '../stores/cart'
import { formatPrice } from '../services/bookService'
defineProps({ book: { type: Object, required: true } })
const cart = useCartStore()
</script>
<template>
  <article class="card book">
    <RouterLink :to="`/books/${book.id}`" class="cover" :style="{ background: book.color }">
      <span>{{ book.author }}</span><strong>{{ book.title }}</strong><small>KNJIŽNI KOTIČEK</small>
    </RouterLink>
    <div class="book-body">
      <small>{{ book.category }}</small>
      <h2>{{ book.title }}</h2><p>{{ book.author }}</p>
      <strong>{{ formatPrice(book.price) }}</strong>
      <RouterLink :to="`/books/${book.id}`">Več o knjigi</RouterLink>
      <button @click="cart.add(book)">Dodaj v košarico</button>
    </div>
  </article>
</template>
