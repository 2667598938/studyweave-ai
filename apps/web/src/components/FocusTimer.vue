<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'

/**
 * 专注计时器：番茄钟（25 分钟 + 5 分钟休息）、自定义倒计时、正计时。
 *
 * 只做计时与提醒，不自动写入任何学习记录——把这段专注归到哪个任务，由用户在
 * 「记录完成」里确认，避免计时器替用户编造学习证据。
 */
type Mode = 'pomodoro' | 'countdown' | 'stopwatch'

const props = defineProps<{ disabled?: boolean }>()
const emit = defineEmits<{ finished: [seconds: number]; tick: [seconds: number] }>()

const FOCUS_SECONDS = 25 * 60
const BREAK_SECONDS = 5 * 60

const mode = ref<Mode>('pomodoro')
const running = ref(false)
const elapsed = ref(0) // seconds counted up (stopwatch) or consumed (pomodoro/countdown)
const target = ref(FOCUS_SECONDS)
const customMinutes = ref(45)
const onBreak = ref(false)
const finishedSeconds = ref(0)
let ticker: number | undefined

const remaining = computed(() => {
  if (mode.value === 'stopwatch') return elapsed.value
  return Math.max(0, target.value - elapsed.value)
})

const display = computed(() => {
  const total = mode.value === 'stopwatch' ? elapsed.value : remaining.value
  const minutes = Math.floor(total / 60)
  const seconds = total % 60
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
})

const progress = computed(() => {
  if (mode.value === 'stopwatch' || target.value === 0) return 0
  return Math.min(100, Math.round((elapsed.value / target.value) * 100))
})

const label = computed(() => {
  if (mode.value === 'pomodoro') return onBreak.value ? '休息' : '专注'
  return mode.value === 'countdown' ? '倒计时' : '正计时'
})

function start() {
  if (running.value) return
  if (mode.value === 'countdown') target.value = Math.max(1, customMinutes.value) * 60
  if (mode.value === 'pomodoro' && elapsed.value === 0) target.value = onBreak.value ? BREAK_SECONDS : FOCUS_SECONDS
  running.value = true
  ticker = window.setInterval(() => {
    elapsed.value += 1
    emit('tick', elapsed.value)
    if (mode.value !== 'stopwatch' && elapsed.value >= target.value) {
      stop(true)
    }
  }, 1000)
}

function stop(finished = false) {
  running.value = false
  window.clearInterval(ticker)
  ticker = undefined
  emit('tick', elapsed.value)
  if (finished) {
    finishedSeconds.value = elapsed.value
    emit('finished', elapsed.value)
  }
}

function reset() {
  stop()
  elapsed.value = 0
  onBreak.value = false
  finishedSeconds.value = 0
  if (mode.value === 'pomodoro') target.value = FOCUS_SECONDS
}

function switchMode(next: Mode) {
  stop()
  mode.value = next
  elapsed.value = 0
  onBreak.value = false
  if (next === 'pomodoro') target.value = FOCUS_SECONDS
  if (next === 'countdown') target.value = Math.max(1, customMinutes.value) * 60
}

watch(customMinutes, (value) => {
  if (mode.value === 'countdown' && !running.value) target.value = Math.max(1, value) * 60
})

onBeforeUnmount(() => window.clearInterval(ticker))
</script>

<template>
  <div class="timer">
    <div class="timer-modes" role="tablist" aria-label="计时模式">
      <button
        v-for="item in (['pomodoro', 'countdown', 'stopwatch'] as Mode[])"
        :key="item"
        class="timer-mode"
        :class="{ active: mode === item }"
        type="button"
        role="tab"
        :aria-selected="mode === item"
        :disabled="props.disabled"
        @click="switchMode(item)"
      >
        {{ item === 'pomodoro' ? '番茄钟' : item === 'countdown' ? '倒计时' : '正计时' }}
      </button>
    </div>

    <p class="timer-label">{{ label }}{{ mode === 'pomodoro' ? '（25 分钟 + 5 分钟休息）' : '' }}</p>
    <p class="timer-display" role="timer" aria-live="off">{{ display }}</p>

    <div class="timer-track" aria-hidden="true">
      <span class="timer-fill" :style="{ width: progress + '%' }"></span>
    </div>

    <label v-if="mode === 'countdown'" class="timer-custom">
      <span class="field-label">倒计时长（分钟）</span>
      <input v-model.number="customMinutes" class="input" type="number" min="1" max="180" :disabled="running" />
    </label>

    <div class="timer-actions">
      <button v-if="!running" class="btn btn-primary" type="button" :disabled="props.disabled" @click="start">
        开始
      </button>
      <button v-else class="btn btn-ghost" type="button" @click="stop()">暂停</button>
      <button class="btn btn-ghost" type="button" :disabled="props.disabled || (elapsed === 0 && !running)" @click="reset">
        重置
      </button>
    </div>

    <p v-if="finishedSeconds > 0" class="timer-finished">
      本段{{ label }}结束：{{ Math.round(finishedSeconds / 60) }} 分钟。可在任务上点「记录完成」写入这段专注。
    </p>
    <p v-else class="timer-note">
      计时器不会自动写入学习记录；完成时请把它归到具体任务，作为真实专注证据。
    </p>
  </div>
</template>
