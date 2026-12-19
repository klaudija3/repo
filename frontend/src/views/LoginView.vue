<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { t } from '../i18n'
import { emailError } from '../services/authValidation'
import { useAuthStore } from '../stores/auth'

const email = ref('')
const password = ref('')
const errors = reactive({ email: '', password: '', form: '' })
const pending = ref(false)
const auth = useAuthStore()
const router = useRouter()

async function login() {
  if (pending.value) return
  errors.email = emailError(email.value)
  errors.password = password.value ? '' : 'Vnesi geslo.'
  errors.form = ''
  if (errors.email || errors.password) return

  pending.value = true
  try {
    if (await auth.login({ email: email.value, password: password.value })) {
      password.value = ''
      await router.push('/dashboard')
    }
  } catch (error) {
    const status = error.response?.status
    if (status === 401) errors.password = 'E-poštni naslov ali geslo je napačno.'
    else if (status === 429) errors.form = 'Preveč poskusov. Poskusi znova pozneje.'
    else errors.form = 'Prijava ni uspela. Poskusi znova.'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <section class="card auth">
    <h1>{{ t('Prijava') }}</h1>
    <form novalidate @submit.prevent="login">
      <label for="login-email">{{ t('E-poštni naslov') }}</label>
      <input id="login-email" v-model.trim="email" type="email" required autocomplete="email"
        :aria-invalid="!!errors.email" :aria-describedby="errors.email ? 'login-email-error' : undefined" />
      <p v-if="errors.email" id="login-email-error" class="error" role="alert">{{ t(errors.email) }}</p>
      <label for="login-password">{{ t('Geslo') }}</label>
      <input id="login-password" v-model="password" type="password" required autocomplete="current-password"
        :aria-invalid="!!errors.password" :aria-describedby="errors.password ? 'login-password-error' : undefined" />
      <p v-if="errors.password" id="login-password-error" class="error" role="alert">{{ t(errors.password) }}</p>
      <p v-if="errors.form" class="error" role="alert">{{ t(errors.form) }}</p>
      <button type="submit" :disabled="pending">{{ t('Prijavi se') }}</button>
    </form>
    <p>{{ t('Še nimaš računa?') }} <RouterLink to="/register">{{ t('Registriraj se') }}</RouterLink></p>
  </section>
</template>
