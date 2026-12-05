import { defineStore } from 'pinia'
import { computed, ref, watch } from 'vue'
import { ApiError } from '../api/http'
import { newRequestKey } from '../api/http'
import { planApi, type Goal, type GoalInput, type Overview, type Task, type TaskInput } from '../api/plan'
import { capacityApi, type CapacityWeekInput, type CapacityWeekResult } from '../api/capacity'
import { useSessionStore } from './session'

export type LoadState = 'idle' | 'loading' | 'error' | 'empty' | 'ready'

/**
 * PLAN store.
 *
 * R8-12: every read/write is tagged with the account generation that started
 * it. If the user signs out or switches account while a request is in flight,
 * the stale response must not overwrite the new identity's state (and a stale
 * write must not consume the new account's timer evidence).
 */
export const usePlanStore = defineStore('plan', () => {
  const session = useSessionStore()
  const overview = ref<Overview | null>(null)
  const loadState = ref<LoadState>('idle')
  const errorMessage = ref('')
  /** Action in flight, e.g. 'createGoal' — buttons use it to disable themselves. */
  const pendingAction = ref('')
  const actionError = ref('')
  /** Identity generation; bumped whenever the confirmed account changes. */
  let generation = 0
  let loadedUserId = ''
  let overviewRequest = 0

  const hasContent = computed(
    () => !!overview.value && (overview.value.goals.length > 0 || overview.value.stats.total_tasks > 0),
  )

  function currentUserId(): string {
    return session.profile?.user_id ?? ''
  }

  /** Suggestion for the timezone form. The account saves it only after an explicit action. */
  function deviceTimezone(): string | undefined {
    try {
      const zone = Intl.DateTimeFormat().resolvedOptions().timeZone
      return zone || undefined
    } catch {
      return undefined
    }
  }

  function identityMatches(gen: number, userId: string): boolean {
    return gen === generation && userId === currentUserId() && userId !== ''
  }

  async function refresh() {
    if (!session.authenticated) return
    const gen = generation
    const userId = currentUserId()
    const request = ++overviewRequest
    loadState.value = 'loading'
    errorMessage.value = ''
    try {
      const next = await planApi.overview()
      if (!identityMatches(gen, userId) || request !== overviewRequest) return
      overview.value = next
      loadState.value = hasContent.value ? 'ready' : 'empty'
    } catch (error) {
      if (!identityMatches(gen, userId) || request !== overviewRequest) return
      if (error instanceof ApiError && error.unauthenticated) {
        session.expire()
        return
      }
      loadState.value = 'error'
      errorMessage.value = error instanceof ApiError ? error.message : '学习计划加载失败'
    }
  }

  async function run<T>(name: string, action: (csrf: string) => Promise<T>): Promise<T | null> {
    actionError.value = ''
    pendingAction.value = name
    const gen = generation
    const userId = currentUserId()
    try {
      const csrf = await session.ensureCsrf()
      let result: T
      try {
        result = await action(csrf)
      } finally {
        session.consumeCsrf()
      }
      if (!identityMatches(gen, userId)) return null
      await refresh()
      return result
    } catch (error) {
      if (!identityMatches(gen, userId)) return null
      if (error instanceof ApiError && error.unauthenticated) {
        session.expire()
        return null
      }
      actionError.value = error instanceof ApiError ? error.message : '操作失败，请重试'
      return null
    } finally {
      if (gen === generation) pendingAction.value = ''
    }
  }

  const createGoal = (input: GoalInput) => run<Goal>('createGoal', (csrf) => planApi.createGoal(input, csrf))
  const setReportingTimezone = (timezone: string) =>
    run('setReportingTimezone', (csrf) => planApi.setReportingTimezone(timezone, csrf))
  const createTask = (goalId: string, input: TaskInput) =>
    run<Task>('createTask', (csrf) => planApi.createTask(goalId, input, csrf))

  /**
   * PLAN-03 read-only capacity preview. Uses a CSRF token because it is a POST
   * but does not persist anything or refresh the plan.
   */
  async function previewCapacity(input: CapacityWeekInput): Promise<CapacityWeekResult | null> {
    actionError.value = ''
    pendingAction.value = 'capacityPreview'
    const gen = generation
    const userId = currentUserId()
    try {
      const csrf = await session.ensureCsrf()
      let result: CapacityWeekResult
      try {
        result = await capacityApi.preview(input, csrf)
      } finally {
        session.consumeCsrf()
      }
      if (!identityMatches(gen, userId)) return null
      return result
    } catch (error) {
      if (!identityMatches(gen, userId)) return null
      if (error instanceof ApiError && error.unauthenticated) {
        session.expire()
        return null
      }
      actionError.value = error instanceof ApiError ? error.message : '容量测算失败，请检查输入'
      return null
    } finally {
      if (gen === generation) pendingAction.value = ''
    }
  }

  /**
   * Complete a task.
   *
   * `requestKey` is supplied by the caller and MUST stay the same across
   * retries of the same logical submission (R8-03); it is persisted with the
   * pending operation by PlanView. Returns the task on success/replay, null on
   * failure — the caller keeps the evidence and the pending key either way.
   */
  async function completeTask(
    taskId: string,
    evidence: { spentSeconds: number; source: 'TIMER' | 'MANUAL'; segmentId?: string },
    requestKey: string,
  ): Promise<Task | null> {
    actionError.value = ''
    pendingAction.value = 'completeTask'
    const gen = generation
    const userId = currentUserId()
    try {
      const csrf = await session.ensureCsrf()
      let result: Task
      try {
        result = await planApi.completeTask(taskId, evidence, requestKey, csrf)
      } finally {
        session.consumeCsrf()
      }
      if (!identityMatches(gen, userId)) return null
      await refresh()
      return result
    } catch (error) {
      if (!identityMatches(gen, userId)) return null
      if (error instanceof ApiError && error.unauthenticated) {
        session.expire()
        return null
      }
      actionError.value = error instanceof ApiError ? error.message : '操作失败，请重试'
      return null
    } finally {
      if (gen === generation) pendingAction.value = ''
    }
  }

  /** Clear all private plan state for the current identity generation. */
  function reset() {
    generation += 1
    loadedUserId = ''
    overview.value = null
    loadState.value = 'idle'
    errorMessage.value = ''
    actionError.value = ''
    pendingAction.value = ''
  }

  // R8-12: a confirmed account change (including a DIRECT profile swap while
  // status stays authenticated) invalidates in-flight requests and state.
  watch(
    () => session.profile?.user_id ?? '',
    (userId, previous) => {
      if (userId === previous) return
      if (userId !== loadedUserId || previous !== '') {
        generation += 1
        overview.value = null
        loadState.value = 'idle'
        errorMessage.value = ''
        actionError.value = ''
        pendingAction.value = ''
      }
      loadedUserId = userId
    },
    { immediate: true },
  )

  return {
    overview,
    loadState,
    errorMessage,
    pendingAction,
    actionError,
    hasContent,
    refresh,
    deviceTimezone,
    setReportingTimezone,
    createGoal,
    createTask,
    previewCapacity,
    completeTask,
    reset,
  }
})

/** Re-exported for callers that persist a pending completion operation. */
export { newRequestKey }
