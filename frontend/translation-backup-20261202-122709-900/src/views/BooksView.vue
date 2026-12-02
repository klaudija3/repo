<script setup>
import { t } from '../i18n'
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
  <h1>{{ t('Naše knjige') }}</h1>
  <div class="filters">
    <input v-model="search" :aria-label="t('Iskanje knjig')" :placeholder="t('Išči po naslovu ali avtorju')" />
    <select v-model="category" :aria-label="t('Kategorija')"><option value="">{{ t('Vse kategorije') }}</option><option v-for="item in categories" :key="item" :value="item">{{ t(item) }}</option></select>
  </div>
  <p v-if="!filtered.length">{{ t('Ni najdenih knjig.') }}</p>
  <div class="grid"><BookCard v-for="book in filtered" :key="book.id" :book="book" /></div>
</template>
