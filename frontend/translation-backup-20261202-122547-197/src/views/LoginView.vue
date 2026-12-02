<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
const email = ref('')
const password = ref('')
const auth = useAuthStore()
const router = useRouter()
function login() { auth.loginDemo(email.value); password.value = ''; router.push('/dashboard') }
</script>
<template>
  <section class="card auth">
    <h1>Prijava</h1><p class="notice">Testna prijava: uporabi izmišljene podatke. Geslo se ne preverja.</p>
    <form @submit.prevent="login">
      <label>E-poštni naslov<input v-model="email" type="email" required autocomplete="email" /></label>
      <label>Geslo<input v-model="password" type="password" required autocomplete="current-password" /></label>
      <button>Prijavi se</button>
    </form>
    <p>Še nimaš računa? <RouterLink to="/register">Registriraj se</RouterLink></p>
  </section>
</template>
