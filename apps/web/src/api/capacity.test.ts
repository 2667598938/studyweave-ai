import { describe, expect, it } from 'vitest'
import {
  addDaysIso,
  buildCapacityRequest,
  createDayDrafts,
  type DayDraft,
} from './capacity'

const base: DayDraft = {
  date: '2026-12-07',
  kind: 'unknown',
  start: '09:00',
  end: '12:00',
  occupiedStart: '10:00',
  occupiedEnd: '11:00',
  hasOccupancy: false,
  dailyLimit: null,
}

describe('capacity request mapping (PLAN-03 / R9-03)', () => {
  it('keeps unknown and explicit zero distinct', () => {
    const unknown = buildCapacityRequest([{ ...base }], null, 0)
    expect(unknown.days[0]).toEqual({ date: '2026-12-07' })

    const zero = buildCapacityRequest([{ ...base, kind: 'zero' }], null, 0)
    expect(zero.days[0].daily_budget_minutes).toBe(0)
    expect(zero.days[0].available).toBeUndefined()
  })

  it('sends explicit windows and occupancy, including crossing-midnight end', () => {
    const request = buildCapacityRequest(
      [{
        ...base,
        kind: 'windows',
        start: '23:30',
        end: '00:30',
        hasOccupancy: true,
        occupiedStart: '23:45',
        occupiedEnd: '00:15',
        dailyLimit: 180,
      }],
      600,
      240,
    )
    expect(request.days[0].available).toEqual([{ start: '23:30', end: '00:30' }])
    expect(request.days[0].occupied).toEqual([{ start: '23:45', end: '00:15' }])
    expect(request.days[0].daily_limit_minutes).toBe(180)
    expect(request.weekly_limit_minutes).toBe(600)
    expect(request.requested_minutes).toBe(240)
  })

  it('creates contiguous dates and adds days in UTC', () => {
    expect(addDaysIso('2026-12-31', 1)).toBe('2027-01-01')
    const rows = createDayDrafts('2026-12-07', 3)
    expect(rows.map((r) => r.date)).toEqual(['2026-12-07', '2026-12-08', '2026-12-09'])
  })
})
