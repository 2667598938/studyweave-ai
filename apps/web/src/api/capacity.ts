/**
 * PLAN-03 capacity preview wire types (read-only arithmetic).
 *
 * The endpoint is a POST only because the input can be large; it stores
 * nothing and creates no plan. `complete=false` means at least one day is
 * UNKNOWN and `net_minutes` is only a known lower bound (R9-03).
 */
import { request } from './http'

export const MAX_CAPACITY_PREVIEW_DAYS = 31

export interface CapacityInterval {
  start: string // HH:MM
  end: string // HH:MM; end < start means crossing midnight
}

export interface CapacityDayInput {
  date: string
  available?: CapacityInterval[]
  occupied?: CapacityInterval[]
  daily_limit_minutes?: number
  daily_budget_minutes?: number
}

export interface CapacityWeekInput {
  days: CapacityDayInput[]
  weekly_limit_minutes?: number
  requested_minutes?: number
}

export interface CapacityDayResult {
  date: string
  gross_available_minutes: number
  occupied_minutes: number
  net_before_limit_minutes: number
  daily_limit_minutes: number | null
  net_minutes: number
  concrete_windows: boolean
  unknown: boolean
  conflicts: string[]
}

export interface CapacityWeekResult {
  from: string
  to: string
  weekly_limit_minutes: number | null
  net_minutes: number
  requested_minutes: number
  unscheduled_minutes: number
  complete: boolean
  unknown_dates: string[]
  conflicts: string[]
  days: CapacityDayResult[]
  weeks?: { from: string; to: string; net_minutes: number; complete: boolean }[]
}

export const capacityApi = {
  preview: (input: CapacityWeekInput, csrf: string) =>
    request<CapacityWeekResult>('/plan/capacity/preview', {
      method: 'POST',
      csrf,
      body: input,
    }),
}

export type DayKind = 'unknown' | 'zero' | 'windows'

export interface DayDraft {
  date: string
  kind: DayKind
  start: string
  end: string
  occupiedStart: string
  occupiedEnd: string
  hasOccupancy: boolean
  dailyLimit: number | null
}

function isoDate(date: Date): string {
  return date.toISOString().slice(0, 10)
}

export function addDaysIso(fromIso: string, offset: number): string {
  const date = new Date(`${fromIso}T00:00:00Z`)
  date.setUTCDate(date.getUTCDate() + offset)
  return isoDate(date)
}

/** Build contiguous day rows starting at an explicit plan date. */
export function createDayDrafts(startDate: string, count: number): DayDraft[] {
  const rows: DayDraft[] = []
  for (let i = 0; i < count; i++) {
    rows.push({
      date: addDaysIso(startDate, i),
      kind: 'unknown',
      start: '09:00',
      end: '12:00',
      occupiedStart: '10:00',
      occupiedEnd: '11:00',
      hasOccupancy: false,
      dailyLimit: null,
    })
  }
  return rows
}

/**
 * Map editor rows to the API contract without conflating 0 and UNKNOWN:
 *  - unknown -> no available and no budget fields;
 *  - zero    -> daily_budget_minutes = 0;
 *  - windows -> explicit availability intervals.
 */
export function buildCapacityRequest(
  rows: DayDraft[],
  weeklyLimit: number | null,
  requestedMinutes: number,
): CapacityWeekInput {
  const days: CapacityDayInput[] = rows.map((row) => {
    const day: CapacityDayInput = { date: row.date }
    if (row.kind === 'zero') {
      day.daily_budget_minutes = 0
    } else if (row.kind === 'windows') {
      day.available = [{ start: row.start, end: row.end }]
      if (row.hasOccupancy) {
        day.occupied = [{ start: row.occupiedStart, end: row.occupiedEnd }]
      }
    }
    if (row.dailyLimit !== null && Number.isFinite(row.dailyLimit)) {
      day.daily_limit_minutes = row.dailyLimit
    }
    return day
  })
  return {
    days,
    ...(weeklyLimit !== null && Number.isFinite(weeklyLimit)
      ? { weekly_limit_minutes: weeklyLimit }
      : {}),
    requested_minutes: requestedMinutes,
  }
}
