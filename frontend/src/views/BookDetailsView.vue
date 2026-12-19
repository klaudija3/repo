<script setup>
import { locale, t } from '../i18n'
import { useCatalogueRequest } from '../composables/useCatalogueRequest'
import { useRoute } from 'vue-router'
import { getBook, formatPrice } from '../services/bookService'
import { useCartStore } from '../stores/cart'
const route = useRoute()
const { data: book, error, loading } = useCatalogueRequest(
  () => ({ id: route.params.id, lang: locale.value }),
  ({ id, lang }, signal) => getBook(id, lang, signal),
)
const cart = useCartStore()
</script>
<template>
  <RouterLink to="/books">{{ t('← Nazaj na knjige') }}</RouterLink>
  <p v-if="loading" role="status">{{ t('Nalaganje knjig…') }}</p>
  <p v-else-if="error?.response?.status === 404 || error?.response?.status === 400">{{ t('Knjiga ne obstaja.') }}</p>
  <p v-else-if="error" role="alert">{{ t('Knjige ni bilo mogoče naložiti.') }}</p>
  <section v-else-if="book" class="detail card">
    <div class="cover"><span>{{ book.author }}</span><strong>{{ book.title }}</strong></div>
    <div><small>{{ t(book.category) }}</small><h1>{{ book.title }}</h1><p>{{ book.author }}</p><p>{{ t(book.description) }}</p><h2>{{ formatPrice(book.price) }}</h2><button @click="cart.add(book)">{{ t('Dodaj v košarico') }}</button></div>
  </section>
</template>
