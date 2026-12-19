import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import router from '../router'
import { authService } from '../services/authService'
import { useAuthStore } from './auth'

vi.mock('../services/authService', () => ({
  authService: {
    login: vi.fn(), register: vi.fn(), refresh: vi.fn(), logout: vi.fn(), me: vi.fn(),
  },
}))

const credentials = { email: 'reader@example.com', password: 'Example!123' }
const tokens = { access_token: 'access-token', refresh_token: 'refresh-token' }
const profile = {
  id: 'reader-1',
  email: credentials.email,
  is_active: true,
  private_data: { first_name: 'Ana', last_name: 'Novak' },
}
const storageKey = 'bookshop-refresh-token'
const unauthorized = { response: { status: 401 } }

beforeEach(() => {
  const storage = new Map()
  vi.stubGlobal('localStorage', {
    getItem: key => storage.get(key) ?? null,
    setItem: (key, value) => storage.set(key, value),
    removeItem: key => storage.delete(key),
  })
  setActivePinia(createPinia())
  vi.resetAllMocks()
  authService.login.mockResolvedValue(tokens)
  authService.register.mockResolvedValue(tokens)
  authService.me.mockResolvedValue(profile)
  authService.logout.mockResolvedValue(undefined)
  authService.refresh.mockResolvedValue({ access_token: 'renewed-token' })
})
afterEach(() => vi.unstubAllGlobals())

describe('authentication', () => {
  it('logs in, loads the current user and persists the refresh token', async () => {
    const auth = useAuthStore()
    await auth.login(credentials)
    expect(authService.login).toHaveBeenCalledWith(credentials)
    expect(authService.me).toHaveBeenCalledWith(tokens.access_token)
    expect(auth.user).toMatchObject({ email: credentials.email, name: 'Ana Novak' })
    expect(auth.accessToken).toBe(tokens.access_token)
    expect(localStorage.getItem(storageKey)).toBe(tokens.refresh_token)
  })

  it('does not create a session when credentials are rejected', async () => {
    authService.login.mockRejectedValueOnce(unauthorized)
    const auth = useAuthStore()
    await expect(auth.login(credentials)).rejects.toEqual(unauthorized)
    expect(auth.user).toBeNull()
    expect(localStorage.getItem(storageKey)).toBeNull()
    expect(authService.me).not.toHaveBeenCalled()
  })

  it('registers private data and opens a session', async () => {
    const auth = useAuthStore()
    const registration = { ...credentials, private_data: profile.private_data }
    await auth.register(registration)
    expect(authService.register).toHaveBeenCalledWith(registration)
    expect(auth.user.id).toBe(profile.id)
  })

  it('refreshes after a protected request returns 401 and retries once', async () => {
    authService.me.mockRejectedValueOnce(unauthorized)
    const auth = useAuthStore()
    await auth.login(credentials)
    expect(authService.refresh).toHaveBeenCalledExactlyOnceWith(tokens.refresh_token)
    expect(authService.me).toHaveBeenLastCalledWith('renewed-token')
    expect(auth.accessToken).toBe('renewed-token')
  })

  it('clears the session after a rejected refresh', async () => {
    localStorage.setItem(storageKey, tokens.refresh_token)
    authService.refresh.mockRejectedValueOnce(unauthorized)
    const auth = useAuthStore()
    await expect(auth.restoreSession()).resolves.toBeNull()
    expect(auth.refreshToken).toBeNull()
    expect(localStorage.getItem(storageKey)).toBeNull()
  })

  it('calls logout and clears local state even when the network fails', async () => {
    authService.logout.mockRejectedValueOnce(new Error('Network Error'))
    const auth = useAuthStore()
    await auth.login(credentials)
    await expect(auth.logout()).rejects.toThrow('Network Error')
    expect(authService.logout).toHaveBeenCalledWith(tokens.access_token)
    expect(auth.user).toBeNull()
    expect(auth.accessToken).toBeNull()
    expect(auth.refreshToken).toBeNull()
    expect(localStorage.getItem(storageKey)).toBeNull()
  })

  it('allows the dashboard with a restored session and redirects after logout', async () => {
    localStorage.setItem(storageKey, tokens.refresh_token)
    await router.replace('/dashboard')
    expect(router.currentRoute.value.path).toBe('/dashboard')
    expect(authService.refresh).toHaveBeenCalledWith(tokens.refresh_token)

    await useAuthStore().logout()
    expect(authService.logout).toHaveBeenCalledWith('renewed-token')
    await router.replace('/books')
    await router.replace('/dashboard')
    expect(router.currentRoute.value.path).toBe('/login')
  })
})
