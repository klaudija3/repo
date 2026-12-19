import { enableAutoUnmount, flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, expect, it, vi } from 'vitest'
import { authService } from '../services/authService'
import LoginView from './LoginView.vue'
import RegisterView from './RegisterView.vue'

vi.mock('vue-router', () => ({ useRouter: () => ({ push: vi.fn() }) }))
vi.mock('../services/authService', () => ({
  authService: { login: vi.fn(), register: vi.fn() },
}))
enableAutoUnmount(afterEach)

function mountForm(component) {
  return mount(component, {
    global: { plugins: [createPinia()], stubs: { RouterLink: RouterLinkStub } },
  })
}

it('shows invalid email and password rules before sending registration', async () => {
  const view = mountForm(RegisterView)
  await view.get('#register-email').setValue('invalid')
  await view.get('#register-password').setValue('abc')
  await view.get('form').trigger('submit')

  expect(view.get('#register-email-error').text()).toContain('veljaven e-poštni naslov')
  expect(view.findAll('#register-password-error li')).toHaveLength(4)
  expect(view.get('#register-confirm-error').text()).toContain('se ne ujemata')
  expect(authService.register).not.toHaveBeenCalled()
})

it('shows the duplicate email error beside the registration email field', async () => {
  authService.register.mockRejectedValueOnce({ response: { status: 409 } })
  const view = mountForm(RegisterView)
  await view.get('#register-name').setValue('Ana Novak')
  await view.get('#register-email').setValue('reader@example.com')
  await view.get('#register-password').setValue('Example!123')
  await view.get('#register-confirm').setValue('Example!123')
  await view.get('form').trigger('submit')
  await flushPromises()

  expect(view.get('#register-email-error').text()).toContain('že registriran')
  expect(view.get('#register-email').attributes('aria-describedby')).toBe('register-email-error')
})

it('shows a clear error for rejected login credentials', async () => {
  authService.login.mockRejectedValueOnce({ response: { status: 401 } })
  const view = mountForm(LoginView)
  await view.get('#login-email').setValue('reader@example.com')
  await view.get('#login-password').setValue('Wrong!12345')
  await view.get('form').trigger('submit')
  await flushPromises()

  expect(view.get('#login-password-error').text()).toContain('geslo je napačno')
})
