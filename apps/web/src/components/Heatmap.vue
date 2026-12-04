<script setup lang="ts">
import { computed } from 'vue'
import type { HeatmapCell } from '../api/plan'

/**
 * 28-day activity strip. Colour is derived from the real completed-task count,
 * never from a placeholder, so an inactive month looks inactive.
 */
const props = defineProps<{ cells: HeatmapCell[] }>()

const levels = computed(() =>
  props.cells.map((cell) => {
    if (cell.completed_tasks === 0) return 0
    if (cell.completed_tasks === 1) return 1
    if (cell.completed_tasks <= 3) return 2
    return 3
  }),
)

function label(cell: HeatmapCell, index: number): string {
  const weekday = ['日', '一', '二', '三', '四', '五', '六'][new Date(`${cell.date}T00:00:00Z`).getUTCDay()]
  return `${cell.date}（周${weekday}）· 完成 ${cell.completed_tasks} 项 · 专注 ${cell.minutes} 分钟`
}

const levelLabels = ['无记录', '1 项', '2–3 项', '4 项以上']
</script>

<template>
  <div class="heatmap">
    <div class="heatmap-grid" role="img" aria-label="最近 28 天学习热力图">
      <div
        v-for="(cell, index) in cells"
        :key="cell.date"
        class="heatmap-cell"
        :class="`level-${levels[index]}`"
        :title="label(cell, index)"
      >
        <span class="heatmap-day">{{ Number(cell.date.slice(8)) }}</span>
      </div>
    </div>
    <div class="heatmap-legend">
      <span class="legend-label">少</span>
      <span v-for="level in 4" :key="level" class="legend-cell" :class="`level-${level - 1}`"></span>
      <span class="legend-label">多</span>
      <span class="legend-hint">{{ levelLabels[3] }}为最深色</span>
    </div>
  </div>
</template>
