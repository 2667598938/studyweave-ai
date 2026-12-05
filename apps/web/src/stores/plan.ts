import { defineStore } from 'pinia'
import { computed, ref, watch } from 'vue'
import { ApiError } from '../api/http'
import { newRequestKey } from '../api/http'
import { planApi, type Goal, type GoalInput, type Overview, type Task, type TaskCompletionEvidence, type TaskInput } from '../api/plan'
import { capacityApi, type CapacityWeekInput, type CapacityWeekResult } from '../api/capacity'
import { useSessionStore } from './session'
import { useFocusStore } from './focus'

export type LoadState = 'idle' | 'loading' | 'error' | 'empty' | 'ready'

interface PendingCompletion extends TaskCompletionEvidence {
  taskId: string
  requestKey: string
}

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
  const focus = useFocusStore()
  const overview = ref<Overview | null>(null)
  const loadState = ref<LoadState>('idle')
  const errorMessage = ref('')
  /** Action in flight, e.g. 'createGoal' — buttons use it to disable themselves. */
  const pendingAction = ref('')
  const actionError = ref('')
  const pendingCompletion = ref<PendingCompletion | null>(null)
  const completionBusy = ref(false)
  const completionNotice = ref('')
  const canRetryCompletion = ref(false)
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

  function completionStorageKey(userId: string): string {
    return `studyweave.plan.pendingComplete.${userId}`
  }

  function persistCompletion(userId: string, pending: PendingCompletion | null) {
    try {
      const key = completionStorageKey(userId)
      if (pending) sessionStorage.setItem(key, JSON.stringify(pending))
      else sessionStorage.removeItem(key)
    } catch {
      // The active store keeps the immutable operation when storage is unavailable.
    }
  }

  function storedCompletion(userId: string): PendingCompletion | null {
    try {
      const raw = sessionStorage.getItem(completionStorageKey(userId))
      if (!raw) return null
      const pending = JSON.parse(raw) as PendingCompletion | null
      if (!pending || typeof pending.taskId !== 'string' || !/^[0-7][0-9A-HJKMNP-TV-Z]{25}$/.test(pending.taskId)
        || typeof pending.requestKey !== 'string' || pending.requestKey.length < 16 || pending.requestKey.length > 128
        || !Number.isInteger(pending.spentSeconds) || pending.spentSeconds < 0 || pending.spentSeconds > 86400) return null
      if (pending.source === 'TIMER' && pending.spentSeconds > 0
        && typeof pending.segmentId === 'string' && /^[0-9a-fA-F-]{8,36}$/.test(pending.segmentId)) return pending
      if (pending.source === 'MANUAL' && (pending.segmentId == null || pending.segmentId === '')) return pending
      return null
    } catch {
      return null
    }
  }

  function finishCompletion(userId: string, pending: PendingCompletion, task: Task | null, rejection?: string | null) {
    if ((!task && !rejection)
      || (task && (task.task_id !== pending.taskId || task.state !== 'DONE' || task.spent_seconds !== pending.spentSeconds))) {
      completionNotice.value = '回执与原提交不一致，已保留待确认记录。'
      return
    }
    if (pending.segmentId) {
      if (task) focus.consumeEvidence(pending.segmentId)
      focus.unlockEvidence(pending.segmentId)
    }
    persistCompletion(userId, null)
    pendingCompletion.value = null
    canRetryCompletion.value = false
    completionNotice.value = task ? '已确认任务完成，记录已保存。' : `原提交已拒绝（${rejection ?? 'REJECTED'}）。`
    void refresh()
  }

  async function withCompletion(action: 'submit' | 'lookup' | 'retry') {
    const current = pendingCompletion.value
    const gen = generation
    const userId = currentUserId()
    const sessionId = session.profile?.session_id
    if (!current || !userId || !sessionId || !session.authenticated || completionBusy.value) return
    const pending = current

    const sameSession = () => identityMatches(gen, userId) && session.profile?.session_id === sessionId
    const ownsPending = () => sameSession() && pendingCompletion.value?.requestKey === pending.requestKey
    completionBusy.value = true
    canRetryCompletion.value = false
    completionNotice.value = action === 'submit' ? '正在提交任务记录…' : '正在查询原回执…'

    async function lookup(): Promise<boolean> {
      try {
        const receipt = await planApi.completionReceipt(pending.taskId, pending, pending.requestKey)
        if (!ownsPending()) return false
        if (receipt.state === 'COMMITTED' && receipt.task) {
          finishCompletion(userId, pending, receipt.task)
        } else if (receipt.state === 'REJECTED' && receipt.rejection_code) {
          finishCompletion(userId, pending, null, receipt.rejection_code)
        } else {
          canRetryCompletion.value = receipt.state === 'UNKNOWN' && receipt.retry_allowed === true
          completionNotice.value = '原提交结果待确认，已保留请求和关联证据。'
        }
        return canRetryCompletion.value
      } catch (error) {
        if (!ownsPending()) return false
        if (error instanceof ApiError && error.unauthenticated) session.expire()
        else completionNotice.value = error instanceof ApiError && error.conflict
          ? '原回执与待确认记录不匹配，已保留证据。'
          : '暂时无法查询原回执，已保留请求和关联证据。'
        return false
      }
    }

    try {
      if (action === 'lookup') {
        await lookup()
        return
      }
      // A user-requested retry queries the receipt again before any mutation.
      if (action === 'retry' && !(await lookup())) return
      if (!ownsPending()) return
      const csrf = await session.ensureCsrf()
      if (!ownsPending()) return
      let result: Task
      try {
        result = await planApi.completeTask(pending.taskId, pending, pending.requestKey, csrf)
      } finally {
        if (sameSession()) session.consumeCsrf()
      }
      if (ownsPending()) finishCompletion(userId, pending, result)
    } catch (error) {
      if (!ownsPending()) return
      if (error instanceof ApiError && error.unauthenticated) session.expire()
      else await lookup()
    } finally {
      if (sameSession()) completionBusy.value = false
    }
  }

  function completeTask(taskId: string, evidence: TaskCompletionEvidence) {
    const userId = currentUserId()
    if (pendingCompletion.value || !userId || !session.authenticated) return
    const pending = { ...evidence, taskId, requestKey: newRequestKey() }
    pendingCompletion.value = pending
    persistCompletion(userId, pending)
    if (pending.segmentId) focus.lockEvidence(pending.segmentId)
    return withCompletion('submit')
  }

  function restoreCompletion(userId: string) {
    pendingCompletion.value = userId ? storedCompletion(userId) : null
    completionBusy.value = false
    canRetryCompletion.value = false
    completionNotice.value = ''
    const segmentId = pendingCompletion.value?.segmentId
    if (segmentId) focus.lockEvidence(segmentId)
    if (pendingCompletion.value) void withCompletion('lookup')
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
    restoreCompletion('')
  }

  // R8-12: a confirmed account change (including a DIRECT profile swap while
  // status stays authenticated) invalidates in-flight requests and state.
  watch(
    () => session.authenticated ? `${currentUserId()}/${session.profile?.session_id ?? ''}` : '',
    (identity, previous) => {
      if (identity === previous) return
      const userId = identity ? currentUserId() : ''
      if (userId !== loadedUserId || previous) {
        generation += 1
        overview.value = null
        loadState.value = 'idle'
        errorMessage.value = ''
        actionError.value = ''
        pendingAction.value = ''
      }
      loadedUserId = userId
      restoreCompletion(userId)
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
    pendingCompletion,
    completionNotice,
    completionBusy,
    canRetryCompletion,
    checkCompletionReceipt: () => withCompletion('lookup'),
    retryCompletion: () => withCompletion('retry'),
    reset,
  }
})
