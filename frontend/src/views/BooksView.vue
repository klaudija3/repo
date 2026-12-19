<script setup>
import { ref, watch } from 'vue'
import { locale, t } from '../i18n'
import BookCard from '../components/BookCard.vue'
import { useCatalogueRequest } from '../composables/useCatalogueRequest'
import { getBooks, getCategories } from '../services/bookService'

const search = ref('')
const query = ref('')
const category = ref('')
const page = ref(1)

watch(search, (value, _, onCleanup) => {
  const timeout = setTimeout(() => {
    page.value = 1
    query.value = value.trim()
  }, 250)
  onCleanup(() => clearTimeout(timeout))
})

watch([category, locale], () => { page.value = 1 }, { flush: 'sync' })

const { data: result, error, loading } = useCatalogueRequest(
  () => ({
    page: page.value,
    lang: locale.value,
    search: query.value || undefined,
    category_id: category.value || undefined,
  }),
  getBooks,
)
const { data: categories, error: categoryError } = useCatalogueRequest(
  () => null,
  (_, signal) => getCategories(signal),
)
</script>

<template>
  <h1>{{ t('Naše knjige') }}</h1>
  <div class="filters">
    <input v-model="search" :aria-label="t('Iskanje knjig')" :placeholder="t('Išči po naslovu ali avtorju')" />
    <select v-model="category" :aria-label="t('Kategorija')" :disabled="!categories">
      <option value="">{{ t('Vse kategorije') }}</option>
      <option v-for="item in categories" :key="item.id" :value="item.id">{{ item.name }}</option>
    </select>
  </div>
  <p v-if="categoryError" role="status">{{ t('Kategorij ni bilo mogoče naložiti.') }}</p>
  <p v-if="loading" role="status">{{ t('Nalaganje knjig…') }}</p>
  <p v-else-if="error" role="alert">{{ t('Knjig ni bilo mogoče naložiti.') }}</p>
  <template v-else-if="result">
    <p v-if="!result.books.length">{{ t('Ni najdenih knjig.') }}</p>
    <div v-else class="grid">
      <BookCard v-for="book in result.books" :key="book.id" :book="book" />
    </div>
  </template>
  <div v-if="result && !error && result.pagination.pages > 1" class="pagination">
    <button type="button" :disabled="loading || page <= 1" @click="page--">{{ t('Prejšnja stran') }}</button>
    <span>{{ t('Stran {page} od {pages}', { page, pages: result.pagination.pages }) }}</span>
    <button type="button" :disabled="loading || page >= result.pagination.pages" @click="page++">{{ t('Naslednja stran') }}</button>
  </div>
</template>

<style scoped>
.pagination {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 12px 24px;
  margin-block: 32px 24px;
}

.pagination span {
  text-align: center;
}
</style>
