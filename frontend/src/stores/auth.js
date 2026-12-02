import { defineStore } from 'pinia'
// DEMO: uporabnik obstaja le v pomnilniku. To ni prava avtentikacija.
// Gesel ne shranjujemo in ne preverjamo, dokler ni zaledja.
export const useAuthStore = defineStore('auth', {
  state: () => ({ user: null }),
  actions: {
    loginDemo(email, name = '') {
      this.user = { email, name: name || email.split('@')[0] }
    },
    logout() { this.user = null }
  }
})
