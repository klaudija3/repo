import { t } from '../i18n'

export function emailError(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? '' : 'Vnesi veljaven e-poštni naslov.'
}

export function passwordErrors(password) {
  return [
    ...([...password].length < 10 ? ['Geslo mora imeti vsaj 10 znakov.'] : []),
    ...(!/[A-Z]/.test(password) ? ['Geslo mora vsebovati veliko črko.'] : []),
    ...(!/[0-9]/.test(password) ? ['Geslo mora vsebovati številko.'] : []),
    ...(!/[!@#$%^&*(),.?":{}|<>]/.test(password) ? ['Geslo mora vsebovati poseben znak.'] : []),
  ]
}

export function translatePasswordError(message) {
  const minimum = /^Password must be at least (\d+) characters$/.exec(message)
  if (minimum) return t('Geslo mora imeti vsaj {count} znakov.', { count: minimum[1] })
  const messages = {
    'Password must contain uppercase letters': 'Geslo mora vsebovati veliko črko.',
    'Password must contain numbers': 'Geslo mora vsebovati številko.',
    'Password must contain special characters': 'Geslo mora vsebovati poseben znak.',
  }
  return t(messages[message] || message)
}
