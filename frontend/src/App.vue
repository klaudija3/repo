<script setup>
import CartToast from './components/CartToast.vue'
import Navbar from './components/Navbar.vue'
import Footer from './components/Footer.vue'
</script>
<template>
  <Navbar />
  <main class="container"><RouterView /></main>
  <Footer />
  <CartToast />
</template>
