// Priprava za prihodnjo povezavo z zaledjem. Trenutno se ne uporablja.
import api from './api'
export const login = data => api.post('/auth/login', data)
export const register = data => api.post('/auth/register', data)
export const logout = () => api.post('/auth/logout')
export const me = () => api.get('/auth/me')
