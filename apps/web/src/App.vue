<template>
  <main class="shell">
    <header>
      <h1>StudyWeave 研序</h1>
      <p class="sub">AUTH-A0 隔离基础 · 仅基础 shell，无业务功能</p>
    </header>

    <section class="card" v-if="health.state === 'loading'">
      <h2>正在检查 Core 状态…</h2>
    </section>

    <section class="card ok" v-else-if="health.state === 'up'">
      <h2>Core 就绪</h2>
      <p>{{ health.detail }}</p>
      <p class="note">健康状态来自 Core 的真实 readiness 探针，不是写死的数据。</p>
    </section>

    <section class="card err" v-else>
      <h2>Core 未就绪</h2>
      <p>{{ health.detail }}</p>
      <p class="note">请先启动 Core（见 docs/implementation/runbook.md），再刷新本页。</p>
      <button @click="health.refresh()">重新检查</button>
    </section>

    <section class="card">
      <h2>未实现的功能（A0 明确不做）</h2>
      <ul>
        <li>登录 / 注册 / 账户</li>
        <li>邮箱验证码</li>
        <li>AI 功能</li>
        <li>Owner 控制台</li>
        <li>支付 / 收费</li>
      </ul>
      <p class="note">以上页面在 A0 不存在，访问对应接口返回 404。</p>
    </section>
  </main>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useHealthStore } from './stores/health'

const health = useHealthStore()
onMounted(() => health.refresh())
</script>
