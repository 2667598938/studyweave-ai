import { defineStore } from 'pinia'
import { ref } from 'vue'

export type HealthState = 'loading' | 'up' | 'down'

/** Real Core health only: fetched from /actuator/health (proxied to Core). */
export const useHealthStore = defineStore('health', () => {
  const state = ref<HealthState>('loading')
  const detail = ref('')

  async function refresh() {
    state.value = 'loading'
    detail.value = ''
    try {
      const res = await fetch('/actuator/health/readiness', { cache: 'no-store' })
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
      detail.value = 'Core 未响应（127.0.0.1:8080）'
    }
  }

  return { state, detail, refresh }
})
