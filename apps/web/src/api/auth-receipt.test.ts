import { beforeEach, describe, expect, it, vi } from 'vitest'
import { authApi, type ReceiptResponse } from './auth'
import { ApiError } from './http'
import { checkAuthReceipt, pendingAuth, savePendingAuth } from './auth-receipt'

vi.mock('./auth', () => ({ authApi: { receipt: vi.fn() } }))

const key = '01010101010101010101010101010101'
const registration = { command: 'register', key } as const
const login = { command: 'login', key } as const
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
    expect(await checkAuthReceipt(registration)).toEqual({ state: 'REJECTED' })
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
})
