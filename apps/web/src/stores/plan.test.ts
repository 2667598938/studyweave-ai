import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, disposePinia, getActivePinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'

/**
 * R8-12: plan state and in-flight responses are scoped to the account
 * generation that started them. A delayed response from account A must not
 * populate the store after a direct profile swap to B.
 */

const overviewA = {
  goals: [{ goal_id: 'goal-a', title: 'A 的目标' }],
  today: { date: '2026-12-05', tasks: [], planned_minutes: 0, completed_minutes: 0, completed_seconds: 0 },
  stats: { total_tasks: 1, completed_tasks: 0, streak_days: 0, total_minutes: 0, active_goals: 1, total_seconds: 0 },
  heatmap: [],
  server_date: '2026-12-05',
  timezone: 'UTC',
  timezone_confirmed: false,
  date_basis: 'PLAN_DUE_DATE',
}
const overviewB = {
  ...overviewA,
  goals: [{ goal_id: 'goal-b', title: 'B 的目标' }],
}

let resolveA: (value: typeof overviewA) => void

vi.mock('../api/plan', () => ({
  planApi: {
    overview: vi.fn(() => new Promise((resolve) => { resolveA = resolve })),
    createGoal: vi.fn(),
    createTask: vi.fn(),
    completeTask: vi.fn(),
    completionReceipt: vi.fn(),
    setReportingTimezone: vi.fn(),
  },
}))

import { usePlanStore } from './plan'
import { useSessionStore } from './session'
import { planApi } from '../api/plan'
import { ApiError } from '../api/http'
import { useFocusStore } from './focus'

function signIn(session: ReturnType<typeof useSessionStore>, userId: string) {
  session.profile = {
    user_id: userId,
    session_id: `s-${userId}`,
    absolute_expires_at: '',
    idle_expires_at: '',
    strength: 'OTP',
    version: '1',
  }
  session.status = 'authenticated'
}

beforeEach(() => {
  setActivePinia(createPinia())
  sessionStorage.clear()
  vi.clearAllMocks()
  vi.mocked(planApi.completeTask).mockReset()
  vi.mocked(planApi.completionReceipt).mockReset()
})

describe('task completion receipt recovery', () => {
  const taskId = '00000000000000000000000001'
  const segmentId = '5ddaef26-f31f-4afe-b575-d847ca0d4d83'
  const evidence = { source: 'TIMER' as const, spentSeconds: 42, segmentId }
  const originalKey = 'original-request-key-1234'
  const task = { task_id: taskId, state: 'DONE' as const, spent_seconds: 42, goal_id: 'goal',
    title: 'Task', subject: 'math', due_date: '2026-12-05', planned_minutes: 45, completed_at: null }
  const committed = { state: 'COMMITTED' as const, task, rejection_code: null,
    original_http_status: 200, retry_allowed: false }
  const unknown = { state: 'UNKNOWN' as const, task: null, rejection_code: null,
    original_http_status: null, retry_allowed: true }

  function seedEvidence(user = 'user-a') {
    sessionStorage.setItem(`studyweave.focus.v1.${user}`, JSON.stringify({
      v: 1, running: false, mode: 'stopwatch', phase: 'focus', segmentId: '',
      customMinutes: 45, accumulatedMs: 0, cycles: 0,
      evidence: { segmentId, seconds: 42, mode: 'stopwatch', phase: null, finishedAt: Date.now() },
    }))
  }

  function seedPending() {
    seedEvidence()
    sessionStorage.setItem('studyweave.plan.pendingComplete.user-a',
      JSON.stringify({ taskId, requestKey: originalKey, ...evidence }))
  }

  function openPlan() {
    const session = useSessionStore()
    signIn(session, 'user-a')
    session.csrfToken = 'csrf-for-test'
    return { session, plan: usePlanStore(), focus: useFocusStore() }
  }

  it('recovers after refresh by querying the original receipt without another write', async () => {
    seedEvidence()
    vi.mocked(planApi.completeTask).mockRejectedValue(new ApiError(0, 'NETWORK', 'connection lost'))
    vi.mocked(planApi.completionReceipt).mockRejectedValue(new ApiError(0, 'NETWORK', 'still offline'))
    const first = openPlan()
    await first.plan.completeTask(taskId, evidence)
    const pending = first.plan.pendingCompletion
    expect(pending?.spentSeconds).toBe(42)
    expect(first.focus.evidenceLocked).toBe(true)
    first.focus.discardEvidence()
    expect(first.focus.evidence?.segmentId).toBe(segmentId)

    disposePinia(getActivePinia()!)
    setActivePinia(createPinia())
    vi.mocked(planApi.completionReceipt).mockResolvedValue(committed)
    const restored = openPlan()
    await vi.waitFor(() => expect(restored.plan.pendingCompletion).toBeNull())
    expect(planApi.completionReceipt).toHaveBeenLastCalledWith(taskId, pending, pending?.requestKey)
    expect(planApi.completeTask).toHaveBeenCalledTimes(1)
    expect(restored.focus.evidence).toBeNull()
    expect(sessionStorage.getItem('studyweave.plan.pendingComplete.user-a')).toBeNull()
  })

  it('retries only on explicit action with a newly checked receipt and frozen inputs', async () => {
    seedPending()
    vi.mocked(planApi.completionReceipt).mockResolvedValue(unknown)
    vi.mocked(planApi.completeTask).mockResolvedValue(task)
    const { plan, focus } = openPlan()
    await vi.waitFor(() => expect(plan.canRetryCompletion).toBe(true))
    expect(planApi.completeTask).not.toHaveBeenCalled()
    expect(focus.evidenceLocked).toBe(true)
    await plan.retryCompletion()
    expect(planApi.completionReceipt).toHaveBeenCalledTimes(2)
    expect(planApi.completeTask).toHaveBeenCalledWith(taskId,
      { taskId, requestKey: originalKey, ...evidence }, originalKey, 'csrf-for-test')
    expect(focus.evidence).toBeNull()
  })

  it('preserves and unlocks evidence when the original receipt is conclusively rejected', async () => {
    seedPending()
    vi.mocked(planApi.completionReceipt).mockResolvedValue({ state: 'REJECTED', task: null,
      rejection_code: 'TASK_ALREADY_DONE', original_http_status: 409, retry_allowed: false })
    const { plan, focus } = openPlan()
    await vi.waitFor(() => expect(plan.pendingCompletion).toBeNull())
    expect(plan.completionNotice).toContain('TASK_ALREADY_DONE')
    expect(focus.evidence?.segmentId).toBe(segmentId)
    expect(focus.evidenceLocked).toBe(false)
    expect(planApi.completeTask).not.toHaveBeenCalled()
  })

  it('drops an old receipt after switching to another account with its own evidence', async () => {
    seedPending()
    seedEvidence('user-b')
    let respond!: (receipt: typeof committed) => void
    vi.mocked(planApi.completionReceipt).mockReturnValue(new Promise(resolve => { respond = resolve }))
    const { session, plan, focus } = openPlan()
    signIn(session, 'user-b')
    await nextTick()
    respond(committed)
    await nextTick()
    expect(plan.pendingCompletion).toBeNull()
    expect(plan.completionNotice).toBe('')
    expect(focus.evidence?.segmentId).toBe(segmentId)
    expect(sessionStorage.getItem('studyweave.plan.pendingComplete.user-a')).not.toBeNull()
  })
})

describe('plan account generation isolation (R8-12)', () => {
  it('drops an overview response that arrives after the account changed', async () => {
    const session = useSessionStore()
    signIn(session, 'user-a')
    const plan = usePlanStore()

    const pending = plan.refresh()

    // Direct profile swap while A's request is still in flight.
    signIn(session, 'user-b')
    await nextTick()
    expect(plan.overview).toBeNull()

    resolveA(overviewA)
    await pending
    await nextTick()

    expect(plan.overview).toBeNull()
    expect(plan.loadState).toBe('idle')
  })

  it('accepts a response that belongs to the current account', async () => {
    const session = useSessionStore()
    signIn(session, 'user-a')
    const plan = usePlanStore()

    const pending = plan.refresh()
    resolveA(overviewA)
    await pending
    await nextTick()

    expect(plan.overview?.goals[0].goal_id).toBe('goal-a')
    expect(plan.loadState).toBe('ready')
    expect(planApi.overview).toHaveBeenCalledWith()
  })

  it('keeps the refreshed report zone when an older request returns later', async () => {
    const session = useSessionStore()
    signIn(session, 'user-a')
    const plan = usePlanStore()

    const older = plan.refresh()
    const resolveOlder = resolveA
    const newer = plan.refresh()
    resolveA({ ...overviewA, timezone: 'Asia/Shanghai', timezone_confirmed: true })
    await newer
    resolveOlder(overviewA)
    await older

    expect(plan.overview?.timezone).toBe('Asia/Shanghai')
  })
})
