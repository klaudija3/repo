<script setup>
import { t } from '../i18n'
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { getBook, formatPrice } from '../services/bookService'
import { useCartStore } from '../stores/cart'
const route = useRoute()
const book = computed(() => getBook(route.params.id))
const cart = useCartStore()
</script>
<template>
  <RouterLink to="/books">{{ t('← Nazaj na knjige') }}</RouterLink>
  <section v-if="book" class="detail card">
    <div class="cover" :style="{ background: book.color }"><span>{{ book.author }}</span><strong>{{ book.title }}</strong></div>
    <div><small>{{ t(book.category) }}</small><h1>{{ book.title }}</h1><p>{{ book.author }}</p><p>{{ t(book.description) }}</p><h2>{{ formatPrice(book.price) }}</h2><button @click="cart.add(book)">{{ t('Dodaj v košarico') }}</button></div>
  </section>
  <p v-else>{{ t('Knjiga ne obstaja.') }}</p>
</template>
