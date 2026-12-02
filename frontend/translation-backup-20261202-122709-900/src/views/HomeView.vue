<script setup>
import { t } from '../i18n'
import BookCard from '../components/BookCard.vue'
import { books } from '../services/bookService'
</script>
<template>
  <section class="hero">
    <small>{{ t('SPLETNA KNJIGARNA') }}</small>
    <h1>{{ t('Vsaka knjiga je nova zgodba.') }}</h1>
    <p>{{ t('Odkrij slovenske klasike, otroške knjige in zgodbe za vsak dan.') }}</p>
    <RouterLink class="button" to="/books">{{ t('Razišči knjige') }}</RouterLink>
  </section>
  <h2>{{ t('Izbrane knjige') }}</h2>
  <div class="grid"><BookCard v-for="book in books.slice(0, 3)" :key="book.id" :book="book" /></div>
</template>
