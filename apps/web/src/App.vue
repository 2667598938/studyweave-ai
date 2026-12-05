<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ApiError, describeError } from './api/http'
import { useSessionStore } from './stores/session'

const session = useSessionStore()
const router = useRouter()
const route = useRoute()

const nav = [
  { name: 'plan', label: '学习计划', requiresAuth: true },
  { name: 'sessions', label: '登录设备', requiresAuth: true },
  { name: 'settings', label: '账号设置', requiresAuth: true },
]

const visibleNav = computed(() => nav.filter((item) => !item.requiresAuth || session.authenticated))

async function signOut() {
  try {
    const confirmed = await session.signOut()
    await router.push({ name: confirmed ? 'auth' : 'sessions' })
  } catch (error) {
    if (error instanceof ApiError && error.unauthenticated) {
      session.expire()
      await router.push({ name: 'auth' })
      return
    }
    session.restoreError = describeError(error)
  }
}

function isActive(name: string) {
  return route.name === name
}
</script>

<template>
  <div class="app-frame">
    <header class="app-header">
      <RouterLink to="/" class="brand">
        <span class="brand-mark">研</span>
        <span class="brand-text">StudyWeave <em>研序</em></span>
      </RouterLink>

      <nav class="app-nav" aria-label="主导航">
        <RouterLink
          v-for="item in visibleNav"
          :key="item.name"
          :to="{ name: item.name }"
          class="nav-link"
          :class="{ active: isActive(item.name) }"
        >
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="header-actions">
        <RouterLink v-if="session.deviceAction" :to="{ name: 'sessions' }" class="btn btn-ghost btn-sm">
          查看设备操作结果
        </RouterLink>
        <span v-else-if="session.status === 'unknown'" class="session-pill">会话恢复中…</span>
        <template v-else-if="session.authenticated">
          <span class="session-pill signed-in">已登录</span>
          <button class="btn btn-ghost btn-sm" type="button" :disabled="session.deviceWriteInFlight" @click="signOut">退出登录</button>
        </template>
        <RouterLink v-else :to="{ name: 'auth' }" class="btn btn-primary btn-sm">登录 / 注册</RouterLink>
      </div>
    </header>

    <div v-if="session.restoreError" class="banner banner-error" role="alert">
      <span>{{ session.restoreError }}</span>
      <button class="btn btn-ghost btn-sm" type="button" @click="session.restore()">重试</button>
    </div>

    <main class="app-main">
      <RouterView />
    </main>

    <footer class="app-footer">
      <p>StudyWeave 研序 · 候选版本，除邮箱验证码外尚未接入真实外部渠道。</p>
    </footer>
  </div>
</template>
