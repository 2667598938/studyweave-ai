import { defineStore } from 'pinia'
import { computed, nextTick, ref, watch } from 'vue'
import { useSessionStore } from './session'

/**
 * 专注计时器状态（PLAN-05，审计 C5-R7 F01–F07/F11 整改版）。
 *
 * 审计拒绝的旧实现：组件内 setInterval 每秒 elapsed+1（后台节流/休眠少计，
 * F02）；番茄钟休息阶段永远不可达（F01）；reset/switchMode 先发旧秒数再清零
 * （F03）；父组件保存一份 focusSeconds、清零不消费子组件计时，同一段可重复
 * 记到多个任务（F04）；3 秒被 Math.max(1, round(3/60))*60 夸大成 60 秒
 * （F05）。
 *
 * 本实现的原则：
 *  - 时长一律由时间戳推导（accumulatedMs + 当前拉伸段 wall time），interval
 *    只负责刷新显示与检查自然结束——节流、休眠、刷新页面都不少计（F02/F07）。
 *  - 状态放在 Pinia store 而不是组件里：切换路由计时继续；刷新/关闭页面通过
 *    sessionStorage（按账号隔离的 key）恢复（F07）。
 *  - 每个计时段有唯一 segmentId；只有 pomodoro 专注段/倒计时/正计时产生
 *    「待使用证据」，休息段不产生。证据只能被消费一次（成功回执后），
 *    失败保留可重试（F04/F11）。
 *  - 权威数值始终是整数秒；分钟只是显示单位，绝不改变持久化值（F05）。
 */

export type FocusMode = 'pomodoro' | 'countdown' | 'stopwatch'
export type PomodoroPhase = 'focus' | 'break'

/** 一段已结束、尚未被任务消费的真实计时证据（整数秒）。 */
export interface FocusEvidence {
  segmentId: string
  mode: FocusMode
  /** pomodoro 专注段为 'focus'；休息段不产生证据；倒计时/正计时为 null。 */
  phase: PomodoroPhase | null
  seconds: number
  finishedAt: number
}

const FOCUS_SECONDS = 25 * 60
const BREAK_SECONDS = 5 * 60
export const CUSTOM_MINUTES_MIN = 1
export const CUSTOM_MINUTES_MAX = 180
/** 与后端 completeTask 的 spent_seconds 上限一致。 */
const EVIDENCE_MAX_SECONDS = 86400
const TICK_MS = 500
const CONSUMED_HISTORY = 20

interface PersistedFocus {
  v: 1
  mode: FocusMode
  phase: PomodoroPhase
  running: boolean
  segmentId: string
  stretchStartedAt: number | null
  accumulatedMs: number
  customMinutes: number
  cycles: number
  evidence: FocusEvidence | null
  savedAt: number
}

function newSegmentId(): string {
  const cryptoObj = typeof crypto !== 'undefined' ? crypto : undefined
  if (cryptoObj?.randomUUID) return cryptoObj.randomUUID()
  return `seg-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
}

export const useFocusStore = defineStore('focus', () => {
  const session = useSessionStore()

  const mode = ref<FocusMode>('pomodoro')
  const pomodoroPhase = ref<PomodoroPhase>('focus')
  const running = ref(false)
  const segmentId = ref('')
  const stretchStartedAt = ref<number | null>(null)
  const accumulatedMs = ref(0)
  const customMinutes = ref(45)
  const customMinutesError = ref('')
  const cycles = ref(0)
  /**
   * R8-07: set when a visible tick observes a wall-clock jump inconsistent
   * with the polling interval. The timer never claims this is tamper-proof;
   * the UI asks the user to confirm the elapsed time before recording it.
   * Background/sleep resumes are exempt because a long gap there is normal.
   */
  const clockWarning = ref('')
  /** 最近一段结束、未被消费/丢弃的证据；成功写入任务前一直保留。 */
  const evidence = ref<FocusEvidence | null>(null)
  /** 已消费段的 id（防止同段二次发出），环状保留最近 CONSUMED_HISTORY 个。 */
  const consumedSegmentIds = ref<string[]>([])
  /**
   * R8-05: while a completion request is in flight for a pending segment,
   * that evidence is locked and a newly finished segment cannot replace it.
   * PlanView calls lockEvidence(id) before the request and unlock in finally.
   */
  const lockedSegmentId = ref('')
  /** 显示用时钟；interval/visibilitychange 时刷新。 */
  const now = ref(Date.now())

  let ticker: ReturnType<typeof setInterval> | undefined
  let loadedKey = ''
  /**
   * The account that the CURRENT in-memory state belongs to. Saving is only
   * allowed while the confirmed session still matches it: during a direct
   * profile swap, stale watcher callbacks from A must not write A's cleared
   * state into B's storage (R8-04).
   */
  let ownerUserId = ''
  /** Suppress the watcher flush caused by load() assigning restored/default state. */
  let suppressSaveUntilFlush = false
  /** Last visible tick time used to detect forward/backward clock jumps. */
  let lastTickAt = 0

  // ------------------------------------------------------------ elapsed

  const currentElapsedMs = (): number => {
    const stretch = running.value && stretchStartedAt.value !== null
      ? Math.max(0, Date.now() - stretchStartedAt.value)
      : 0
    return accumulatedMs.value + stretch
  }

  /** 精确整数秒（不依赖显示刷新，供证据与测试使用）。 */
  const currentElapsedSeconds = (): number => Math.floor(currentElapsedMs() / 1000)

  const displaySeconds = computed(() => {
    const stretch = running.value && stretchStartedAt.value !== null
      ? Math.max(0, now.value - stretchStartedAt.value)
      : 0
    return Math.floor((accumulatedMs.value + stretch) / 1000)
  })

  const targetSeconds = computed<number | null>(() => {
    if (mode.value === 'stopwatch') return null
    if (mode.value === 'pomodoro') {
      return pomodoroPhase.value === 'break' ? BREAK_SECONDS : FOCUS_SECONDS
    }
    return customMinutesValid(customMinutes.value) ? customMinutes.value * 60 : null
  })

  const remainingSeconds = computed(() => {
    if (targetSeconds.value === null) return displaySeconds.value
    return Math.max(0, targetSeconds.value - displaySeconds.value)
  })

  const progress = computed(() => {
    if (targetSeconds.value === null || targetSeconds.value === 0) return 0
    return Math.min(100, Math.round((displaySeconds.value / targetSeconds.value) * 100))
  })

  const label = computed(() => {
    if (mode.value === 'pomodoro') return pomodoroPhase.value === 'break' ? '休息' : '专注'
    return mode.value === 'countdown' ? '倒计时' : '正计时'
  })

  /** 当前段是否是可产生学习证据的段（休息不是）。 */
  const segmentCountsAsEvidence = computed(
    () => mode.value !== 'pomodoro' || pomodoroPhase.value === 'focus',
  )

  // ------------------------------------------------------------ ticker

  function ensureTicker() {
    if (ticker !== undefined || typeof window === 'undefined') return
    lastTickAt = Date.now()
    ticker = setInterval(() => {
      const at = Date.now()
      detectClockJump(at)
      now.value = at
      lastTickAt = at
      checkNaturalCompletion()
    }, TICK_MS)
  }

  /**
   * Visible-tick jump detection (R8-07). A regular 500ms tick whose wall clock
   * leaps by more than 5 minutes (or moves backwards) is more likely a system
   * clock change than genuine study; flag it for user confirmation instead of
   * silently recording inflated/zeroed time. Background resumes go through
   * onVisible() and are exempt because throttling/sleep legitimately gaps.
   */
  function detectClockJump(at: number) {
    if (lastTickAt === 0) return
    const delta = at - lastTickAt
    if (delta < -5_000 || delta > 5 * 60_000) {
      clockWarning.value = '检测到系统时间发生明显跳变；请核对本次计时后再记录，必要时改用手工申报。'
    }
  }

  function releaseTickerIfIdle() {
    if (!running.value && ticker !== undefined) {
      clearInterval(ticker)
      ticker = undefined
    }
  }

  /** 页面从后台回到前台：立即校正显示并检查自然结束（后台 interval 被节流）。 */
  function onVisible() {
    // Exempt from jump detection: a throttled/suspended background tab can
    // legitimately be absent for a long time.
    lastTickAt = Date.now()
    now.value = lastTickAt
    checkNaturalCompletion()
  }

  if (typeof document !== 'undefined') {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') onVisible()
    })
  }

  // ------------------------------------------------------------ lifecycle

  function beginSegment(nextPhase: PomodoroPhase) {
    segmentId.value = newSegmentId()
    pomodoroPhase.value = nextPhase
    accumulatedMs.value = 0
    stretchStartedAt.value = Date.now()
    running.value = true
    now.value = Date.now()
    ensureTicker()
  }

  /**
   * 开始（新段）或继续（暂停的当前段）。倒计时配置非法时拒绝启动。
   */
  function start(): string | null {
    if (running.value) return null
    if (mode.value === 'countdown') {
      // 输入框当前内容非法（customMinutes 仍保留上一个合法值）或存量值非法都拒绝启动。
      const invalid = customMinutesError.value !== '' || !customMinutesValid(customMinutes.value)
      if (invalid) {
        customMinutesError.value = customMinutesError.value || '倒计时长必须是 1–180 的整数分钟'
        return null
      }
    }
    if (segmentId.value && accumulatedMs.value > 0 && stretchStartedAt.value === null) {
      // 从暂停中继续：同一段、累计时长保留。
      stretchStartedAt.value = Date.now()
      running.value = true
      ensureTicker()
      return segmentId.value
    }
    beginSegment(mode.value === 'pomodoro' ? pomodoroPhase.value : 'focus')
    return segmentId.value
  }

  function pause() {
    if (!running.value) return
    accumulatedMs.value += Math.max(0, Date.now() - (stretchStartedAt.value ?? Date.now()))
    stretchStartedAt.value = null
    running.value = false
    releaseTickerIfIdle()
  }

  /** 自然结束检查：由 ticker 与 visibilitychange 调用，值取自时间戳而非显示值。 */
  function checkNaturalCompletion() {
    if (!running.value || targetSeconds.value === null) return
    const elapsed = currentElapsedSeconds()
    if (elapsed < targetSeconds.value) return
    if (mode.value === 'pomodoro') {
      if (pomodoroPhase.value === 'focus') {
        // 专注段自然结束：证据为目标秒数（休眠超时不会把证据夸大成实际墙钟）。
        completeSegment(Math.min(elapsed, FOCUS_SECONDS))
        // 经典番茄钟节奏：休息自动开始；下一段专注仍需用户显式开始。
        cycles.value += 1
        beginSegment('break')
      } else {
        // 休息段自然结束：不产生证据，回到专注段等待用户开始。
        // 清空累计值，否则下一次开始前的显示会扣掉休息秒数（R8-06）。
        accumulatedMs.value = 0
        stretchStartedAt.value = null
        running.value = false
        pomodoroPhase.value = 'focus'
        segmentId.value = ''
        releaseTickerIfIdle()
      }
    } else {
      completeSegment(Math.min(elapsed, targetSeconds.value))
    }
  }

  function endStretch() {
    accumulatedMs.value = currentElapsedMs()
    stretchStartedAt.value = null
    running.value = false
    releaseTickerIfIdle()
  }

  /**
   * 结束当前段并生成证据（pomodoro 专注段/倒计时/正计时）；休息段只结束。
   * 手动结束时证据为实际经过的整数秒（不超过后端 86400 上限）。
   */
  function endSegment(): FocusEvidence | null {
    if (!segmentId.value) return null
    const seconds = Math.min(currentElapsedSeconds(), EVIDENCE_MAX_SECONDS)
    const wasBreak = mode.value === 'pomodoro' && pomodoroPhase.value === 'break'
    const finishedId = segmentId.value
    endStretch()
    segmentId.value = ''
    if (wasBreak) {
      pomodoroPhase.value = 'focus'
      accumulatedMs.value = 0
      return null
    }
    if (seconds <= 0) return null
    // Never overwrite evidence that is being submitted (R8-05); the newer
    // segment is discarded from the pending slot but still counted as time
    // only if the user explicitly records it manually later.
    if (lockedSegmentId.value && evidence.value?.segmentId === lockedSegmentId.value) {
      return null
    }
    evidence.value = {
      segmentId: finishedId,
      mode: mode.value,
      phase: mode.value === 'pomodoro' ? 'focus' : null,
      seconds,
      finishedAt: Date.now(),
    }
    return evidence.value
  }

  function completeSegment(seconds: number) {
    const finishedId = segmentId.value
    endStretch()
    segmentId.value = ''
    if (seconds <= 0) return
    if (lockedSegmentId.value && evidence.value?.segmentId === lockedSegmentId.value) {
      return
    }
    evidence.value = {
      segmentId: finishedId,
      mode: mode.value,
      phase: mode.value === 'pomodoro' ? 'focus' : null,
      seconds,
      finishedAt: Date.now(),
    }
  }

  /**
   * 丢弃当前段（不产生证据）。已结束的待使用证据保留，直到被消费或显式丢弃。
   */
  function reset() {
    endStretch()
    segmentId.value = ''
    accumulatedMs.value = 0
    if (mode.value === 'pomodoro') pomodoroPhase.value = 'focus'
  }

  function switchMode(next: FocusMode) {
    reset()
    mode.value = next
  }

  function skipBreak() {
    if (mode.value !== 'pomodoro' || pomodoroPhase.value !== 'break') return
    running.value = false
    stretchStartedAt.value = null
    accumulatedMs.value = 0
    segmentId.value = ''
    pomodoroPhase.value = 'focus'
    releaseTickerIfIdle()
  }

  // ------------------------------------------------------------ evidence

  /**
   * 消费证据：只有 segmentId 匹配且尚未消费时成功一次；失败/不匹配返回 null。
   * 任务完成回执成功后调用（F11：失败保留，成功仅消费一次）。
   */
  function consumeEvidence(id: string): FocusEvidence | null {
    const current = evidence.value
    if (!current || current.segmentId !== id) return null
    if (consumedSegmentIds.value.includes(id)) return null
    consumedSegmentIds.value = [...consumedSegmentIds.value.slice(-CONSUMED_HISTORY + 1), id]
    evidence.value = null
    return current
  }

  /** 用户显式丢弃待使用证据（与任务无关地放弃这段计时）。 */
  function discardEvidence() {
    if (lockedSegmentId.value) return // cannot discard while submitting
    evidence.value = null
  }

  function lockEvidence(id: string) {
    if (evidence.value?.segmentId === id) lockedSegmentId.value = id
  }

  function unlockEvidence(id: string) {
    if (lockedSegmentId.value === id) lockedSegmentId.value = ''
  }

  // ------------------------------------------------------------ input

  function customMinutesValid(value: number): boolean {
    return (
      typeof value === 'number' &&
      Number.isFinite(value) &&
      Number.isInteger(value) &&
      value >= CUSTOM_MINUTES_MIN &&
      value <= CUSTOM_MINUTES_MAX
    )
  }

  function setCustomMinutes(value: number) {
    if (value === null || value === undefined || (typeof value === 'number' && !Number.isFinite(value))) {
      customMinutesError.value = '请输入 1–180 的整数分钟'
      return
    }
    if (!Number.isInteger(value) || value < CUSTOM_MINUTES_MIN || value > CUSTOM_MINUTES_MAX) {
      customMinutesError.value = '倒计时长必须是 1–180 的整数分钟'
      return
    }
    customMinutesError.value = ''
    customMinutes.value = value
  }

  // ------------------------------------------------------------ persistence

  function storageKey(userId: string): string {
    return `studyweave.focus.v1.${userId}`
  }

  function save() {
    if (suppressSaveUntilFlush) return
    if (typeof sessionStorage === 'undefined') return
    if (!loadedKey || !ownerUserId) return
    // Identity changed but load() has not run yet (or its watcher is still
    // flushing): do not write this state under the new account.
    if ((session.profile?.user_id ?? '') !== ownerUserId) return
    const payload: PersistedFocus = {
      v: 1,
      mode: mode.value,
      phase: pomodoroPhase.value,
      running: running.value,
      segmentId: segmentId.value,
      stretchStartedAt: stretchStartedAt.value,
      accumulatedMs: accumulatedMs.value,
      customMinutes: customMinutes.value,
      cycles: cycles.value,
      evidence: evidence.value,
      savedAt: Date.now(),
    }
    try {
      sessionStorage.setItem(loadedKey, JSON.stringify(payload))
    } catch {
      // 存储满/禁用时计时功能不受影响，只是刷新后不能恢复。
    }
  }

  function resetState() {
    running.value = false
    stretchStartedAt.value = null
    segmentId.value = ''
    accumulatedMs.value = 0
    pomodoroPhase.value = 'focus'
    cycles.value = 0
    evidence.value = null
    releaseTickerIfIdle()
  }

  /**
   * R8-04: switching identity must FIRST discard the previous account's
   * in-memory segment/evidence/ticker, even when the new account has no stored
   * timer. Otherwise A's state survives into B and the save watcher can write
   * it under B's key.
   */
  function load(key: string, userId: string) {
    resetState()
    loadedKey = key
    ownerUserId = userId
    // Assignments below (and resetState) flush in the next microtask; skip
    // that echo save so switching to an account with no stored timer leaves
    // its storage empty until the user actually changes something.
    suppressSaveUntilFlush = true
    void nextTick(() => {
      suppressSaveUntilFlush = false
    })
    if (typeof sessionStorage === 'undefined') return
    try {
      const raw = sessionStorage.getItem(key)
      if (!raw) return
      const data = JSON.parse(raw) as PersistedFocus
      if (data.v !== 1) return
      mode.value = data.mode
      pomodoroPhase.value = data.phase
      segmentId.value = data.segmentId
      stretchStartedAt.value = data.stretchStartedAt
      accumulatedMs.value = data.accumulatedMs
      customMinutes.value = data.customMinutes
      cycles.value = data.cycles
      evidence.value = data.evidence
      // 刷新前在计时：wall clock 继续累积（诚实的时间经过），interval 重挂。
      running.value = data.running && data.segmentId !== '' && data.stretchStartedAt !== null
      if (running.value) ensureTicker()
      now.value = Date.now()
    } catch {
      // 损坏的存储当空处理。
    }
  }

  // 账号隔离：跟随会话身份加载/清理；登出、会话过期或直接切换 profile 时
  // 都先清除旧账号状态。
  watch(
    () => session.profile?.user_id ?? '',
    (userId, previous) => {
      if (!userId) {
        if (previous) clearForSignOut()
        return
      }
      const key = storageKey(userId)
      if (key === loadedKey) return
      load(key, userId)
    },
    { immediate: true },
  )

  watch(
    () => session.status,
    (status) => {
      if (status === 'anonymous') clearForSignOut()
    },
  )

  function clearForSignOut() {
    if (typeof sessionStorage !== 'undefined') {
      try {
        if (loadedKey) sessionStorage.removeItem(loadedKey)
        sessionStorage.removeItem(storageKey('anonymous'))
      } catch {
        // ignore
      }
    }
    loadedKey = ''
    ownerUserId = ''
    running.value = false
    stretchStartedAt.value = null
    segmentId.value = ''
    accumulatedMs.value = 0
    pomodoroPhase.value = 'focus'
    cycles.value = 0
    evidence.value = null
    releaseTickerIfIdle()
  }

  watch(
    [mode, pomodoroPhase, running, segmentId, stretchStartedAt, accumulatedMs, customMinutes, cycles, evidence],
    save,
    { deep: true },
  )

  return {
    mode,
    pomodoroPhase,
    running,
    segmentId,
    customMinutes,
    customMinutesError,
    cycles,
    evidence,
    clockWarning,
    now,
    displaySeconds,
    targetSeconds,
    remainingSeconds,
    progress,
    label,
    segmentCountsAsEvidence,
    currentElapsedSeconds,
    start,
    pause,
    endSegment,
    reset,
    switchMode,
    skipBreak,
    consumeEvidence,
    discardEvidence,
    lockEvidence,
    unlockEvidence,
    setCustomMinutes,
    clearForSignOut,
  }
})
