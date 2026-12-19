<script setup>
import { locale, t } from '../i18n'
import { computed } from 'vue'
import BookCover from '../components/BookCover.vue'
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
const primaryImage = computed(() => book.value?.image || book.value?.images?.[0])
const otherImages = computed(() => book.value?.images?.filter(
  image => image.image_path !== primaryImage.value?.image_path,
) ?? [])
const formats = {
  hardcover: 'Trda vezava',
  paperback: 'Mehka vezava',
  ebook: 'E-knjiga',
  audiobook: 'Zvočna knjiga',
  other: 'Drugo',
}
</script>
<template>
  <RouterLink to="/books">{{ t('← Nazaj na knjige') }}</RouterLink>
  <p v-if="loading" role="status">{{ t('Nalaganje knjig…') }}</p>
  <p v-else-if="error?.response?.status === 404 || error?.response?.status === 400">{{ t('Knjiga ne obstaja.') }}</p>
  <p v-else-if="error" role="alert">{{ t('Knjige ni bilo mogoče naložiti.') }}</p>
  <section v-else-if="book" class="detail card">
    <div>
      <div class="cover"><BookCover :book="book" :image="primaryImage" /></div>
      <div v-if="otherImages.length" class="product-images">
        <div v-for="image in otherImages" :key="image.id || image.image_path" class="cover">
          <BookCover :book="book" :image="image" />
        </div>
      </div>
    </div>
    <div>
      <small>{{ book.category }}</small>
      <h1>{{ book.title }}</h1>
      <p>{{ book.author }}</p>
      <p>{{ book.description }}</p>
      <p v-if="book.format">{{ t('Format') }} · {{ t(formats[book.format] || book.format) }}</p>
      <p>{{ t(book.is_available ? 'Na zalogi' : 'Ni na zalogi') }}</p>
      <h2>{{ formatPrice(book.price) }}</h2>
      <button @click="cart.add(book)">{{ t('Dodaj v košarico') }}</button>
    </div>
  </section>
</template>

<style scoped>
.product-images {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(150px, 100%), 1fr));
  gap: 12px;
  margin-top: 12px;
}
</style>
