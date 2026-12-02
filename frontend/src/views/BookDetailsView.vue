<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { getBook, formatPrice } from '../services/bookService'
import { useCartStore } from '../stores/cart'
const route = useRoute()
const book = computed(() => getBook(route.params.id))
const cart = useCartStore()
</script>
<template>
  <RouterLink to="/books">← Nazaj na knjige</RouterLink>
  <section v-if="book" class="detail card">
    <div class="cover" :style="{ background: book.color }"><span>{{ book.author }}</span><strong>{{ book.title }}</strong></div>
    <div><small>{{ book.category }}</small><h1>{{ book.title }}</h1><p>{{ book.author }}</p><p>{{ book.description }}</p><h2>{{ formatPrice(book.price) }}</h2><button @click="cart.add(book)">Dodaj v košarico</button></div>
  </section>
  <p v-else>Knjiga ne obstaja.</p>
</template>
