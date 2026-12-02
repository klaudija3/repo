$ErrorActionPreference = 'Stop'
if (!(Test-Path 'src/App.vue') -or !(Test-Path 'src/stores/cart.js')) {
    throw 'Skripto zazeni v mapi frontend.'
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
$appPath = (Resolve-Path 'src/App.vue').Path
$app = [System.IO.File]::ReadAllText($appPath)
if ($app.Contains('<CartToast')) {
    Write-Host 'Toast je ze dodan.'
    exit
}
if (!$app.Contains('<script setup>') -or !$app.Contains('<Footer />')) {
    throw 'App.vue ima drugacno strukturo. Datoteke niso bile spremenjene.'
}
$toast = @'
<script setup>
import { ref, onUnmounted } from 'vue'
import { useCartStore } from '../stores/cart'

const cart = useCartStore()
const message = ref('')
let timer

function close() {
  clearTimeout(timer)
  message.value = ''
}

const unsubscribe = cart.$onAction(({ name, args, after }) => {
  if (name !== 'add') return
  after(() => {
    clearTimeout(timer)
    message.value = `Knjiga »${args[0].title}« je dodana v košarico.`
    timer = setTimeout(close, 3000)
  })
})

onUnmounted(() => {
  unsubscribe()
  clearTimeout(timer)
})
</script>

<template>
  <Teleport to="body">
    <div class="cart-toast-region" role="status" aria-live="polite">
      <Transition name="cart-toast">
        <div v-if="message" class="cart-toast">
          <span class="cart-toast-check" aria-hidden="true">✓</span>
          <div>
            <strong>Dodano v košarico!</strong>
            <div>{{ message }}</div>
          </div>
          <button type="button" class="cart-toast-close" aria-label="Zapri obvestilo" @click="close">×</button>
        </div>
      </Transition>
    </div>
  </Teleport>
</template>

<style scoped>
.cart-toast-region { position: fixed; right: 24px; bottom: 24px; z-index: 9999; max-width: calc(100vw - 48px); }
.cart-toast { display: flex; align-items: center; gap: 12px; padding: 16px; border-radius: 10px; background: #285d43; color: white; box-shadow: 0 6px 24px #0003; }
.cart-toast strong { display: block; margin-bottom: 4px; }
.cart-toast-check { font-size: 24px; }
.cart-toast .cart-toast-close { background: transparent; color: white; border: 0; padding: 4px 8px; font-size: 22px; cursor: pointer; }
.cart-toast-enter-active, .cart-toast-leave-active { transition: opacity .2s, transform .2s; }
.cart-toast-enter-from, .cart-toast-leave-to { opacity: 0; transform: translateY(12px); }
@media (prefers-reduced-motion: reduce) { .cart-toast-enter-active, .cart-toast-leave-active { transition: none; } }
</style>
'@
$componentPath = Join-Path (Get-Location).Path 'src/components/CartToast.vue'
[System.IO.File]::WriteAllText($componentPath, $toast, $utf8)
$app = $app.Replace('<script setup>', "<script setup>`r`nimport CartToast from './components/CartToast.vue'")
$app = $app.Replace('<Footer />', "<Footer />`r`n  <CartToast />")
[System.IO.File]::WriteAllText($appPath, $app, $utf8)
Write-Host 'Toast je uspesno dodan.' -ForegroundColor Green
