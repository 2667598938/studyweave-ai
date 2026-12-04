<script setup lang="ts">
/**
 * One panel for every non-content state a view can be in: loading, error,
 * empty, success and disabled. Views never fake data to fill the gap — they
 * render this instead.
 */
defineProps<{
  state: 'loading' | 'error' | 'empty' | 'success' | 'disabled'
  title?: string
  message?: string
}>()

defineEmits<{ retry: [] }>()

const defaults: Record<string, string> = {
  loading: '正在加载…',
  error: '加载失败',
  empty: '这里还没有内容',
  success: '已完成',
  disabled: '该功能尚未开放',
}
</script>

<template>
  <div class="state-panel" :class="`state-${state}`" role="status">
    <span v-if="state === 'loading'" class="spinner" aria-hidden="true"></span>
    <span v-else class="state-dot" aria-hidden="true"></span>
    <div class="state-body">
      <p class="state-title">{{ title ?? defaults[state] }}</p>
      <p v-if="message" class="state-message">{{ message }}</p>
      <button
        v-if="state === 'error'"
        class="btn btn-ghost btn-sm"
        type="button"
        @click="$emit('retry')"
      >
        重试
      </button>
    </div>
  </div>
</template>
