/** Typed HTTP client for the Core API.
 *
 * The Core answers snake_case JSON and uses an HttpOnly SameSite=Lax session
 * cookie, so every call goes out with credentials: 'include'. Write calls carry
 * the single-use CSRF token issued by /auth/bootstrap. Failures are normalised
 * into ApiError so views can render an exact, actionable message instead of a
 * generic "something went wrong".
 */

const TIMEOUT_MS = 15000

export interface ApiErrorShape {
  code: string
  message: string
  request_id?: string
}

export class ApiError extends Error {
  readonly code: string
  readonly status: number
  readonly requestId?: string

  constructor(status: number, code: string, message: string, requestId?: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.requestId = requestId
  }

  /** True when the caller is simply not signed in (or the session ended). */
  get unauthenticated(): boolean {
    return this.status === 401 && (this.code === 'NOT_AUTHENTICATED' || this.code === 'SESSION_EXPIRED')
  }

  /** True when the Core is reachable but this action is not allowed right now. */
  get conflict(): boolean {
    return this.status === 409
  }
}

export interface RequestOptions {
  method?: 'GET' | 'POST'
  body?: unknown
  /** CSRF token; required by every state-changing endpoint. */
  csrf?: string
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS)
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  if (options.csrf) headers['X-CSRF-Token'] = options.csrf

  try {
    const response = await fetch(path, {
      method: options.method ?? 'GET',
      headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      credentials: 'include',
      cache: 'no-store',
      signal: controller.signal,
    })
    const text = await response.text()
    let payload: unknown = null
    if (text) {
      try {
        payload = JSON.parse(text)
      } catch {
        payload = null
      }
    }
    if (!response.ok) {
      const shape = (payload && typeof payload === 'object' ? (payload as ApiErrorShape) : null)
      throw new ApiError(
        response.status,
        shape && typeof shape.code === 'string' ? shape.code : `HTTP_${response.status}`,
        shape && typeof shape.message === 'string' ? shape.message : '请求失败，请稍后重试',
        shape && shape.request_id ? shape.request_id : undefined,
      )
    }
    return payload as T
  } catch (error) {
    if (error instanceof ApiError) throw error
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new ApiError(0, 'TIMEOUT', '请求超时，请检查网络后重试')
    }
    throw new ApiError(0, 'NETWORK', '无法连接 Core 服务，请确认本地服务已启动')
  } finally {
    clearTimeout(timer)
  }
}

/** Random idempotency key; the server binds one key to one command outcome. */
export function newRequestKey(): string {
  const bytes = new Uint8Array(16)
  crypto.getRandomValues(bytes)
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('')
}

/** Human message for a code the UI does not handle explicitly. */
export function describeError(error: unknown): string {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error) return error.message
  return '未知错误'
}
