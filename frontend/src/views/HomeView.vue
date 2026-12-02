<script setup>
import BookCard from '../components/BookCard.vue'
import { books } from '../services/bookService'
</script>
<template>
  <section class="hero">
    <small>SPLETNA KNJIGARNA</small>
    <h1>Vsaka knjiga je nova zgodba.</h1>
    <p>Odkrij slovenske klasike, otroške knjige in zgodbe za vsak dan.</p>
    <RouterLink class="button" to="/books">Razišči knjige</RouterLink>
  </section>
  <h2>Izbrane knjige</h2>
  <div class="grid"><BookCard v-for="book in books.slice(0, 3)" :key="book.id" :book="book" /></div>
</template>
