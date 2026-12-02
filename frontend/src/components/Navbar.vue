<script setup>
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
      <RouterLink class="logo" to="/">Knjižni kotiček</RouterLink>
      <div class="links">
        <RouterLink to="/">Domov</RouterLink>
        <RouterLink to="/books">Knjige</RouterLink>
        <RouterLink to="/cart">Košarica ({{ cart.count }})</RouterLink>
        <template v-if="auth.user">
          <RouterLink to="/dashboard">Moj račun</RouterLink>
          <button class="secondary" @click="logout">Odjava</button>
        </template>
        <template v-else>
          <RouterLink to="/login">Prijava</RouterLink>
          <RouterLink to="/register">Registracija</RouterLink>
        </template>
      </div>
    </nav>
  </header>
</template>
