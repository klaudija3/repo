<script setup>
import { t } from '../i18n'
import { useCartStore } from '../stores/cart'
import { formatPrice } from '../services/bookService'
import BookCover from './BookCover.vue'
defineProps({ book: { type: Object, required: true } })
const cart = useCartStore()
</script>
<template>
  <article class="card book">
    <RouterLink :to="`/books/${book.id}`" class="cover">
      <BookCover :book="book" :image="book.image || book.images?.[0]" />
    </RouterLink>
    <div class="book-body">
      <small>{{ t(book.category) }}</small>
      <h2 :title="book.title">{{ book.title }}</h2><p>{{ book.author }}</p>
      <strong>{{ formatPrice(book.price) }}</strong>
      <RouterLink :to="`/books/${book.id}`">{{ t('Več o knjigi') }}</RouterLink>
      <button @click="cart.add(book)">{{ t('Dodaj v košarico') }}</button>
    </div>
  </article>
</template>

<style scoped>
.book .cover {
  gap: 12px;
  padding: 22px;
}

.cover > :deep(span) {
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cover :deep(strong),
.book-body h2 {
  display: -webkit-box;
  overflow: hidden;
  overflow-wrap: anywhere;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.cover :deep(strong) {
  font-size: 26px;
  line-height: 1.15;
}
</style>
