import { authApi } from './auth'
import { ApiError } from './http'

const storageKeys = {
  login: 'sw:pending-login',
  register: 'sw:pending-registration',
  verify: 'sw:pending-verification',
  issue: 'sw:pending-challenge',
} as const
const receiptCommands = ['login', 'register', 'verify', 'issue'] as const
export type RecoverableAuthCommand = (typeof receiptCommands)[number]
export type PendingAuth = { command: RecoverableAuthCommand; key: string }

/** A receipt lookup needs the original browser cookie and key. Persist only the key. */
export function pendingAuth(): PendingAuth | null {
  try {
    for (const command of receiptCommands) {
      const key = sessionStorage.getItem(storageKeys[command])
      if (key && /^[0-9a-f]{32}$/.test(key)) return { command, key }
    }
  } catch {
    return null
  }
  return null
}

export function savePendingAuth(command: RecoverableAuthCommand, key: string | null) {
  try {
    if (key === null) sessionStorage.removeItem(storageKeys[command])
    else sessionStorage.setItem(storageKeys[command], key)
  } catch {
    // When storage is unavailable, the mounted page still holds the key.
  }
}

type AuthRecovery =
  | { state: 'SESSION_CREATED'; sessionId: string }
  | { state: 'ISSUED'; challengeId: string }
  | { state: 'REJECTED'; code: string | null }
  | { state: 'CREATED' | 'ALREADY_CREATED' | 'REAUTH_REQUIRED' | 'REPLACEMENT_REQUIRED' | 'UNAVAILABLE' | 'UNKNOWN' }

export async function checkAuthReceipt({ command, key }: PendingAuth): Promise<AuthRecovery> {
  try {
    const receipt = await authApi.receipt(key, command)
    if (receipt?.command !== command) return { state: 'UNKNOWN' }
    const { result_code: result, original_http_status: status } = receipt
    if (receipt.state === 'REJECTED') return { state: 'REJECTED', code: result }
    if (command === 'issue' && receipt.state === 'ACCEPTED'
        && status === 202 && result === 'ACCEPTED' && receipt.result_ref) {
      return { state: 'ISSUED', challengeId: receipt.result_ref }
    }
    if (receipt.state !== 'COMMITTED') return { state: 'UNKNOWN' }
    if (command === 'register') {
      if (status === 201 && result === 'CREATED') return { state: result }
      if (status === 200 && result === 'ALREADY_CREATED') return { state: result }
    } else if (command === 'verify' && status === 200 && (result === 'LOGIN' || result === 'CONFIRM_CREATE_OR_BIND')) {
      return { state: 'REAUTH_REQUIRED' }
    } else if (command === 'login' && status === 200) {
      if (result === 'REPLACEMENT_REQUIRED') return { state: result }
      if (result === 'SESSION_CREATED') {
        return receipt.result_ref
          ? { state: result, sessionId: receipt.result_ref }
          : { state: 'REAUTH_REQUIRED' }
      }
    }
  } catch (error) {
    if (error instanceof ApiError && error.status === 404 && error.code === 'RECEIPT_NOT_FOUND') {
      return { state: 'UNAVAILABLE' }
    }
  }
  return { state: 'UNKNOWN' }
}
