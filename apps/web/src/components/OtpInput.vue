<script setup lang="ts">
import { nextTick, onMounted, ref, watch } from 'vue'

/**
 * Six-cell OTP input: types one digit per cell, advances automatically, accepts
 * a pasted code, and exposes the joined value through v-model.
 */
const props = defineProps<{
  modelValue: string
  length?: number
  disabled?: boolean
  invalid?: boolean
}>()

const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const size = props.length ?? 6
const cells = ref<string[]>(Array(size).fill(''))
const inputs = ref<HTMLInputElement[]>([])

onMounted(() => {
  inputs.value[0]?.focus()
})

watch(
  () => props.modelValue,
  (value) => {
    const next = (value ?? '').replace(/\D/g, '').slice(0, size)
    if (next !== cells.value.join('')) {
      cells.value = Array.from({ length: size }, (_, i) => next[i] ?? '')
    }
  },
)

function emitValue() {
  emit('update:modelValue', cells.value.join(''))
}

function onInput(index: number, event: Event) {
  const input = event.target as HTMLInputElement
  const digit = input.value.replace(/\D/g, '').slice(-1)
  cells.value[index] = digit
  input.value = digit
  if (digit && index < size - 1) {
    nextTick(() => inputs.value[index + 1]?.focus())
  }
  emitValue()
}

function onKeydown(index: number, event: KeyboardEvent) {
  if (event.key === 'Backspace' && !cells.value[index] && index > 0) {
    nextTick(() => inputs.value[index - 1]?.focus())
  }
}

function onPaste(event: ClipboardEvent) {
  const text = event.clipboardData?.getData('text') ?? ''
  const digits = text.replace(/\D/g, '').slice(0, size)
  if (!digits) return
  event.preventDefault()
  cells.value = Array.from({ length: size }, (_, i) => digits[i] ?? '')
  emitValue()
  nextTick(() => inputs.value[Math.min(digits.length, size - 1)]?.focus())
}
</script>

<template>
  <div class="otp" :class="{ 'otp-invalid': invalid }" @paste="onPaste">
    <input
      v-for="(_, index) in size"
      :key="index"
      :ref="(el) => { if (el) inputs[index] = el as HTMLInputElement }"
      class="otp-cell"
      type="text"
      inputmode="numeric"
      autocomplete="one-time-code"
      maxlength="1"
      :value="cells[index]"
      :disabled="disabled"
      :aria-label="`验证码第 ${index + 1} 位`"
      @input="onInput(index, $event)"
      @keydown="onKeydown(index, $event)"
    />
  </div>
</template>
