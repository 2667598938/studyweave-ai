import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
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
    setReportingTimezone: vi.fn(),
  },
}))

import { usePlanStore } from './plan'
import { useSessionStore } from './session'
import { planApi } from '../api/plan'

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
