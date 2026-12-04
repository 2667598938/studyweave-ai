<script setup lang="ts">
import { computed, onMounted, watch } from 'vue'
import { RouterLink } from 'vue-router'
import StatePanel from '../components/StatePanel.vue'
import { useHealthStore } from '../stores/health'
import { usePlanStore } from '../stores/plan'
import { useSessionStore } from '../stores/session'

const session = useSessionStore()
const plan = usePlanStore()
const health = useHealthStore()

onMounted(() => {
  if (session.authenticated) plan.refresh()
  else health.refresh()
})

watch(
  () => session.status,
  (status) => {
    if (status === 'authenticated') plan.refresh()
    else plan.reset()
  },
)

const stats = computed(() => plan.overview?.stats ?? null)
const today = computed(() => plan.overview?.today ?? null)
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 12) return '早上好'
  if (hour < 18) return '下午好'
  return '晚上好'
})
</script>

<template>
  <div class="page">
    <!-- Guest landing -->
    <template v-if="!session.authenticated">
      <section class="hero">
        <p class="eyebrow">为考研长周期学习而做</p>
        <h1 class="hero-title">把每一天的复习，<br />织成一张看得见的网。</h1>
        <p class="hero-sub">
          目标建档、每日任务、专注记录与学习热力图，都在一个地方。当前候选版本已开放
          <strong>邮箱验证码登录</strong> 与 <strong>学习计划</strong>。
        </p>
        <div class="hero-actions">
          <RouterLink :to="{ name: 'auth' }" class="btn btn-primary btn-lg">免费开始</RouterLink>
          <RouterLink :to="{ name: 'auth' }" class="btn btn-ghost btn-lg">已有账号，去登录</RouterLink>
        </div>
        <p class="hero-note">
          邮件渠道目前为受控模拟适配，仅用于本地候选环境验证，不会向真实邮箱发送任何内容。
        </p>
        <p class="core-status">
          <span class="core-dot" :class="`core-${health.state}`"></span>
          Core 状态：{{ health.state === 'up' ? '就绪' : health.state === 'loading' ? '检查中…' : '未就绪' }}
          <button v-if="health.state === 'down'" class="btn btn-ghost btn-sm" type="button" @click="health.refresh()">
            重新检查
          </button>
        </p>
      </section>

      <section class="feature-grid">
        <article class="feature">
          <h3>目标与年份自定义</h3>
          <p>先确定考试与年份，再按周投入生成可执行的复习节奏。</p>
        </article>
        <article class="feature">
          <h3>每日任务与专注记录</h3>
          <p>任务完成后记录真实专注时长，进度不靠估算。</p>
        </article>
        <article class="feature">
          <h3>进度可视化</h3>
          <p>连续天数、累计专注分钟与 28 天热力图，一眼看出状态。</p>
        </article>
        <article class="feature">
          <h3>多设备会话可控</h3>
          <p>最多 10 个在线会话，满额时由你选择替换哪一台设备。</p>
        </article>
      </section>
    </template>

    <!-- Signed-in dashboard -->
    <template v-else>
      <header class="page-header">
        <div>
          <p class="eyebrow">{{ greeting }}</p>
          <h1 class="page-title">今天也要往前一步</h1>
        </div>
        <RouterLink :to="{ name: 'plan' }" class="btn btn-primary">进入学习计划</RouterLink>
      </header>

      <StatePanel
        v-if="plan.loadState === 'loading' || plan.loadState === 'idle'"
        state="loading"
        title="正在读取你的学习数据…"
      />
      <StatePanel
        v-else-if="plan.loadState === 'error'"
        state="error"
        :message="plan.errorMessage"
        @retry="plan.refresh()"
      />
      <StatePanel
        v-else-if="plan.loadState === 'empty'"
        state="empty"
        title="还没有学习计划"
        message="先建一个考试目标，今天的任务会从这里开始累积。"
      />

      <template v-else-if="stats && today">
        <section class="stat-row">
          <article class="stat-card">
            <p class="stat-value">{{ today.tasks.length }}</p>
            <p class="stat-label">今日任务</p>
          </article>
          <article class="stat-card">
            <p class="stat-value">{{ stats.streak_days }}</p>
            <p class="stat-label">连续天数</p>
          </article>
          <article class="stat-card">
            <p class="stat-value">{{ stats.completed_tasks }}</p>
            <p class="stat-label">累计完成</p>
          </article>
          <article class="stat-card">
            <p class="stat-value">{{ stats.total_minutes }}</p>
            <p class="stat-label">专注分钟</p>
          </article>
        </section>

        <section class="card">
          <div class="card-head">
            <h2>今日任务</h2>
            <RouterLink :to="{ name: 'plan' }" class="link">管理任务</RouterLink>
          </div>
          <p v-if="today.tasks.length === 0" class="muted">
            今天还没有安排任务。去学习计划里添加一条，哪怕只有 25 分钟。
          </p>
          <ul v-else class="task-list">
            <li v-for="task in today.tasks" :key="task.task_id" class="task-row">
              <span class="task-state" :class="task.state === 'DONE' ? 'done' : 'todo'">
                {{ task.state === 'DONE' ? '已完成' : '待完成' }}
              </span>
              <span class="task-title">{{ task.title }}</span>
              <span class="task-meta">{{ task.subject }} · {{ task.planned_minutes }} 分钟</span>
            </li>
          </ul>
        </section>
      </template>
    </template>
  </div>
</template>
