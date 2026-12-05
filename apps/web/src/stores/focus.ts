import { defineStore } from 'pinia'
import { computed, nextTick, onScopeDispose, ref, watch } from 'vue'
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
 *  - 时长由当前页面的单调时钟推导。新页面恢复最后保存的时长，未核验间隔须单独处理。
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
const CHECKPOINT_INTERVAL_MS = 5_000
const CLOCK_DRIFT_MS = 5_000
const CONSUMED_HISTORY = 20

interface ClockSample {
  wall: number
  monotonic: number
  origin: number
}

interface PersistedState {
  mode: FocusMode
  phase: PomodoroPhase
  running: boolean
  segmentId: string
  customMinutes: number
  cycles: number
  evidence: FocusEvidence | null
}

type PersistedFocus = PersistedState & (
  | { v: 1; accumulatedMs: number }
  | { v: 2; elapsedMs: number; checkpoint: ClockSample; documentId: string; needsClockReview: boolean }
)

function readClock(): ClockSample {
  return { monotonic: performance.now(), origin: performance.timeOrigin, wall: Date.now() }
}

/** Compare clocks within a document to detect drift without using wall time as elapsed time. */
function matchingElapsed(previous: ClockSample, current: ClockSample): number | null {
  const elapsed = current.origin - previous.origin + current.monotonic - previous.monotonic
  const wallElapsed = current.wall - previous.wall
  return Number.isFinite(elapsed) && elapsed >= 0 && wallElapsed >= 0
    && Math.abs(wallElapsed - elapsed) <= CLOCK_DRIFT_MS ? elapsed : null
}

function newSegmentId(): string {
  const cryptoObj = typeof crypto !== 'undefined' ? crypto : undefined
  if (cryptoObj?.randomUUID) return cryptoObj.randomUUID()
  return `seg-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
}

const documentId = newSegmentId()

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
  const needsClockReview = ref(false)
  const clockWarning = computed(() => needsClockReview.value
    ? '检测到时钟变化或未能核验恢复间隔。请确认当前显示的时长，未核验的间隔未计入。'
    : '')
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
  const now = ref(performance.now())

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
  let lastSample: ClockSample | null = null
  let lastCheckpointAt = 0

  // ------------------------------------------------------------ elapsed

  const currentElapsedMs = (at = performance.now()): number => {
    const stretch = running.value && stretchStartedAt.value !== null
      ? Math.max(0, at - stretchStartedAt.value)
      : 0
    return accumulatedMs.value + stretch
  }

  /** 精确整数秒（不依赖显示刷新，供证据与测试使用）。 */
  const currentElapsedSeconds = (): number => Math.floor(currentElapsedMs() / 1000)

  const targetSeconds = computed<number | null>(() => {
    if (mode.value === 'stopwatch') return null
    if (mode.value === 'pomodoro') {
      return pomodoroPhase.value === 'break' ? BREAK_SECONDS : FOCUS_SECONDS
    }
    return customMinutesValid(customMinutes.value) ? customMinutes.value * 60 : null
  })
  const displaySeconds = computed(() => Math.min(
    Math.floor(currentElapsedMs(now.value) / 1000), targetSeconds.value ?? EVIDENCE_MAX_SECONDS,
  ))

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
    ticker = setInterval(() => {
      const sample = observeClock()
      checkNaturalCompletion(sample)
      if (sample.monotonic - lastCheckpointAt >= CHECKPOINT_INTERVAL_MS) save()
    }, TICK_MS)
  }

  function observeClock(): ClockSample {
    const sample = readClock()
    if (running.value) {
      if (lastSample && matchingElapsed(lastSample, sample) === null) needsClockReview.value = true
      lastSample = sample
    }
    now.value = sample.monotonic
    return sample
  }

  function releaseTickerIfIdle() {
    if (!running.value && ticker !== undefined) {
      clearInterval(ticker)
      ticker = undefined
    }
  }

  function onVisibilityChange() {
    if (!running.value) return
    if (document.visibilityState === 'visible') checkNaturalCompletion(observeClock())
    save()
  }

  if (typeof document !== 'undefined') {
    document.addEventListener('visibilitychange', onVisibilityChange)
    window.addEventListener('pagehide', save)
    onScopeDispose(() => {
      document.removeEventListener('visibilitychange', onVisibilityChange)
      window.removeEventListener('pagehide', save)
      if (ticker !== undefined) clearInterval(ticker)
    })
  }

  // ------------------------------------------------------------ lifecycle

  function beginSegment(nextPhase: PomodoroPhase) {
    segmentId.value = newSegmentId()
    pomodoroPhase.value = nextPhase
    accumulatedMs.value = 0
    needsClockReview.value = false
    resumeStretch(readClock())
  }

  function resumeStretch(sample: ClockSample) {
    stretchStartedAt.value = sample.monotonic
    lastSample = sample
    running.value = true
    now.value = sample.monotonic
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
    if (segmentId.value && stretchStartedAt.value === null) {
      // 从暂停中继续：同一段、累计时长保留。
      resumeStretch(readClock())
      checkNaturalCompletion(observeClock())
      return segmentId.value
    }
    beginSegment(mode.value === 'pomodoro' ? pomodoroPhase.value : 'focus')
    return segmentId.value
  }

  function pause() {
    if (!running.value) return
    const sample = observeClock()
    const current = segmentId.value
    checkNaturalCompletion(sample)
    if (current === segmentId.value) endStretch(sample)
  }

  /** 自然结束检查：由 ticker 与 visibilitychange 调用，值取自时间戳而非显示值。 */
  function checkNaturalCompletion(sample: ClockSample) {
    if (!running.value || targetSeconds.value === null || needsClockReview.value) return
    const elapsedMs = currentElapsedMs(sample.monotonic)
    const target = targetSeconds.value
    if (elapsedMs < target * 1000) return
    if (mode.value === 'pomodoro') {
      if (pomodoroPhase.value === 'focus') {
        completeSegment(FOCUS_SECONDS, sample)
        cycles.value += 1
        pomodoroPhase.value = 'break'
        accumulatedMs.value = 0
      } else {
        skipBreak()
      }
    } else {
      completeSegment(target, sample)
    }
  }

  function endStretch(sample = readClock()) {
    const limitMs = (targetSeconds.value ?? EVIDENCE_MAX_SECONDS) * 1000
    accumulatedMs.value = Math.min(currentElapsedMs(sample.monotonic), limitMs)
    stretchStartedAt.value = null
    lastSample = null
    now.value = sample.monotonic
    running.value = false
    releaseTickerIfIdle()
  }

  function confirmClock() {
    const sample = observeClock()
    needsClockReview.value = false
    checkNaturalCompletion(sample)
  }

  /**
   * 结束当前段并生成证据（pomodoro 专注段/倒计时/正计时）；休息段只结束。
   * 手动结束时证据为实际经过的整数秒（不超过后端 86400 上限）。
   */
  function endSegment(): FocusEvidence | null {
    if (!segmentId.value) return null
    const sample = observeClock()
    const wasBreak = mode.value === 'pomodoro' && pomodoroPhase.value === 'break'
    const finishedId = segmentId.value
    endStretch(sample)
    if (needsClockReview.value && !wasBreak) return null
    const seconds = Math.floor(accumulatedMs.value / 1000)
    segmentId.value = ''
    if (wasBreak) {
      pomodoroPhase.value = 'focus'
      accumulatedMs.value = 0
      needsClockReview.value = false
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
      finishedAt: sample.wall,
    }
    return evidence.value
  }

  function completeSegment(seconds: number, sample: ClockSample) {
    const finishedId = segmentId.value
    endStretch(sample)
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
      finishedAt: sample.wall,
    }
  }

  /**
   * 丢弃当前段（不产生证据）。已结束的待使用证据保留，直到被消费或显式丢弃。
   */
  function reset() {
    endStretch()
    segmentId.value = ''
    accumulatedMs.value = 0
    needsClockReview.value = false
    if (mode.value === 'pomodoro') pomodoroPhase.value = 'focus'
  }

  function switchMode(next: FocusMode) {
    reset()
    mode.value = next
  }

  function skipBreak() {
    if (mode.value !== 'pomodoro' || pomodoroPhase.value !== 'break') return
    reset()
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
    const checkpoint = observeClock()
    const payload: PersistedFocus = {
      v: 2,
      mode: mode.value,
      phase: pomodoroPhase.value,
      running: running.value,
      segmentId: segmentId.value,
      elapsedMs: currentElapsedMs(checkpoint.monotonic),
      customMinutes: customMinutes.value,
      cycles: cycles.value,
      evidence: evidence.value,
      checkpoint,
      documentId,
      needsClockReview: needsClockReview.value,
    }
    lastCheckpointAt = checkpoint.monotonic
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
    needsClockReview.value = false
    lockedSegmentId.value = ''
    consumedSegmentIds.value = []
    lastSample = null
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
      if (data.v !== 1 && data.v !== 2) return
      const elapsedMs = data.v === 1 ? data.accumulatedMs : data.elapsedMs
      if (!Number.isFinite(elapsedMs) || elapsedMs < 0) return
      const sample = readClock()
      mode.value = data.mode
      pomodoroPhase.value = data.phase
      segmentId.value = data.segmentId
      accumulatedMs.value = elapsedMs
      customMinutes.value = data.customMinutes
      cycles.value = data.cycles
      evidence.value = data.evidence
      needsClockReview.value = data.v === 2 && data.needsClockReview === true
      now.value = sample.monotonic
      lastCheckpointAt = sample.monotonic
      if (data.running && data.segmentId) {
        const recovered = data.v === 2 && data.documentId === documentId && data.checkpoint
          ? matchingElapsed(data.checkpoint, sample)
          : null
        if (recovered === null) needsClockReview.value = true
        else accumulatedMs.value += recovered
        resumeStretch(sample)
        checkNaturalCompletion(sample)
        // Persist the validated outcome of this recovery once the identity flush finishes.
        void nextTick(save)
      }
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
    resetState()
  }

  watch(
    [mode, pomodoroPhase, running, segmentId, stretchStartedAt, accumulatedMs,
      customMinutes, cycles, evidence, needsClockReview],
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
    evidenceLocked: computed(() => lockedSegmentId.value !== ''),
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
    confirmClock,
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
