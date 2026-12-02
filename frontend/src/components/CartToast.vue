<script setup>
import { t } from '../i18n'
import { ref, onUnmounted } from 'vue'
import { useCartStore } from '../stores/cart'

const cart = useCartStore()
const message = ref('')
let timer

function close() {
  clearTimeout(timer)
  message.value = ''
}

const unsubscribe = cart.$onAction(({ name, args, after }) => {
  if (name !== 'add') return
  after(() => {
    clearTimeout(timer)
    message.value = args[0].title
    timer = setTimeout(close, 3000)
  })
})

onUnmounted(() => {
  unsubscribe()
  clearTimeout(timer)
})
</script>

<template>
  <Teleport to="body">
    <div class="cart-toast-region" role="status" aria-live="polite">
      <Transition name="cart-toast">
        <div v-if="message" class="cart-toast">
          <span class="cart-toast-check" aria-hidden="true">✓</span>
          <div>
            <strong>{{ t('Dodano v košarico!') }}</strong>
            <div>{{ t('Knjiga »{title}« je dodana v košarico.', { title: message }) }}</div>
          </div>
          <button type="button" class="cart-toast-close" :aria-label="t('Zapri obvestilo')" @click="close">×</button>
        </div>
      </Transition>
    </div>
  </Teleport>
</template>

<style scoped>
.cart-toast-region { position: fixed; right: 24px; bottom: 24px; z-index: 9999; max-width: calc(100vw - 48px); }
.cart-toast { display: flex; align-items: center; gap: 12px; padding: 16px; border-radius: 10px; background: #285d43; color: white; box-shadow: 0 6px 24px #0003; }
.cart-toast strong { display: block; margin-bottom: 4px; }
.cart-toast-check { font-size: 24px; }
.cart-toast .cart-toast-close { background: transparent; color: white; border: 0; padding: 4px 8px; font-size: 22px; cursor: pointer; }
.cart-toast-enter-active, .cart-toast-leave-active { transition: opacity .2s, transform .2s; }
.cart-toast-enter-from, .cart-toast-leave-to { opacity: 0; transform: translateY(12px); }
@media (prefers-reduced-motion: reduce) { .cart-toast-enter-active, .cart-toast-leave-active { transition: none; } }
</style>
