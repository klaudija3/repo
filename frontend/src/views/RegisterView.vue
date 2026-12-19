<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { t } from '../i18n'
import { emailError, passwordErrors, translatePasswordError } from '../services/authValidation'
import { useAuthStore } from '../stores/auth'

const form = reactive({ name: '', email: '', password: '', confirm: '' })
const errors = reactive({ name: '', email: '', password: [], confirm: '', form: '' })
const pending = ref(false)
const auth = useAuthStore()
const router = useRouter()

async function register() {
  if (pending.value) return
  errors.name = form.name ? '' : 'Vnesi ime in priimek.'
  errors.email = emailError(form.email)
  errors.password = passwordErrors(form.password)
  errors.confirm = form.password === form.confirm ? '' : 'Gesli se ne ujemata.'
  errors.form = ''
  if (errors.name || errors.email || errors.password.length || errors.confirm) return

  const [first_name, ...surname] = form.name.split(/\s+/)
  pending.value = true
  try {
    const user = await auth.register({
      email: form.email,
      password: form.password,
      private_data: { first_name, last_name: surname.join(' ') },
    })
    if (user) {
      form.password = form.confirm = ''
      await router.push('/dashboard')
    }
  } catch (error) {
    const { status, data } = error.response ?? {}
    if (status === 409) errors.email = 'Ta e-poštni naslov je že registriran.'
    else if (status === 400 && Array.isArray(data?.details)) errors.password = data.details
    else if (status === 400 && data?.error?.startsWith('Invalid email')) {
      errors.email = 'Vnesi veljaven e-poštni naslov.'
    } else errors.form = 'Registracija ni uspela. Poskusi znova.'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <section class="card auth">
    <h1>{{ t('Registracija') }}</h1>
    <form novalidate @submit.prevent="register">
      <label for="register-name">{{ t('Ime in priimek') }}</label>
      <input id="register-name" v-model.trim="form.name" required autocomplete="name"
        :aria-invalid="!!errors.name" :aria-describedby="errors.name ? 'register-name-error' : undefined" />
      <p v-if="errors.name" id="register-name-error" class="error" role="alert">{{ t(errors.name) }}</p>

      <label for="register-email">{{ t('E-poštni naslov') }}</label>
      <input id="register-email" v-model.trim="form.email" type="email" required autocomplete="email"
        :aria-invalid="!!errors.email" :aria-describedby="errors.email ? 'register-email-error' : undefined" />
      <p v-if="errors.email" id="register-email-error" class="error" role="alert">{{ t(errors.email) }}</p>

      <label for="register-password">{{ t('Geslo') }}</label>
      <input id="register-password" v-model="form.password" type="password" required autocomplete="new-password"
        :aria-invalid="!!errors.password.length" :aria-describedby="errors.password.length ? 'register-password-error' : undefined" />
      <ul v-if="errors.password.length" id="register-password-error" class="error" role="alert">
        <li v-for="message in errors.password" :key="message">{{ translatePasswordError(message) }}</li>
      </ul>

      <label for="register-confirm">{{ t('Ponovi geslo') }}</label>
      <input id="register-confirm" v-model="form.confirm" type="password" required autocomplete="new-password"
        :aria-invalid="!!errors.confirm" :aria-describedby="errors.confirm ? 'register-confirm-error' : undefined" />
      <p v-if="errors.confirm" id="register-confirm-error" class="error" role="alert">{{ t(errors.confirm) }}</p>

      <p v-if="errors.form" class="error" role="alert">{{ t(errors.form) }}</p>
      <button type="submit" :disabled="pending">{{ t('Ustvari račun') }}</button>
    </form>
    <p>{{ t('Že imaš račun?') }} <RouterLink to="/login">{{ t('Prijavi se') }}</RouterLink></p>
  </section>
</template>
