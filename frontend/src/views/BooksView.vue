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
const minimumPrice = ref('')
const maximumPrice = ref('')
const price = ref({})
const priceError = ref(false)
const sort = ref('created_at:desc')

function applyPrice() {
  const min = minimumPrice.value === '' ? undefined : Math.round(minimumPrice.value * 100)
  const max = maximumPrice.value === '' ? undefined : Math.round(maximumPrice.value * 100)
  priceError.value = min !== undefined && max !== undefined && min > max
  if (priceError.value) return

  page.value = 1
  price.value = { min_price: min, max_price: max }
}

watch(search, (value, _, onCleanup) => {
  const timeout = setTimeout(() => {
    page.value = 1
    query.value = value.trim()
  }, 250)
  onCleanup(() => clearTimeout(timeout))
})

watch([category, locale, sort], () => { page.value = 1 }, { flush: 'sync' })

const { data: result, error, loading } = useCatalogueRequest(
  () => ({
    page: page.value,
    page_size: 20,
    lang: locale.value,
    search: query.value || undefined,
    category_id: category.value || undefined,
    ...price.value,
    sort_by: sort.value.split(':')[0],
    sort_order: sort.value.split(':')[1],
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
    <select v-model="sort" :aria-label="t('Razvrsti knjige')">
      <option value="created_at:desc">{{ t('Najnovejše') }}</option>
      <option value="price_cents:asc">{{ t('Cena od najnižje') }}</option>
      <option value="price_cents:desc">{{ t('Cena od najvišje') }}</option>
      <option value="title:asc">{{ t('Naslov od A do Ž') }}</option>
    </select>
  </div>
  <form class="filters price-filters" @submit.prevent="applyPrice">
    <label>{{ t('Najnižja cena (€)') }}<input v-model.number="minimumPrice" type="number" min="0" step="0.01" /></label>
    <label>{{ t('Najvišja cena (€)') }}<input v-model.number="maximumPrice" type="number" min="0" step="0.01" /></label>
    <button type="submit">{{ t('Uporabi cenovni filter') }}</button>
  </form>
  <p v-if="priceError" class="error" role="alert">{{ t('Najnižja cena ne sme presegati najvišje.') }}</p>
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
.price-filters { flex-direction: row; align-items: end; }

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
