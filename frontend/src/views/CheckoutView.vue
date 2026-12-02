<script setup>
import { t } from '../i18n'
import { reactive, ref } from 'vue'
import { useCartStore } from '../stores/cart'
import { useAuthStore } from '../stores/auth'
import { formatPrice } from '../services/bookService'
const cart = useCartStore()
const auth = useAuthStore()
const customer = reactive({ name: auth.user?.name || '', email: auth.user?.email || '', address: '', postcode: '', city: '' })
const confirmed = ref(false)
const orderTotal = ref(0)
function placeOrder() {
  if (!cart.count || confirmed.value) return
  orderTotal.value = cart.total
  cart.clear()
  confirmed.value = true
}
</script>
<template>
  <h1>{{ t('Zaključek naročila') }}</h1>
  <section v-if="confirmed" class="card padded">
    <h2>{{ t('Hvala za naročilo!') }}</h2>
    <p>{{ t('Testno naročilo je zaključeno. Način plačila: po povzetju.') }}</p>
    <p>{{ t('Skupaj:') }} {{ formatPrice(orderTotal) }}</p>
    <p class="notice">{{ t('To je predstavitvena različica. Naročilo ni poslano v zaledje.') }}</p>
    <RouterLink class="button" to="/books">{{ t('Nazaj na knjige') }}</RouterLink>
  </section>
  <section v-else-if="!cart.count" class="card padded">
    <p>{{ t('Tvoja košarica je prazna.') }}</p><RouterLink to="/books">{{ t('Razišči knjige') }}</RouterLink>
  </section>
  <div v-else class="checkout-grid">
    <section class="card padded">
      <h2>{{ t('Podatki za dostavo') }}</h2>
      <form @submit.prevent="placeOrder">
        <label>{{ t('Ime in priimek') }}<input v-model.trim="customer.name" autocomplete="name" required /></label>
        <label>{{ t('E-poštni naslov') }}<input v-model.trim="customer.email" type="email" autocomplete="email" required /></label>
        <label>{{ t('Ulica in hišna številka') }}<input v-model.trim="customer.address" autocomplete="street-address" required /></label>
        <label>{{ t('Poštna številka') }}<input v-model.trim="customer.postcode" autocomplete="postal-code" required /></label>
        <label>{{ t('Kraj') }}<input v-model.trim="customer.city" autocomplete="address-level2" required /></label>
        <h2>{{ t('Način plačila') }}</h2>
        <button type="submit">{{ t('Oddaj naročilo – plačilo po povzetju') }}</button>
        <button type="button" class="secondary">{{ t('Bančno nakazilo') }}</button>
        <RouterLink to="/cart">{{ t('Nazaj v košarico') }}</RouterLink>
      </form>
    </section>
    <aside class="card padded checkout-summary">
      <h2>{{ t('Povzetek naročila') }}</h2>
      <div v-for="item in cart.items" :key="item.id" class="order-line"><span>{{ item.title }} × {{ item.quantity }}</span><strong>{{ formatPrice(item.price * item.quantity) }}</strong></div>
      <hr />
      <div class="order-line"><span>{{ t('Dostava') }}</span><span>{{ t('Brezplačna') }}</span></div>
      <h2>{{ t('Skupaj:') }} {{ formatPrice(cart.total) }}</h2>
    </aside>
  </div>
</template>
<style scoped>
.checkout-grid { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 24px; align-items: start; }
.order-line { display: flex; justify-content: space-between; gap: 16px; padding: 8px 0; }
@media (max-width: 700px) { .checkout-grid { grid-template-columns: 1fr; } }
</style>
