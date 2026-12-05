<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import FocusTimer from '../components/FocusTimer.vue'
import CapacityPlanner from '../components/CapacityPlanner.vue'
import Heatmap from '../components/Heatmap.vue'
import StatePanel from '../components/StatePanel.vue'
import { planApi } from '../api/plan'
import { ApiError, newRequestKey } from '../api/http'
import { useFocusStore } from '../stores/focus'
import { usePlanStore } from '../stores/plan'
import { useSessionStore } from '../stores/session'

/**
 * 学习计划：考试目标、每日任务、完成证据与进度。
 *
 * 任务由用户显式创建——自动排期规则尚未冻结，页面不会伪造一份"系统生成"的计划。
 * 完成记录区分两种来源（审计 C5-R7 F05/F11）：计时器证据按精确整数秒写入，
 * 手工申报按用户填写的分钟数写入；两者都不做"向上取整"之类的夸大换算。
 */
const router = useRouter()
const session = useSessionStore()
const plan = usePlanStore()
const focus = useFocusStore()

const showGoalForm = ref(false)
const showTaskForm = ref(false)
const completingId = ref('')

const goalForm = ref({
  title: '',
  exam_name: '',
  exam_year: new Date().getFullYear() + 1,
  exam_date: '',
  target_score: null as number | null,
  weekly_hours: 20,
})

const taskForm = ref({
  goal_id: '',
  title: '',
  subject: '数学',
  due_date: '',
  planned_minutes: 45,
})

const subjects = ['数学', '英语', '政治', '专业课']

const overview = computed(() => plan.overview)
const stats = computed(() => plan.overview?.stats ?? null)
const today = computed(() => plan.overview?.today ?? null)
const goals = computed(() => plan.overview?.goals ?? [])
const completionActivity = computed(() => overview.value?.completion_activity)
const undatedSeconds = computed(() => overview.value?.study_evidence_dates?.undated_reported_seconds ?? 0)
const reportTimezone = ref('')
watch(() => overview.value?.timezone_confirmed ? overview.value.timezone : '', (zone) => {
  reportTimezone.value = zone
}, { immediate: true })

function toggleTaskForm() {
  if (!showTaskForm.value && !taskForm.value.due_date) taskForm.value.due_date = today.value?.date ?? ''
  showTaskForm.value = !showTaskForm.value
}

function suggestDeviceTimezone() {
  const suggestion = plan.deviceTimezone()
  if (suggestion) reportTimezone.value = suggestion
}

async function saveReportTimezone() {
  const zone = reportTimezone.value.trim()
  if (zone) await plan.setReportingTimezone(zone)
}

const goalFormValid = computed(
  () =>
    goalForm.value.title.trim().length > 0 &&
    goalForm.value.exam_name.trim().length > 0 &&
    goalForm.value.exam_year >= 2000 &&
    goalForm.value.exam_year <= 2100 &&
    goalForm.value.weekly_hours >= 1 &&
    goalForm.value.weekly_hours <= 168 &&
    (!goalForm.value.exam_date ||
      Number(goalForm.value.exam_date.slice(0, 4)) === goalForm.value.exam_year),
)

const taskFormValid = computed(
  () =>
    taskForm.value.goal_id.length > 0 &&
    taskForm.value.title.trim().length > 0 &&
    taskForm.value.subject.trim().length > 0 &&
    !!taskForm.value.due_date &&
    taskForm.value.planned_minutes >= 5 &&
    taskForm.value.planned_minutes <= 480,
)

async function submitGoal() {
  if (!goalFormValid.value) return
  const created = await plan.createGoal({
    title: goalForm.value.title.trim(),
    exam_name: goalForm.value.exam_name.trim(),
    exam_year: goalForm.value.exam_year,
    exam_date: goalForm.value.exam_date || null,
    target_score: goalForm.value.target_score,
    weekly_hours: goalForm.value.weekly_hours,
  })
  if (created) {
    goalForm.value = { ...goalForm.value, title: '', exam_name: '', exam_date: '', target_score: null }
    showGoalForm.value = false
    taskForm.value.goal_id = created.goal_id
  }
}

async function submitTask() {
  if (!taskFormValid.value) return
  const created = await plan.createTask(taskForm.value.goal_id, {
    title: taskForm.value.title.trim(),
    subject: taskForm.value.subject.trim(),
    due_date: taskForm.value.due_date,
    planned_minutes: taskForm.value.planned_minutes,
  })
  if (created) {
    taskForm.value = { ...taskForm.value, title: '', due_date: '' }
    showTaskForm.value = false
  }
}

// ------------------------------------------------------------ completion

/** 手工申报的分钟数（用户显式声明，与计时证据分开）。 */
const spentInput = ref(0)
/** 完成框来源：'evidence' 使用计时器证据的精确秒数；'manual' 使用手工分钟。 */
const completeSource = ref<'evidence' | 'manual'>('manual')
/** 正在随完成框一起提交的证据段 id（避免提交期间被替换的段误消费）。 */
const consumingSegmentId = ref('')
/** 全局提交锁：同一时刻只允许一个完成请求，切换任务不会形成并发写。 */
const submitting = ref(false)
/**
 * 未决操作的稳定请求键（R8-03）。同一个完成框从第一次提交起复用同一个键，
 * 并按账号持久化到 sessionStorage；响应丢失/刷新后重试仍命中服务端原回执。
 */
const pendingRequestKey = ref('')

const pendingEvidence = computed(() => focus.evidence)

const evidenceText = computed(() => {
  const e = pendingEvidence.value
  if (!e) return ''
  const minutes = Math.floor(e.seconds / 60)
  const seconds = e.seconds % 60
  return `${minutes} 分 ${seconds} 秒（${e.seconds} 秒）`
})

function pendingStorageKey(): string {
  return `studyweave.plan.pendingComplete.${session.profile?.user_id ?? 'anonymous'}`
}

interface PersistedPending {
  taskId: string
  requestKey: string
  source: 'TIMER' | 'MANUAL'
  segmentId: string
  spentSeconds: number
}

function savePending(pending: PersistedPending | null) {
  try {
    if (pending) sessionStorage.setItem(pendingStorageKey(), JSON.stringify(pending))
    else sessionStorage.removeItem(pendingStorageKey())
  } catch {
    // storage unavailable: the in-memory key still covers this session.
  }
}

function startComplete(taskId: string, plannedMinutes: number) {
  if (submitting.value) return
  completingId.value = taskId
  pendingRequestKey.value = ''
  consumingSegmentId.value = ''
  if (pendingEvidence.value) {
    completeSource.value = 'evidence'
    consumingSegmentId.value = pendingEvidence.value.segmentId
  } else {
    completeSource.value = 'manual'
    spentInput.value = plannedMinutes
  }
}

function useManualInput() {
  if (submitting.value) return
  completeSource.value = 'manual'
}

function cancelComplete() {
  if (submitting.value) return // in-flight context cannot be cancelled mid-flight
  completingId.value = ''
  consumingSegmentId.value = ''
  pendingRequestKey.value = ''
}

/**
 * 只在回执成功后消费证据并关闭输入框（F11/R8-02）。
 *
 * 提交前把账号、任务、来源、段 ID、秒数和请求键全部冻结为不可变快照；
 * await 之后不再读取任何可变表单状态。失败/未知保留快照、请求键与证据，
 * 重试复用同一键；成功才消费该快照对应的段（恰好一次）。
 */
async function confirmComplete(taskId: string) {
  if (submitting.value) return

  const userId = session.profile?.user_id ?? ''
  const evidenceNow = pendingEvidence.value
  let source: 'TIMER' | 'MANUAL'
  let segmentId = ''
  let spentSeconds: number

  if (completeSource.value === 'evidence') {
    if (!evidenceNow || evidenceNow.segmentId !== consumingSegmentId.value) {
      plan.actionError = '计时证据已变化，请重新选择。'
      return
    }
    source = 'TIMER'
    segmentId = evidenceNow.segmentId
    spentSeconds = evidenceNow.seconds
  } else {
    const minutes = spentInput.value
    if (!Number.isFinite(minutes) || !Number.isInteger(minutes) || minutes < 0 || minutes > 1440) {
      plan.actionError = '请输入 0–1440 的整数分钟。'
      return
    }
    source = 'MANUAL'
    spentSeconds = minutes * 60
  }

  if (!pendingRequestKey.value) pendingRequestKey.value = newRequestKey()
  const requestKey = pendingRequestKey.value
  const snapshot: PersistedPending = { taskId, requestKey, source, segmentId, spentSeconds }
  savePending(snapshot)

  submitting.value = true
  if (source === 'TIMER' && segmentId) focus.lockEvidence(segmentId)
  try {
    const done = await plan.completeTask(
      taskId,
      { spentSeconds, source, ...(segmentId ? { segmentId } : {}) },
      requestKey,
    )
    if (!done) return // failure / unknown: keep everything for a same-key retry

    // Success: consume EXACTLY the segment captured in the snapshot, only if it
    // is still the pending evidence. Never read the current form here.
    if (source === 'TIMER' && segmentId) {
      focus.consumeEvidence(segmentId)
    }
    savePending(null)
    pendingRequestKey.value = ''
    consumingSegmentId.value = ''
    if (completingId.value === taskId) completingId.value = ''
  } finally {
    if (source === 'TIMER' && segmentId) focus.unlockEvidence(segmentId)
    submitting.value = false
  }
}

/** 刷新后恢复未决提交：保留同一请求键，用户确认后可安全重试。 */
function restorePending() {
  try {
    const raw = sessionStorage.getItem(pendingStorageKey())
    if (!raw) return
    const pending = JSON.parse(raw) as PersistedPending
    if (!pending || !pending.taskId || !pending.requestKey) return
    completingId.value = pending.taskId
    pendingRequestKey.value = pending.requestKey
    consumingSegmentId.value = pending.segmentId ?? ''
    completeSource.value = pending.source === 'TIMER' ? 'evidence' : 'manual'
    spentInput.value = pending.source === 'MANUAL' ? pending.spentSeconds / 60 : spentInput.value
    plan.actionError = '上次提交结果未知，已保留请求；请点「保存记录」用同一请求重试，不会重复累计。'
  } catch {
    // ignore corrupt pending state
  }
}

function isToday(date: string): boolean {
  return date === (plan.overview?.server_date ?? new Date().toISOString().slice(0, 10))
}

/** 精确展示：不足 1 分钟显示秒，避免 3 秒被显示成「0 分钟」。 */
function formatDuration(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60)
  const seconds = totalSeconds % 60
  if (minutes === 0) return `${seconds} 秒`
  if (seconds === 0) return `${minutes} 分钟`
  return `${minutes} 分 ${seconds} 秒`
}

onMounted(() => {
  if (!session.authenticated) {
    router.push({ name: 'auth', query: { next: '/plan' } })
    return
  }
  if (plan.loadState === 'idle' || plan.loadState === 'error') plan.refresh()
  restorePending()
})
</script>

<template>
  <div class="page">
    <header class="page-header">
      <div>
        <p class="eyebrow">学习计划</p>
        <h1 class="page-title">目标、任务与进度</h1>
      </div>
      <div class="header-actions">
        <button class="btn btn-ghost" type="button" @click="showGoalForm = !showGoalForm">
          {{ showGoalForm ? '收起' : '新建目标' }}
        </button>
        <button
          class="btn btn-primary"
          type="button"
          :disabled="goals.length === 0"
          @click="toggleTaskForm"
        >
          {{ showTaskForm ? '收起' : '添加任务' }}
        </button>
      </div>
    </header>

    <section v-if="overview" class="card">
      <form class="form form-grid" @submit.prevent="saveReportTimezone">
        <label class="field">
          <span class="field-label">报表时区</span>
          <input v-model="reportTimezone" class="input" maxlength="64" placeholder="Asia/Shanghai" required />
        </label>
        <div class="form-actions">
          <button class="btn btn-ghost" type="button" @click="suggestDeviceTimezone">填入设备时区</button>
          <button class="btn btn-primary" type="submit"
            :disabled="!reportTimezone.trim() || !!plan.pendingAction">保存时区</button>
        </div>
      </form>
      <p class="muted">
        {{ overview.timezone_confirmed ? `当前按 ${overview.timezone} 汇总任务完成日期。` : '尚未确认时区，当前显示 UTC 日期。' }}
        更改时区会重新汇总任务完成日期，计划日期保持原值。
      </p>
    </section>

    <StatePanel
      v-if="plan.loadState === 'loading' || plan.loadState === 'idle'"
      state="loading"
      title="正在读取学习计划…"
    />
    <StatePanel
      v-else-if="plan.loadState === 'error'"
      state="error"
      :message="plan.errorMessage"
      @retry="plan.refresh()"
    />

    <template v-else>
      <!-- Goal form -->
      <section v-if="showGoalForm" class="card">
        <h2>新建考试目标</h2>
        <form class="form form-grid" @submit.prevent="submitGoal">
          <label class="field">
            <span class="field-label">目标名称</span>
            <input v-model="goalForm.title" class="input" placeholder="例如：2027 考研上岸" required />
          </label>
          <label class="field">
            <span class="field-label">考试名称</span>
            <input v-model="goalForm.exam_name" class="input" placeholder="全国硕士研究生招生考试" required />
          </label>
          <label class="field">
            <span class="field-label">考试年份</span>
            <input v-model.number="goalForm.exam_year" class="input" type="number" min="2000" max="2100" required />
          </label>
          <label class="field">
            <span class="field-label">考试日期（可选）</span>
            <input v-model="goalForm.exam_date" class="input" type="date" />
          </label>
          <label class="field">
            <span class="field-label">目标分数（可选）</span>
            <input v-model.number="goalForm.target_score" class="input" type="number" min="0" max="1000" />
          </label>
          <label class="field">
            <span class="field-label">每周投入（小时）</span>
            <input v-model.number="goalForm.weekly_hours" class="input" type="number" min="1" max="168" required />
          </label>
          <div class="form-actions">
            <button
              class="btn btn-primary"
              type="submit"
              :disabled="!goalFormValid || plan.pendingAction === 'createGoal'"
            >
              {{ plan.pendingAction === 'createGoal' ? '正在创建…' : '创建目标' }}
            </button>
          </div>
        </form>
      </section>

      <!-- Task form -->
      <section v-if="showTaskForm" class="card">
        <h2>添加每日任务</h2>
        <form class="form form-grid" @submit.prevent="submitTask">
          <label class="field">
            <span class="field-label">所属目标</span>
            <select v-model="taskForm.goal_id" class="input" required>
              <option v-for="goal in goals" :key="goal.goal_id" :value="goal.goal_id">
                {{ goal.title }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">任务内容</span>
            <input v-model="taskForm.title" class="input" placeholder="例如：高数 · 特征值专题" required />
          </label>
          <label class="field">
            <span class="field-label">科目</span>
            <select v-model="taskForm.subject" class="input">
              <option v-for="subject in subjects" :key="subject" :value="subject">{{ subject }}</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">日期</span>
            <input v-model="taskForm.due_date" class="input" type="date" required />
          </label>
          <label class="field">
            <span class="field-label">计划分钟</span>
            <input v-model.number="taskForm.planned_minutes" class="input" type="number" min="5" max="480" required />
          </label>
          <div class="form-actions">
            <button
              class="btn btn-primary"
              type="submit"
              :disabled="!taskFormValid || plan.pendingAction === 'createTask'"
            >
              {{ plan.pendingAction === 'createTask' ? '正在添加…' : '添加任务' }}
            </button>
          </div>
        </form>
      </section>

      <StatePanel
        v-if="plan.actionError"
        state="error"
        :message="plan.actionError"
        @retry="plan.actionError = ''"
      />

      <!-- First-run empty state -->
      <StatePanel
        v-if="plan.loadState === 'empty'"
        state="empty"
        title="还没有考试目标"
        message="点右上角「新建目标」，填入考试与年份，学习计划会从这里开始。"
      />

      <template v-if="plan.loadState === 'ready' && stats && today">
        <!-- Goals -->
        <section class="card">
          <h2>目标</h2>
          <ul class="goal-list">
            <li v-for="goal in goals" :key="goal.goal_id" class="goal-row">
              <div class="goal-main">
                <p class="goal-title">{{ goal.title }}</p>
                <p class="goal-meta">
                  {{ goal.exam_name }} · {{ goal.exam_year }} 年
                  <template v-if="goal.exam_date"> · {{ goal.exam_date }}</template>
                  <template v-if="goal.target_score"> · 目标 {{ goal.target_score }} 分</template>
                </p>
              </div>
              <div class="goal-progress">
                <p class="goal-count">{{ goal.completed_task_count }}/{{ goal.task_count }}</p>
                <p class="goal-label">
                  {{ goal.days_to_exam === null ? '日期未定' : `距考试 ${goal.days_to_exam} 天` }}
                </p>
              </div>
            </li>
          </ul>
        </section>

        <!-- Stats -->
        <section class="stat-row">
          <article class="stat-card">
            <p class="stat-value">{{ today.tasks.length }}</p>
            <p class="stat-label">今日计划任务</p>
          </article>
          <article class="stat-card">
            <p class="stat-value">{{ completionActivity?.completed_today ?? '—' }}</p>
            <p class="stat-label">今日已完成任务</p>
          </article>
          <article class="stat-card">
            <p class="stat-value">{{ stats.completed_tasks }}/{{ stats.total_tasks }}</p>
            <p class="stat-label">累计完成</p>
          </article>
          <article class="stat-card">
            <p class="stat-value">{{ completionActivity?.streak_days ?? '—' }}{{ completionActivity?.streak_truncated ? '+' : '' }}</p>
            <p class="stat-label">连续有任务完成</p>
          </article>
        </section>

        <!-- Today's tasks -->
        <section class="card">
          <div class="card-head">
            <h2>今日计划任务 · {{ today.date }}</h2>
            <p class="muted">任务已登记 {{ today.completed_minutes }} 分钟 · 计划 {{ today.planned_minutes }} 分钟</p>
          </div>

          <StatePanel
            v-if="today.tasks.length === 0"
            state="empty"
            title="今天还没有任务"
            message="添加一条任务，完成后记录真实专注时长。"
          />
          <ul v-else class="task-list">
            <li v-for="task in today.tasks" :key="task.task_id" class="task-row">
              <div class="task-main">
                <p class="task-title">{{ task.title }}</p>
                <p class="task-meta">
                  {{ task.subject }} · 计划 {{ task.planned_minutes }} 分钟
                  <template v-if="task.state === 'DONE'"> · 实际 {{ formatDuration(task.spent_seconds) }}</template>
                </p>
              </div>
              <span class="task-state" :class="task.state === 'DONE' ? 'done' : 'todo'">
                {{ task.state === 'DONE' ? '已完成' : '待完成' }}
              </span>
              <div v-if="completingId === task.task_id" class="complete-box">
                <template v-if="pendingEvidence && completeSource === 'evidence'">
                  <span class="evidence-chip">
                    计时证据：{{ evidenceText }}（按秒写入，不取整）
                  </span>
                  <button class="btn btn-primary btn-sm" type="button" :disabled="plan.pendingAction === 'completeTask'" @click="confirmComplete(task.task_id)">
                    使用证据记录
                  </button>
                  <button class="btn btn-ghost btn-sm" type="button" @click="useManualInput">改为手填</button>
                </template>
                <template v-else>
                  <label class="sr-only" :for="`spent-${task.task_id}`">实际专注分钟（手工申报）</label>
                  <input
                    :id="`spent-${task.task_id}`"
                    v-model.number="spentInput"
                    class="input complete-input"
                    type="number"
                    min="0"
                    max="1440"
                    step="1"
                  />
                  <span class="muted">分钟（手工申报）</span>
                  <button class="btn btn-primary btn-sm" type="button" :disabled="plan.pendingAction === 'completeTask'" @click="confirmComplete(task.task_id)">
                    保存记录
                  </button>
                </template>
                <button class="btn btn-ghost btn-sm" type="button" @click="cancelComplete">取消</button>
              </div>
              <button
                v-else-if="task.state === 'TODO'"
                class="btn btn-ghost btn-sm"
                type="button"
                @click="startComplete(task.task_id, task.planned_minutes)"
              >
                记录完成
              </button>
            </li>
          </ul>
        </section>

        <!-- PLAN-03 capacity preview (read-only; no auto scheduling) -->
        <CapacityPlanner :default-date="today.date" />

        <!-- Heatmap -->
        <section v-if="completionActivity" class="card">
          <h2>最近 28 天任务完成</h2>
          <Heatmap :cells="completionActivity.days" />
          <p v-if="undatedSeconds > 0" class="muted">
            累计 {{ Math.floor(undatedSeconds / 60) }} 分 {{ undatedSeconds % 60 }} 秒已登记时长待确认学习日期。
          </p>
        </section>
      </template>
    </template>

    <section class="card">
      <h2>专注计时</h2>
      <FocusTimer />
      <p v-if="pendingEvidence && today?.tasks.some(task => task.state === 'TODO')" class="note">
        有一段 {{ evidenceText }} 的计时证据待使用。可在任务上选择「记录完成」。
      </p>
    </section>
  </div>
</template>
