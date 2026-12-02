<script setup>
import { useAuthStore } from '../stores/auth'
import { useCartStore } from '../stores/cart'
const auth = useAuthStore(), cart = useCartStore()
</script>
<template>
  <h1>Moj račun</h1><p>Dobrodošli, {{ auth.user?.name }}!</p>
  <div class="grid">
    <section class="card padded"><h2>Moj profil</h2><p>{{ auth.user?.name }}</p><p>{{ auth.user?.email }}</p></section>
    <section class="card padded"><h2>Moja naročila</h2><p>Naročila še niso omogočena.</p></section>
    <section class="card padded"><h2>Moja košarica</h2><p>Število izdelkov: {{ cart.count }}</p><RouterLink to="/cart">Odpri košarico</RouterLink></section>
  </div>
</template>
