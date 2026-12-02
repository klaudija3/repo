<script setup>
import { t } from '../i18n'
import { useCartStore } from '../stores/cart'
import { formatPrice } from '../services/bookService'
const cart = useCartStore()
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
    <section class="card padded summary"><h2>{{ t('Skupaj:') }} {{ formatPrice(cart.total) }}</h2><button class="secondary" @click="cart.clear()">{{ t('Izprazni košarico') }}</button><div class="cart-actions"><RouterLink to="/books">{{ t('Nadaljuj nakupovanje') }}</RouterLink><RouterLink class="button" to="/checkout">{{ t('Nadaljuj na naročilo →') }}</RouterLink></div></section>
  </template>
</template>
<style scoped>
.cart-actions { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin-top: 20px; }
</style>
