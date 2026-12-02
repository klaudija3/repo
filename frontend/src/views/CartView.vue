<script setup>
import { ref } from 'vue'
import { t } from '../i18n'
import { useCartStore } from '../stores/cart'
import { formatPrice } from '../services/bookService'
const cart = useCartStore()
const emptyCartDialog = ref(null)
function openEmptyCartDialog() {
  emptyCartDialog.value?.showModal()
}
function closeEmptyCartDialog() {
  emptyCartDialog.value?.close()
}
function confirmEmptyCart() {
  closeEmptyCartDialog()
  cart.clear()
}
</script>
<template>
  <h1>{{ t('Košarica') }}</h1>
  <section v-if="!cart.items.length" class="card padded"><p>{{ t('Tvoja košarica je prazna.') }}</p><RouterLink to="/books">{{ t('Nadaljuj nakupovanje') }}</RouterLink></section>
  <template v-else>
    <div class="card padded cart-row" v-for="item in cart.items" :key="item.id">
      <div><strong>{{ item.title }}</strong><p>{{ formatPrice(item.price) }} / {{ t('kos') }}</p></div>
      <div class="quantity"><button @click="cart.decrease(item.id)" :aria-label="t('Zmanjšaj količino')">−</button>{{ item.quantity }}<button @click="cart.add(item)" :aria-label="t('Povečaj količino')">+</button></div>
      <strong>{{ formatPrice(item.price * item.quantity) }}</strong><button class="secondary" @click="cart.remove(item.id)">{{ t('Odstrani') }}</button>
    </div>
    <section class="card padded summary"><div class="cart-summary-top">
      <h2>{{ t('Skupaj:') }} {{ formatPrice(cart.total) }}</h2>
      <button type="button" class="secondary" @click="openEmptyCartDialog">{{ t('Izprazni košarico') }}</button>
    </div><div class="cart-actions"><RouterLink to="/books">{{ t('Nadaljuj nakupovanje') }}</RouterLink><RouterLink class="button" to="/checkout">{{ t('Nadaljuj na naročilo →') }}</RouterLink></div></section>
  </template>
  <dialog ref="emptyCartDialog" class="empty-cart-dialog" aria-labelledby="empty-cart-title" aria-describedby="empty-cart-description">
    <h2 id="empty-cart-title">{{ t('Izprazni košarico?') }}</h2>
    <p id="empty-cart-description">{{ t('Ali res želiš odstraniti vse izdelke iz košarice?') }}</p>
    <div class="empty-cart-actions">
      <button type="button" class="secondary" autofocus @click="closeEmptyCartDialog">{{ t('Prekliči') }}</button>
      <button type="button" class="danger-button" @click="confirmEmptyCart">{{ t('Izprazni košarico') }}</button>
    </div>
  </dialog>
</template>
<style scoped>
.cart-actions { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin-top: 20px; }
.cart-summary-top { display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.cart-summary-top h2 { margin: 0; }
.empty-cart-dialog { position: fixed; inset: 0; margin: auto; width: min(440px, calc(100% - 32px)); max-width: none; box-sizing: border-box; padding: 28px; border: 1px solid #ddd; border-radius: 12px; color: #23332c; background: #fff; box-shadow: 0 16px 60px #0003; }
.empty-cart-dialog::backdrop { background: rgba(0, 0, 0, .45); }
.empty-cart-dialog h2 { margin: 0 0 12px; }
.empty-cart-dialog p { margin: 0 0 24px; }
.empty-cart-actions { display: flex; justify-content: flex-end; gap: 12px; flex-wrap: wrap; }
.empty-cart-actions .danger-button { background: #a52c2c; border-color: #a52c2c; color: white; }
.empty-cart-actions .danger-button:hover { background: #842323; }
</style>
