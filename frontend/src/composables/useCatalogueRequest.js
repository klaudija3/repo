import { shallowRef, watch } from 'vue'

export function useCatalogueRequest(source, load) {
  const data = shallowRef(null)
  const error = shallowRef(null)
  const loading = shallowRef(true)

  watch(source, async (value, _, onCleanup) => {
    const request = new AbortController()
    onCleanup(() => request.abort())
    loading.value = true
    error.value = null

    try {
      const result = await load(value, request.signal)
      if (!request.signal.aborted) data.value = result
    } catch (failure) {
      if (!request.signal.aborted) error.value = failure
    } finally {
      if (!request.signal.aborted) loading.value = false
    }
  }, { immediate: true })

  return { data, error, loading }
}
