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
}

export interface Stats {
  total_tasks: number
  completed_tasks: number
  streak_days: number
  total_minutes: number
  active_goals: number
}

export interface HeatmapCell {
  date: string
  completed_tasks: number
  minutes: number
}

export interface Overview {
  goals: Goal[]
  today: DaySummary
  stats: Stats
  heatmap: HeatmapCell[]
  server_date: string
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
  overview: () => request<Overview>('/plan/overview'),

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

  completeTask: (taskId: string, spentSeconds: number, csrf: string) =>
    request<Task>(`/plan/tasks/${taskId}/complete`, {
      method: 'POST',
      csrf,
      body: { spent_seconds: spentSeconds, request_key: newRequestKey() },
    }),
}
