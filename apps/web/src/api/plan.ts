/** PLAN-01 / PLAN-04 wire types and calls. */
import { newRequestKey, request } from './http'

export interface Goal {
  goal_id: string
  title: string
  exam_name: string
  exam_year: number
  exam_date: string | null
  target_score: number | null
  weekly_hours: number
  status: string
  days_to_exam: number | null
  task_count: number
  completed_task_count: number
}

export interface Task {
  task_id: string
  goal_id: string
  title: string
  subject: string
  due_date: string
  planned_minutes: number
  spent_seconds: number
  state: 'TODO' | 'DONE'
  completed_at: string | null
}

export interface DaySummary {
  date: string
  tasks: Task[]
  planned_minutes: number
  completed_minutes: number
  /** Authoritative raw total; minutes are only a display projection. */
  completed_seconds: number
}

export interface Stats {
  total_tasks: number
  completed_tasks: number
  streak_days: number
  total_minutes: number
  active_goals: number
  total_seconds: number
}

export interface HeatmapCell {
  date: string
  completed_tasks: number
  minutes: number
  seconds: number
}

export interface Overview {
  goals: Goal[]
  today: DaySummary
  stats: Stats
  heatmap: HeatmapCell[]
  server_date: string
  timezone: string
  timezone_confirmed: boolean
  /** 'PLAN_DUE_DATE': heatmap/streak use task attribution day, not completed_at. */
  date_basis: string
}

export interface GoalInput {
  title: string
  exam_name: string
  exam_year: number
  exam_date?: string | null
  target_score?: number | null
  weekly_hours: number
}

export interface TaskInput {
  title: string
  subject: string
  due_date: string
  planned_minutes: number
}

export const planApi = {
  overview: (timezone?: string) =>
    request<Overview>(`/plan/overview${timezone ? `?timezone=${encodeURIComponent(timezone)}` : ''}`),

  createGoal: (input: GoalInput, csrf: string) =>
    request<Goal>('/plan/goals', {
      method: 'POST',
      csrf,
      body: { ...input, request_key: newRequestKey() },
    }),

  createTask: (goalId: string, input: TaskInput, csrf: string) =>
    request<Task>(`/plan/goals/${goalId}/tasks`, {
      method: 'POST',
      csrf,
      body: { ...input, request_key: newRequestKey() },
    }),

  /**
   * Complete a task with a STABLE request key (R8-03): the caller persists the
   * key with the pending operation and reuses it when retrying after a lost
   * response, so the server replays the original result instead of treating
   * the retry as a second completion.
   *
   * source/segmentId: TIMER evidence carries the server-bound segment id;
   * MANUAL is an explicit minute declaration and sends no segment id.
   */
  completeTask: (
    taskId: string,
    evidence: { spentSeconds: number; source: 'TIMER' | 'MANUAL'; segmentId?: string },
    requestKey: string,
    csrf: string,
  ) =>
    request<Task>(`/plan/tasks/${taskId}/complete`, {
      method: 'POST',
      csrf,
      body: {
        spent_seconds: evidence.spentSeconds,
        request_key: requestKey,
        source: evidence.source,
        ...(evidence.segmentId ? { segment_id: evidence.segmentId } : {}),
      },
    }),
}
