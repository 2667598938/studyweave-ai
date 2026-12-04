import { defineStore } from 'pinia'
import { ref } from 'vue'

export type HealthState = 'loading' | 'up' | 'down'

/** Bounded wait for the readiness probe (C4-AUD-06). */
export const HEALTH_TIMEOUT_MS = 5000

/** Real Core health only: fetched from /actuator/health (proxied to Core). */
export const useHealthStore = defineStore('health', () => {
  const state = ref<HealthState>('loading')
  const detail = ref('')

  async function refresh() {
    state.value = 'loading'
    detail.value = ''
    // C4-AUD-06: bounded wait; a hung Core or proxy must resolve to 'down'
    // within HEALTH_TIMEOUT_MS instead of pending forever.
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), HEALTH_TIMEOUT_MS)
    try {
      const res = await fetch('/actuator/health/readiness', {
        cache: 'no-store',
        signal: controller.signal,
      })
      const body = await res.json().catch(() => ({}))
      if (res.ok && body.status === 'UP') {
        state.value = 'up'
        detail.value = 'readiness: UP'
      } else {
        state.value = 'down'
        detail.value = `readiness: ${body.status ?? 'HTTP ' + res.status}`
      }
    } catch (e) {
      state.value = 'down'
      if (e instanceof DOMException && e.name === 'AbortError') {
        detail.value = `超时（>${HEALTH_TIMEOUT_MS}ms）未就绪`
      } else {
        detail.value = 'Core 未响应（127.0.0.1:8080）'
      }
    } finally {
      clearTimeout(timer)
    }
  }

  return { state, detail, refresh }
})
