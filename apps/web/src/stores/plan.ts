import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { ApiError } from '../api/http'
import { planApi, type Goal, type GoalInput, type Overview, type Task, type TaskInput } from '../api/plan'
import { useSessionStore } from './session'

export type LoadState = 'idle' | 'loading' | 'error' | 'empty' | 'ready'

export const usePlanStore = defineStore('plan', () => {
  const session = useSessionStore()
  const overview = ref<Overview | null>(null)
  const loadState = ref<LoadState>('idle')
  const errorMessage = ref('')
  /** Action in flight, e.g. 'createGoal' — buttons use it to disable themselves. */
  const pendingAction = ref('')
  const actionError = ref('')

  const hasContent = computed(
    () => !!overview.value && (overview.value.goals.length > 0 || overview.value.stats.total_tasks > 0),
  )

  async function refresh() {
    if (!session.authenticated) return
    loadState.value = 'loading'
    errorMessage.value = ''
    try {
      overview.value = await planApi.overview()
      loadState.value = hasContent.value ? 'ready' : 'empty'
    } catch (error) {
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
    try {
      const csrf = await session.ensureCsrf()
      try {
        const result = await action(csrf)
        await refresh()
        return result
      } finally {
        session.consumeCsrf()
      }
    } catch (error) {
      if (error instanceof ApiError && error.unauthenticated) {
        session.expire()
        return null
      }
      actionError.value = error instanceof ApiError ? error.message : '操作失败，请重试'
      return null
    } finally {
      pendingAction.value = ''
    }
  }

  const createGoal = (input: GoalInput) => run<Goal>('createGoal', (csrf) => planApi.createGoal(input, csrf))
  const createTask = (goalId: string, input: TaskInput) =>
    run<Task>('createTask', (csrf) => planApi.createTask(goalId, input, csrf))
  const completeTask = (taskId: string, spentSeconds: number) =>
    run<Task>('completeTask', (csrf) => planApi.completeTask(taskId, spentSeconds, csrf))

  function reset() {
    overview.value = null
    loadState.value = 'idle'
    errorMessage.value = ''
    actionError.value = ''
  }

  return {
    overview,
    loadState,
    errorMessage,
    pendingAction,
    actionError,
    hasContent,
    refresh,
    createGoal,
    createTask,
    completeTask,
    reset,
  }
})
