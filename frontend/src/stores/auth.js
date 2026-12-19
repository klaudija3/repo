import { defineStore } from 'pinia'
import { ref } from 'vue'
import { authService } from '../services/authService'

const storageKey = 'bookshop-refresh-token'

function readRefreshToken() {
  try {
    return globalThis.localStorage?.getItem(storageKey) ?? null
  } catch {
    return null
  }
}

function persistRefreshToken(token) {
  try {
    if (token) globalThis.localStorage?.setItem(storageKey, token)
    else globalThis.localStorage?.removeItem(storageKey)
  } catch {
    // The session still works in memory when browser storage is unavailable.
  }
}

const needsRefresh = error => [401, 422].includes(error.response?.status)

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const accessToken = ref(null)
  const refreshToken = ref(readRefreshToken())
  let session = 0
  let pendingRefresh
  let pendingRestore

  function clearSession() {
    session++
    pendingRefresh = pendingRestore = undefined
    user.value = accessToken.value = refreshToken.value = null
    persistRefreshToken(null)
  }

  async function refreshAccess() {
    if (!pendingRefresh && refreshToken.value) {
      const current = session
      pendingRefresh = authService.refresh(refreshToken.value)
        .then(({ access_token }) => {
          if (current !== session) return null
          return (accessToken.value = access_token)
        })
        .finally(() => {
          if (current === session) pendingRefresh = undefined
        })
    }
    return pendingRefresh
  }

  async function fetchMe() {
    if (!refreshToken.value) return null
    const current = session
    let profile
    try {
      const token = accessToken.value || await refreshAccess()
      if (!token || current !== session) return null
      try {
        profile = await authService.me(token)
      } catch (error) {
        if (!needsRefresh(error)) throw error
        if (current !== session) return null
        const renewed = accessToken.value !== token ? accessToken.value : await refreshAccess()
        if (!renewed || current !== session) return null
        profile = await authService.me(renewed)
      }
    } catch (error) {
      if (current === session && [401, 403, 404, 422].includes(error.response?.status)) clearSession()
      throw error
    }

    if (current !== session) return null
    if (profile.is_active === false) {
      clearSession()
      return null
    }
    const name = [profile.private_data?.first_name, profile.private_data?.last_name]
      .filter(Boolean).join(' ')
    user.value = { ...profile, name: name || profile.email }
    return user.value
  }

  async function startSession(request, credentials) {
    clearSession()
    const current = session
    const { access_token, refresh_token } = await request(credentials)
    if (current !== session) return null
    accessToken.value = access_token
    refreshToken.value = refresh_token

    try {
      const profile = await fetchMe()
      if (current === session) persistRefreshToken(refreshToken.value)
      return profile
    } catch (error) {
      if (current === session) clearSession()
      throw error
    }
  }

  function restoreSession() {
    if (user.value || !refreshToken.value) return Promise.resolve(user.value)
    if (!pendingRestore) {
      const current = session
      pendingRestore = fetchMe().catch(() => null).finally(() => {
        if (current === session) pendingRestore = undefined
      })
    }
    return pendingRestore
  }

  async function logout() {
    const token = accessToken.value
    const refresh = refreshToken.value
    clearSession()
    if (!refresh && !token) return

    try {
      if (!token) {
        const { access_token } = await authService.refresh(refresh)
        await authService.logout(access_token)
        return
      }
      await authService.logout(token)
    } catch (error) {
      if (!token || !refresh || !needsRefresh(error)) throw error
      const { access_token } = await authService.refresh(refresh)
      await authService.logout(access_token)
    }
  }

  return {
    user, accessToken, refreshToken, fetchMe, restoreSession, logout,
    login: credentials => startSession(authService.login, credentials),
    register: credentials => startSession(authService.register, credentials),
  }
})
