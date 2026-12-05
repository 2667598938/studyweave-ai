import { beforeEach, describe, expect, it, vi } from 'vitest'
import { authApi, type ReceiptResponse } from './auth'
import { ApiError } from './http'
import { checkRegistrationReceipt, pendingRegistrationKey, savePendingRegistration } from './registration-receipt'

vi.mock('./auth', () => ({ authApi: { receipt: vi.fn() } }))

const key = '01010101010101010101010101010101'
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

describe('registration receipts', () => {
  it('keeps only the original key across page state restoration', () => {
    savePendingRegistration(key)
    expect(pendingRegistrationKey()).toBe(key)
    expect(Object.values(sessionStorage)).toEqual([key])
    savePendingRegistration(null)
    expect(pendingRegistrationKey()).toBeNull()
  })

  it('uses the original key and confirms only a known registration outcome', async () => {
    vi.mocked(authApi.receipt)
      .mockResolvedValueOnce(receipt)
      .mockResolvedValueOnce({ ...receipt, command: 'login' })
      .mockResolvedValueOnce({ ...receipt, original_http_status: 200 })
      .mockResolvedValueOnce({ ...receipt, original_http_status: 200, result_code: 'ALREADY_CREATED' })
    expect(await checkRegistrationReceipt(key)).toBe('CREATED')
    expect(authApi.receipt).toHaveBeenCalledWith(key)
    expect(await checkRegistrationReceipt(key)).toBe('UNKNOWN')
    expect(await checkRegistrationReceipt(key)).toBe('UNKNOWN')
    expect(await checkRegistrationReceipt(key)).toBe('ALREADY_CREATED')
  })

  it('distinguishes a missing authorized receipt from a transient network failure', async () => {
    vi.mocked(authApi.receipt)
      .mockRejectedValueOnce(new ApiError(0, 'NETWORK', 'offline'))
      .mockRejectedValueOnce(new ApiError(404, 'RECEIPT_NOT_FOUND', 'not available'))
      .mockResolvedValueOnce({ ...receipt, state: 'REJECTED', result_code: 'PROOF_INVALID', original_http_status: 401 })
    expect(await checkRegistrationReceipt(key)).toBe('UNKNOWN')
    expect(await checkRegistrationReceipt(key)).toBe('UNAVAILABLE')
    expect(await checkRegistrationReceipt(key)).toBe('REJECTED')
  })
})
