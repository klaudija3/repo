<script setup>
import { ref, computed } from 'vue'
import BookCard from '../components/BookCard.vue'
import { books } from '../services/bookService'
const search = ref('')
const category = ref('')
const categories = [...new Set(books.map(book => book.category))]
const filtered = computed(() => books.filter(book => {
  const query = search.value.trim().toLocaleLowerCase('sl')
  return `${book.title} ${book.author}`.toLocaleLowerCase('sl').includes(query) && (!category.value || book.category === category.value)
}))
</script>
<template>
  <h1>Naše knjige</h1>
  <div class="filters">
    <input v-model="search" aria-label="Iskanje knjig" placeholder="Išči po naslovu ali avtorju" />
    <select v-model="category" aria-label="Kategorija"><option value="">Vse kategorije</option><option v-for="item in categories" :key="item">{{ item }}</option></select>
  </div>
  <p v-if="!filtered.length">Ni najdenih knjig.</p>
  <div class="grid"><BookCard v-for="book in filtered" :key="book.id" :book="book" /></div>
</template>
