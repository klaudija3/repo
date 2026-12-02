<script setup>
import { t } from '../i18n'
import { useAuthStore } from '../stores/auth'
import { useCartStore } from '../stores/cart'
const auth = useAuthStore(), cart = useCartStore()
</script>
<template>
  <h1>{{ t('Moj račun') }}</h1><p>{{ t('Dobrodošli,') }} {{ auth.user?.name }}!</p>
  <div class="grid">
    <section class="card padded"><h2>{{ t('Moj profil') }}</h2><p>{{ auth.user?.name }}</p><p>{{ auth.user?.email }}</p></section>
    <section class="card padded"><h2>{{ t('Moja naročila') }}</h2><p>{{ t('Naročila še niso omogočena.') }}</p></section>
    <section class="card padded"><h2>{{ t('Moja košarica') }}</h2><p>{{ t('Število izdelkov:') }} {{ cart.count }}</p><RouterLink to="/cart">{{ t('Odpri košarico') }}</RouterLink></section>
  </div>
</template>
