import api from './api'

const baseURL = (import.meta.env.VITE_API_URL || '/api').replace(/\/api\/?$/, '') || '/'
const bearer = token => ({ baseURL, headers: { Authorization: `Bearer ${token}` } })

export const authService = {
  async register(credentials) {
    const { data } = await api.post('/auth/register', credentials, { baseURL })
    return data
  },
  async login(credentials) {
    const { data } = await api.post('/auth/login', credentials, { baseURL })
    return data
  },
  async refresh(token) {
    const { data } = await api.post('/auth/refresh', null, bearer(token))
    return data
  },
  async logout(token) {
    await api.post('/auth/logout', null, bearer(token))
  },
  async me(token) {
    const { data } = await api.get('/auth/me', bearer(token))
    return data
  },
}
