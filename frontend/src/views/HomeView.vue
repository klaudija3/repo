<script setup>
import { locale, t } from '../i18n'
import BookCard from '../components/BookCard.vue'
import { useCatalogueRequest } from '../composables/useCatalogueRequest'
import { getBooks } from '../services/bookService'

const { data, error, loading } = useCatalogueRequest(
  () => ({ page_size: 3, lang: locale.value }),
  getBooks,
)
</script>
<template>
  <section class="hero">
    <small>{{ t('SPLETNA KNJIGARNA') }}</small>
    <h1>{{ t('Vsaka knjiga je nova zgodba.') }}</h1>
    <p>{{ t('Odkrij slovenske klasike, otroške knjige in zgodbe za vsak dan.') }}</p>
    <RouterLink class="button" to="/books">{{ t('Razišči knjige') }}</RouterLink>
  </section>
  <h2>{{ t('Izbrane knjige') }}</h2>
  <p v-if="loading" role="status">{{ t('Nalaganje knjig…') }}</p>
  <p v-else-if="error" role="alert">{{ t('Knjig ni bilo mogoče naložiti.') }}</p>
  <p v-else-if="!data.books.length">{{ t('Ni najdenih knjig.') }}</p>
  <div v-else class="grid">
    <BookCard v-for="book in data.books" :key="book.id" :book="book" />
  </div>
</template>
