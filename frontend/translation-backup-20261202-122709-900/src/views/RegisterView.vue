<script setup>
import { t } from '../i18n'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
const name = ref(''), email = ref(''), password = ref(''), confirm = ref(''), error = ref('')
const auth = useAuthStore(), router = useRouter()
function register() {
  if (password.value !== confirm.value) { error.value = 'Gesli se ne ujemata.'; return }
  auth.loginDemo(email.value, name.value)
  password.value = ''; confirm.value = ''; router.push('/dashboard')
}
</script>
<template>
  <section class="card auth">
    <h1>{{ t('Registracija') }}</h1><p class="notice">{{ t('Testni obrazec: račun se ne shrani v bazo. Uporabi izmišljene podatke.') }}</p>
    <form @submit.prevent="register">
      <label>{{ t('Ime in priimek') }}<input v-model="name" required autocomplete="name" /></label>
      <label>{{ t('E-poštni naslov') }}<input v-model="email" type="email" required autocomplete="email" /></label>
      <label>{{ t('Geslo') }}<input v-model="password" type="password" minlength="8" required autocomplete="new-password" /></label>
      <label>{{ t('Ponovi geslo') }}<input v-model="confirm" type="password" minlength="8" required autocomplete="new-password" /></label>
      <p v-if="error" role="alert" class="error">{{ t(error) }}</p><button>{{ t('Ustvari račun') }}</button>
    </form>
    <p>{{ t('Že imaš račun?') }} <RouterLink to="/login">{{ t('Prijavi se') }}</RouterLink></p>
  </section>
</template>
