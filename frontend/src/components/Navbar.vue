<script setup>
import { t, locale, setLanguage } from '../i18n'
import { useAuthStore } from '../stores/auth'
import { useCartStore } from '../stores/cart'
import { useRouter } from 'vue-router'
const auth = useAuthStore()
const cart = useCartStore()
const router = useRouter()
function logout() { auth.logout(); router.push('/') }
</script>
<template>
  <header class="header">
    <nav class="nav">
      <RouterLink class="logo" to="/">{{ t('Knjižni kotiček') }}</RouterLink>
      <div class="links">
        <RouterLink to="/">{{ t('Domov') }}</RouterLink>
        <RouterLink to="/books">{{ t('Knjige') }}</RouterLink>
        <RouterLink to="/cart">{{ t('Košarica') }} ({{ cart.count }})</RouterLink>
        <template v-if="auth.user">
          <RouterLink to="/dashboard">{{ t('Moj račun') }}</RouterLink>
          <button class="secondary" @click="logout">{{ t('Odjava') }}</button>
        </template>
        <template v-else>
          <RouterLink to="/login">{{ t('Prijava') }}</RouterLink>
          <RouterLink to="/register">{{ t('Registracija') }}</RouterLink>
        </template>
      </div>
      <div class="language-switch" role="group" :aria-label="t('Jezik')">
        <button type="button" class="secondary" :aria-pressed="locale === 'sl'" @click="setLanguage('sl')">SL</button>
        <button type="button" class="secondary" :aria-pressed="locale === 'en'" @click="setLanguage('en')">EN</button>
      </div>
    </nav>
  </header>
</template>
<style scoped>
.language-switch { display: flex; gap: 6px; align-items: center; }
.language-switch button { padding: 6px 12px; }
.language-switch button[aria-pressed="true"] { background: #285d43; color: white; }
</style>

