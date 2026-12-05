import { authApi } from './auth'
import { ApiError } from './http'

const storageKey = 'sw:pending-registration'

/** A receipt lookup needs the original browser cookie and key. Persist only the key. */
export function pendingRegistrationKey(): string | null {
  try {
    const value = sessionStorage.getItem(storageKey)
    return value && /^[0-9a-f]{32}$/.test(value) ? value : null
  } catch {
    return null
  }
}

export function savePendingRegistration(key: string | null) {
  try {
    if (key === null) sessionStorage.removeItem(storageKey)
    else sessionStorage.setItem(storageKey, key)
  } catch {
    // When storage is unavailable, the mounted page still holds the key.
  }
}

export async function checkRegistrationReceipt(key: string) {
  try {
    const receipt = await authApi.receipt(key)
    if (receipt?.command === 'register') {
      if (receipt.state === 'COMMITTED') {
        if (receipt.original_http_status === 201 && receipt.result_code === 'CREATED') return 'CREATED'
        if (receipt.original_http_status === 200 && receipt.result_code === 'ALREADY_CREATED') return 'ALREADY_CREATED'
      }
      if (receipt.state === 'REJECTED') return 'REJECTED'
    }
  } catch (error) {
    if (error instanceof ApiError && error.status === 404 && error.code === 'RECEIPT_NOT_FOUND') {
      return 'UNAVAILABLE'
    }
  }
  return 'UNKNOWN'
}
