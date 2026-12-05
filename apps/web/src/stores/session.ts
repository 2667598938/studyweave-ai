import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { ApiError, newRequestKey } from '../api/http'
import { authApi, type SessionInfo, type SessionSummary } from '../api/auth'
import { needsAuthReceipt, pendingDeviceAction, savePendingAuth, type DeviceCommand } from '../api/auth-receipt'

export type SessionStatus = 'unknown' | 'authenticated' | 'anonymous'

/**
 * Session state machine.
 *
 * 'unknown'    restoring has not finished (or failed on the network) — views
 *              must not assume either way.
 * 'authenticated' / 'anonymous' resolved against the real /auth/session probe.
 *
 * The CSRF token is single-use on the server, so it is cleared after every
 * write and fetched again from /auth/bootstrap on the next one. Bootstrap also
 * carries the terms/privacy versions the registration form must echo back.
 */
export const useSessionStore = defineStore('session', () => {
  const status = ref<SessionStatus>('unknown')
  const profile = ref<SessionInfo | null>(null)
  const csrfToken = ref('')
  const termsVersion = ref('')
  const privacyNoticeVersion = ref('')
  const restoreError = ref('')
  const deviceAction = ref(pendingDeviceAction())
  const deviceWriteInFlight = ref(false)
  const replacementContext = ref<{ reference: string; sessions: SessionSummary[] } | null>(null)
  let pendingBootstrap: Promise<string> | null = null

  const authenticated = computed(() => status.value === 'authenticated')

  async function ensureCsrf(): Promise<string> {
    if (csrfToken.value) return csrfToken.value
    if (!pendingBootstrap) {
      pendingBootstrap = authApi
        .bootstrap()
        .then((boot) => {
          csrfToken.value = boot.csrf_token
          termsVersion.value = boot.terms_version
          privacyNoticeVersion.value = boot.privacy_notice_version
          return boot.csrf_token
        })
        .finally(() => {
          pendingBootstrap = null
        })
    }
    return pendingBootstrap
  }

  /** Call after a write succeeded or failed: the token is consumed either way. */
  function consumeCsrf() {
    csrfToken.value = ''
  }

  async function restore() {
    if (deviceAction.value?.command === 'logout') {
      expire()
      return
    }
    status.value = 'unknown'
    restoreError.value = ''
    try {
      profile.value = await authApi.session()
      status.value = 'authenticated'
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        status.value = 'anonymous'
        profile.value = null
        return
      }
      status.value = 'unknown'
      restoreError.value =
        error instanceof ApiError ? error.message : '会话恢复失败，请稍后重试'
    }
  }

  async function acceptSession(expectedSessionId?: string) {
    clearReplacement()
    const currentSession = await authApi.session()
    if (!currentSession?.session_id) throw new ApiError(502, 'SESSION_RESPONSE_INVALID', '无法确认当前会话')
    if (expectedSessionId && currentSession.session_id !== expectedSessionId) return false
    profile.value = currentSession
    status.value = 'authenticated'
    return true
  }

  function saveDeviceAction(command: DeviceCommand, key: string | null) {
    deviceAction.value = key ? { command, key } : null
    savePendingAuth(command, key)
  }

  async function signOut(): Promise<boolean> {
    if (deviceWriteInFlight.value || deviceAction.value) return false
    deviceWriteInFlight.value = true
    try {
      const csrf = await ensureCsrf()
      const key = newRequestKey()
      saveDeviceAction('logout', key)
      expire()
      try {
        const result = await authApi.logout(csrf, key)
        if (result?.state !== 'REVOKED' && result?.state !== 'ALREADY_REVOKED') return false
      } catch (error) {
        if (needsAuthReceipt(error)) return false
        saveDeviceAction('logout', null)
        await restore()
        throw error
      }
      saveDeviceAction('logout', null)
      return true
    } finally {
      consumeCsrf()
      deviceWriteInFlight.value = false
    }
  }

  /** The server rejected the session mid-flight: drop local state truthfully. */
  function expire() {
    status.value = 'anonymous'
    profile.value = null
    csrfToken.value = ''
    clearReplacement()
  }

  function beginReplacement(reference: string, sessions: SessionSummary[]) {
    clearReplacement()
    replacementContext.value = { reference, sessions }
  }

  function clearReplacement() {
    replacementContext.value = null
    try {
      sessionStorage.removeItem('sw:replacement')
    } catch {
      // The pre-upgrade storage slot is optional.
    }
  }

  return {
    status,
    profile,
    csrfToken,
    termsVersion,
    privacyNoticeVersion,
    restoreError,
    deviceAction,
    deviceWriteInFlight,
    authenticated,
    replacementContext,
    beginReplacement,
    clearReplacement,
    ensureCsrf,
    consumeCsrf,
    restore,
    acceptSession,
    signOut,
    saveDeviceAction,
    expire,
  }
})
