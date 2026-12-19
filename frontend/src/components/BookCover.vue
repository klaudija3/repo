<script setup>
import { ref, watch } from 'vue'
import { t } from '../i18n'

const props = defineProps({
  book: { type: Object, required: true },
  image: { type: Object, default: null },
})
const failed = ref(false)

watch(() => props.image?.image_path, () => { failed.value = false })
</script>

<template>
  <img
    v-if="image?.image_path && !failed"
    class="cover-image"
    :src="image.image_path"
    :alt="image.alt_text || t('Naslovnica knjige {title}', { title: book.title })"
    @error="failed = true"
  />
  <template v-else>
    <span>{{ book.author }}</span>
    <strong>{{ book.title }}</strong>
  </template>
</template>

<style scoped>
.cover-image {
  display: block;
  width: 100%;
  height: 100%;
  max-height: 360px;
  object-fit: contain;
}
</style>
