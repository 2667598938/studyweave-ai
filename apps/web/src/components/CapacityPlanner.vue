<script setup lang="ts">
import { computed, ref } from 'vue'
import {
  buildCapacityRequest,
  createDayDrafts,
  MAX_CAPACITY_PREVIEW_DAYS,
  type CapacityWeekResult,
  type DayDraft,
  type DayKind,
} from '../api/capacity'
import { usePlanStore } from '../stores/plan'

/**
 * PLAN-03 容量测算工作台（只读）。
 *
 * 用户显式提供每天的可用时段、固定占用与上限；Core 返回确定性净容量和
 * 冲突。这里不自动生成日程、不持久化计划，也不把“未知”显示成 0 容量。
 */
const plan = usePlanStore()
const props = defineProps<{ defaultDate: string }>()

const startDate = ref(props.defaultDate)
const dayCount = ref(3)
const rows = ref<DayDraft[]>(createDayDrafts(startDate.value, dayCount.value))
const weeklyLimit = ref<number | null>(600)
const requestedMinutes = ref(300)
const result = ref<CapacityWeekResult | null>(null)
const localError = ref('')

const kinds: { value: DayKind; label: string }[] = [
  { value: 'unknown', label: '未知（未提供时段/预算）' },
  { value: 'zero', label: '明确为 0' },
  { value: 'windows', label: '有可用时段' },
]

function rebuildRows() {
  if (!startDate.value) return
  dayCount.value = Math.min(MAX_CAPACITY_PREVIEW_DAYS, Math.max(1, Math.trunc(dayCount.value)))
  rows.value = createDayDrafts(startDate.value, dayCount.value)
  result.value = null
}

function setKind(row: DayDraft, kind: DayKind) {
  row.kind = kind
  result.value = null
}

const totalKnown = computed(() => result.value?.net_minutes ?? 0)

async function submit() {
  localError.value = ''
  if (!startDate.value) {
    localError.value = '请选择开始日期。'
    return
  }
  if (!Number.isInteger(requestedMinutes.value) || requestedMinutes.value < 0) {
    localError.value = '请求安排分钟必须是非负整数。'
    return
  }
  const request = buildCapacityRequest(rows.value, weeklyLimit.value, requestedMinutes.value)
  const preview = await plan.previewCapacity(request)
  if (preview) result.value = preview
}

function formatMinutes(value: number): string {
  const hours = Math.floor(value / 60)
  const minutes = value % 60
  if (hours === 0) return `${minutes} 分钟`
  return minutes === 0 ? `${hours} 小时` : `${hours} 小时 ${minutes} 分`
}
</script>

<template>
  <section class="card capacity">
    <div class="card-head">
      <div>
        <h2>容量测算</h2>
        <p class="muted">只计算你明确提供的时间约束，不自动排课、不保存计划。</p>
      </div>
    </div>

    <div class="form form-grid capacity-base">
      <label class="field">
        <span class="field-label">开始日期</span>
        <input v-model="startDate" class="input" type="date" @change="rebuildRows" />
      </label>
      <label class="field">
        <span class="field-label">天数（连续日期）</span>
        <input
          v-model.number="dayCount"
          class="input"
          type="number"
          min="1"
          :max="MAX_CAPACITY_PREVIEW_DAYS"
          @change="rebuildRows"
        />
      </label>
      <label class="field">
        <span class="field-label">每周净上限（分钟，可空）</span>
        <input v-model.number="weeklyLimit" class="input" type="number" min="0" max="10080" />
        <small class="muted">从开始日期每 7 天为一周，最后不足 7 天也适用。</small>
      </label>
      <label class="field">
        <span class="field-label">拟安排任务（分钟）</span>
        <input v-model.number="requestedMinutes" class="input" type="number" min="0" />
      </label>
    </div>

    <div class="capacity-days">
      <article v-for="row in rows" :key="row.date" class="capacity-day">
        <header class="capacity-day-head">
          <strong>{{ row.date }}</strong>
          <select
            class="input"
            :value="row.kind"
            @change="setKind(row, ($event.target as HTMLSelectElement).value as DayKind)"
          >
            <option v-for="kind in kinds" :key="kind.value" :value="kind.value">
              {{ kind.label }}
            </option>
          </select>
        </header>

        <div v-if="row.kind === 'windows'" class="capacity-intervals">
          <label class="field">
            <span class="field-label">可用开始</span>
            <input v-model="row.start" class="input" type="time" />
          </label>
          <label class="field">
            <span class="field-label">可用结束（早于开始表示跨午夜）</span>
            <input v-model="row.end" class="input" type="time" />
          </label>
          <label class="field checkbox-field">
            <input v-model="row.hasOccupancy" type="checkbox" />
            <span>有固定占用</span>
          </label>
          <template v-if="row.hasOccupancy">
            <label class="field">
              <span class="field-label">占用开始</span>
              <input v-model="row.occupiedStart" class="input" type="time" />
            </label>
            <label class="field">
              <span class="field-label">占用结束</span>
              <input v-model="row.occupiedEnd" class="input" type="time" />
            </label>
          </template>
        </div>
        <p v-else-if="row.kind === 'zero'" class="muted">该日明确为 0 分钟可用。</p>
        <p v-else class="muted">未知不等于 0：该日不会被假定为全天可用。</p>

        <label class="field capacity-limit">
          <span class="field-label">当日净上限（分钟，可空）</span>
          <input
            v-model.number="row.dailyLimit"
            class="input"
            type="number"
            min="0"
            max="1440"
            placeholder="不设上限"
          />
        </label>
      </article>
    </div>

    <div class="form-actions">
      <button
        class="btn btn-primary"
        type="button"
        :disabled="plan.pendingAction === 'capacityPreview'"
        @click="submit"
      >
        {{ plan.pendingAction === 'capacityPreview' ? '正在测算…' : '计算净容量' }}
      </button>
    </div>

    <StatePanel v-if="localError" state="error" :message="localError" @retry="localError = ''" />

    <div v-if="result" class="capacity-result">
      <div class="stat-row">
        <article class="stat-card">
          <p class="stat-value">{{ formatMinutes(totalKnown) }}</p>
          <p class="stat-label">{{ result.complete ? '净可用容量' : '已知容量下界' }}</p>
        </article>
        <article class="stat-card">
          <p class="stat-value">{{ formatMinutes(result.requested_minutes) }}</p>
          <p class="stat-label">拟安排</p>
        </article>
        <article class="stat-card">
          <p class="stat-value">{{ formatMinutes(result.unscheduled_minutes) }}</p>
          <p class="stat-label">未排分钟</p>
        </article>
      </div>

      <p v-if="!result.complete" class="capacity-warning" role="status">
        有 {{ result.unknown_dates.length }} 天容量未知；以上仅为已知下界，不能据此判定一定排不下。
      </p>

      <ul v-if="(result.weeks?.length ?? 0) > 1" class="capacity-day-results" aria-label="分周净容量">
        <li v-for="week in result.weeks" :key="week.from">
          <span>{{ week.from }} 至 {{ week.to }}</span>
          <span>{{ week.complete ? '净可用' : '已知下界' }} {{ formatMinutes(week.net_minutes) }}</span>
        </li>
      </ul>

      <ul class="capacity-day-results">
        <li v-for="day in result.days" :key="day.date">
          <span>{{ day.date }}</span>
          <span v-if="day.unknown" class="muted">未知</span>
          <span v-else>
            可用 {{ formatMinutes(day.net_minutes) }}
            <template v-if="day.concrete_windows">
              （窗口 {{ formatMinutes(day.gross_available_minutes) }} · 占用
              {{ formatMinutes(day.occupied_minutes) }}）
            </template>
          </span>
        </li>
      </ul>

      <ul v-if="result.conflicts.length" class="capacity-conflicts">
        <li v-for="conflict in result.conflicts" :key="conflict">{{ conflict }}</li>
      </ul>
    </div>
  </section>
</template>
