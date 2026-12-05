/** AUTH-A1 wire types and calls. Field names match the frozen OpenAPI candidate exactly. */
import { ApiError, request } from './http'

export interface BootstrapResponse {
  request_id: string
  csrf_token: string
  terms_version: string
  privacy_notice_version: string
  registration_mode: string
  server_time: string
}

export interface IssueResponse {
  request_id: string
  challenge_id: string
  state: string
  expires_at: string
  resend_at: string
}

export interface VerifyResponse {
  request_id: string
  next: 'CONFIRM_CREATE_OR_BIND' | 'LOGIN'
  proof_ref: string
  expires_at: string
}

export interface RegisterResponse {
  request_id: string
  account_state: 'CREATED' | 'ALREADY_CREATED'
  session_state: string
  user_id: string
  login_continuation_ref: string | null
}

export interface SessionSummary {
  session_id: string
  created_at: string
  idle_expires_at: string
  current: boolean
}

export interface LoginResponse {
  request_id: string
  state: 'SESSION_CREATED' | 'REPLACEMENT_REQUIRED'
  replacement_ref: string | null
  sessions: SessionSummary[]
}

export interface SessionInfo {
  user_id: string
  session_id: string
  absolute_expires_at: string
  idle_expires_at: string
  strength: string
  version: string
}

export interface LogoutResponse {
  request_id: string
  state: string
}

export type AuthReceiptCommand = 'issue' | 'verify' | 'register' | 'login' | 'replace' | 'logout'

export interface ReceiptResponse {
  request_id: string
  command: AuthReceiptCommand
  state: string
  result_ref: string | null
  result_code: string | null
  original_http_status: number | null
}

export interface DevMailboxDelivery {
  email: string
  challenge_id: string
  code: string
  delivered_at: string
}

export const authApi = {
  bootstrap: () => request<BootstrapResponse>('/auth/bootstrap'),

  issue: (email: string, requestKey: string) =>
    request<IssueResponse>('/auth/email/challenges', {
      method: 'POST',
      body: { email, purpose: 'IDENTITY_DISCOVERY', request_key: requestKey },
    }),

  verify: (challengeId: string, code: string, requestKey: string) =>
    request<VerifyResponse>(`/auth/email/challenges/${challengeId}/verify`, {
      method: 'POST',
      body: { code, request_key: requestKey },
    }),

  register: (proofRef: string, terms: string, privacy: string, csrf: string, requestKey: string) =>
    request<RegisterResponse>('/auth/register', {
      method: 'POST',
      csrf,
      body: {
        proof_ref: proofRef,
        terms_version: terms,
        privacy_notice_version: privacy,
        confirm_create: true,
        request_key: requestKey,
      },
    }),

  login: (proofRef: string, keepSignedIn: boolean, csrf: string, requestKey: string) =>
    request<LoginResponse>('/auth/login', {
      method: 'POST',
      csrf,
      body: { proof_ref: proofRef, keep_signed_in: keepSignedIn, request_key: requestKey },
    }),

  session: () => request<SessionInfo>('/auth/session'),

  logout: (csrf: string, requestKey: string) =>
    request<LogoutResponse>('/auth/logout', {
      method: 'POST',
      csrf,
      body: { request_key: requestKey },
    }),

  receipt: (requestKey: string, command: AuthReceiptCommand) =>
    request<ReceiptResponse>(`/auth/receipts/${requestKey}?command=${command}`),

  replace: (replacementRef: string, selectedSessionId: string, csrf: string, requestKey: string) =>
    request<{ request_id: string; state: string }>('/auth/session-replacement', {
      method: 'POST',
      csrf,
      body: {
        replacement_ref: replacementRef,
        selected_session_id: selectedSessionId,
        request_key: requestKey,
      },
    }),

  /**
   * Dev-only simulated mailbox. The endpoint does not exist unless Core was
   * started with studyweave.a1.simulated-mailbox-enabled=true, so this resolves
   * to null in any other environment instead of pretending to work.
   */
  devMailbox: async (email: string): Promise<DevMailboxDelivery[]> => {
    try {
      return await request<DevMailboxDelivery[]>(`/auth/dev/mailbox?email=${encodeURIComponent(email)}`)
    } catch (error) {
      if (error instanceof ApiError && (error.status === 404 || error.status === 403)) return []
      throw error
    }
  },
}
