import { beforeEach, describe, expect, it, vi } from 'vitest'
import { authApi, type ReceiptResponse } from './auth'
import { ApiError } from './http'
import { checkAuthReceipt, pendingAuth, pendingDeviceAction, savePendingAuth } from './auth-receipt'

vi.mock('./auth', () => ({ authApi: { receipt: vi.fn() } }))

const key = '01010101010101010101010101010101'
const registration = { command: 'register', key } as const
const login = { command: 'login', key } as const
const issue = { command: 'issue', key } as const
const verify = { command: 'verify', key } as const
const receipt: ReceiptResponse = {
  request_id: 'request',
  command: 'register',
  state: 'COMMITTED',
  result_ref: 'user',
  result_code: 'CREATED',
  original_http_status: 201,
}

beforeEach(() => {
  sessionStorage.clear()
  vi.resetAllMocks()
})

describe('authentication receipts', () => {
  it('keeps only the original key across page state restoration', () => {
    savePendingAuth('register', key)
    expect(pendingAuth()).toEqual(registration)
    expect(Object.values(sessionStorage)).toEqual([key])
    savePendingAuth('register', null)
    expect(pendingAuth()).toBeNull()
    savePendingAuth('login', key)
    expect(pendingAuth()).toEqual(login)
    expect(Object.values(sessionStorage)).toEqual([key])
  })

  it('uses the original key and confirms only a known registration outcome', async () => {
    vi.mocked(authApi.receipt)
      .mockResolvedValueOnce(receipt)
      .mockResolvedValueOnce({ ...receipt, command: 'login' })
      .mockResolvedValueOnce({ ...receipt, original_http_status: 200 })
      .mockResolvedValueOnce({ ...receipt, original_http_status: 200, result_code: 'ALREADY_CREATED' })
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'CREATED' })
    expect(authApi.receipt).toHaveBeenCalledWith(key, 'register')
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'UNKNOWN' })
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'UNKNOWN' })
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'ALREADY_CREATED' })
  })

  it('distinguishes a missing authorized receipt from a transient network failure', async () => {
    vi.mocked(authApi.receipt)
      .mockRejectedValueOnce(new ApiError(0, 'NETWORK', 'offline'))
      .mockRejectedValueOnce(new ApiError(404, 'RECEIPT_NOT_FOUND', 'not available'))
      .mockResolvedValueOnce({ ...receipt, state: 'REJECTED', result_code: 'PROOF_INVALID', original_http_status: 401 })
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'UNKNOWN' })
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'UNAVAILABLE' })
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'REJECTED', code: 'PROOF_INVALID' })
  })

  it('distinguishes the original active session from needing fresh credentials', async () => {
    const success = { ...receipt, command: 'login', original_http_status: 200, result_code: 'SESSION_CREATED' } as const
    vi.mocked(authApi.receipt)
      .mockResolvedValueOnce({ ...success, result_ref: 'same-session' })
      .mockResolvedValueOnce({ ...success, result_ref: null })
      .mockResolvedValueOnce({ ...success, result_code: 'REPLACEMENT_REQUIRED', result_ref: null })
    expect(await checkAuthReceipt(login)).toEqual({ state: 'SESSION_CREATED', sessionId: 'same-session' })
    expect(authApi.receipt).toHaveBeenCalledWith(key, 'login')
    expect(await checkAuthReceipt(login)).toEqual({ state: 'REAUTH_REQUIRED' })
    expect(await checkAuthReceipt(login)).toEqual({ state: 'REPLACEMENT_REQUIRED' })
  })

  it('recovers an accepted challenge only from its command and 202 receipt', async () => {
    const accepted = { ...receipt, command: 'issue', state: 'ACCEPTED', original_http_status: 202,
      result_code: 'ACCEPTED', result_ref: 'original-challenge' } as const
    savePendingAuth('issue', key)
    expect(pendingAuth()).toEqual(issue)
    expect(Object.values(sessionStorage)).toEqual([key])
    vi.mocked(authApi.receipt)
      .mockResolvedValueOnce({ ...accepted, state: 'UNKNOWN' })
      .mockResolvedValueOnce({ ...accepted, result_ref: null })
      .mockResolvedValueOnce(accepted)
    expect(await checkAuthReceipt(issue)).toEqual({ state: 'UNKNOWN' })
    expect(await checkAuthReceipt(issue)).toEqual({ state: 'UNKNOWN' })
    expect(await checkAuthReceipt(issue)).toEqual({ state: 'ISSUED', challengeId: 'original-challenge' })
    expect(authApi.receipt).toHaveBeenCalledWith(key, 'issue')
  })

  it('uses verification receipts only to distinguish rejection from fresh authentication', async () => {
    const verified = { ...receipt, command: 'verify', result_code: 'LOGIN', original_http_status: 200 } as const
    vi.mocked(authApi.receipt)
      .mockResolvedValueOnce({ ...verified, state: 'REJECTED', result_code: 'INVALID_CODE', original_http_status: 401 })
      .mockResolvedValueOnce({ ...verified, result_code: 'CONFIRM_CREATE_OR_BIND' })
      .mockResolvedValueOnce(verified)
    expect(await checkAuthReceipt(verify)).toEqual({ state: 'REJECTED', code: 'INVALID_CODE' })
    expect(await checkAuthReceipt(verify)).toEqual({ state: 'REAUTH_REQUIRED' })
    expect(await checkAuthReceipt(verify)).toEqual({ state: 'REAUTH_REQUIRED' })
  })

  it('keeps device receipts separate from sign-in and confirms only their own outcomes', async () => {
    const logout = { command: 'logout', key } as const
    const replace = { command: 'replace', key } as const
    savePendingAuth('logout', key)
    expect(pendingDeviceAction()).toEqual(logout)
    expect(pendingAuth()).toBeNull()
    expect(Object.values(sessionStorage)).toEqual([key])
    vi.mocked(authApi.receipt)
      .mockResolvedValueOnce({ ...receipt, command: 'logout', original_http_status: 200, result_code: 'ALREADY_REVOKED' })
      .mockResolvedValueOnce({ ...receipt, command: 'login', original_http_status: 200, result_code: 'SESSION_CREATED' })
      .mockResolvedValueOnce({ ...receipt, command: 'replace', original_http_status: 200, result_code: 'SESSION_CREATED' })
    expect(await checkAuthReceipt(logout)).toEqual({ state: 'REVOKED' })
    expect(await checkAuthReceipt(replace)).toEqual({ state: 'UNKNOWN' })
    expect(await checkAuthReceipt(replace)).toEqual({ state: 'SESSION_CREATED', sessionId: 'user' })
  })
})
