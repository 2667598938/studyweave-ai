<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import StatePanel from '../components/StatePanel.vue'
import { describeError } from '../api/http'
import { useSessionStore } from '../stores/session'

/**
 * Account settings.
 *
 * Only what the backend actually supports is enabled. Password sign-in,
 * recovery, second factor and identity binding are approved AUTH-A2 tasks whose
 * candidate backend is not delivered yet, so each row shows its real state
 * instead of a button that pretends to work.
 */
const session = useSessionStore()
const router = useRouter()
const busy = ref(false)
const error = ref('')
const notice = ref('')

const profile = computed(() => session.profile)

interface ModuleRow {
  key: string
  title: string
  description: string
  status: 'available' | 'pending' | 'simulated'
  action?: string
}

const modules: ModuleRow[] = [
  {
    key: 'email',
    title: '邮箱验证码登录',
    description: '已接通真实候选后端：验证码 5 分钟有效，60 秒重发间隔，5 次/小时、10 次/日。',
    status: 'available',
    action: '去登录',
  },
  {
    key: 'session',
    title: '多设备会话管理',
    description: '当前会话查询、退出登录、满额时选择替换设备。',
    status: 'available',
    action: '管理设备',
  },
  {
    key: 'password',
    title: '密码登录',
    description: 'AUTH-A2-1 候选后端尚未交付，入口保持禁用，不会伪造登录成功。',
    status: 'pending',
  },
  {
    key: 'recovery',
    title: '找回密码',
    description: 'AUTH-A2-2 候选后端尚未交付；在密码登录可用前不会开放。',
    status: 'pending',
  },
  {
    key: 'stepup',
    title: '二次身份验证',
    description: 'AUTH-A2-3 候选后端尚未交付，高风险操作将要求二次验证。',
    status: 'pending',
  },
  {
    key: 'rebind',
    title: '身份绑定、换绑与解绑',
    description: 'AUTH-A2-4 候选后端尚未交付；当前仅支持单一邮箱身份。',
    status: 'pending',
  },
  {
    key: 'oauth',
    title: '第三方登录渠道',
    description: '真实渠道资格未取得，仅保留受控模拟适配，默认禁用。',
    status: 'simulated',
  },
]

const statusLabel: Record<ModuleRow['status'], string> = {
  available: '可用',
  pending: '未交付',
  simulated: '仅模拟',
}

async function refreshProfile() {
  error.value = ''
  notice.value = ''
  busy.value = true
  try {
    await session.restore()
    notice.value = session.authenticated ? '会话状态已刷新。' : ''
  } catch (err) {
    error.value = describeError(err)
  } finally {
    busy.value = false
  }
}

function act(row: ModuleRow) {
  if (row.status !== 'available') return
  router.push({ name: row.key === 'session' ? 'sessions' : 'auth' })
}
</script>

<template>
  <div class="page">
    <header class="page-header">
      <div>
        <p class="eyebrow">账号</p>
        <h1 class="page-title">账号与登录方式</h1>
      </div>
      <button class="btn btn-ghost" type="button" :disabled="busy" @click="refreshProfile">
        {{ busy ? '刷新中…' : '刷新会话状态' }}
      </button>
    </header>

    <StatePanel v-if="error" state="error" :message="error" @retry="refreshProfile" />
    <StatePanel v-if="notice" state="success" :message="notice" />

    <section class="card">
      <h2>账号信息</h2>
      <dl v-if="profile" class="detail-list">
        <div>
          <dt>用户标识</dt>
          <dd class="mono">{{ profile.user_id }}</dd>
        </div>
        <div>
          <dt>登录方式</dt>
          <dd>邮箱验证码（{{ profile.strength }}）</dd>
        </div>
        <div>
          <dt>会话有效期至</dt>
          <dd>{{ new Date(profile.absolute_expires_at).toLocaleString('zh-CN', { hour12: false }) }}</dd>
        </div>
      </dl>
      <StatePanel v-else state="loading" title="正在读取账号信息…" />
      <p class="note">
        邮箱明文不会出现在任何响应中；服务端只保存规范化邮箱的摘要用于身份查找。
      </p>
    </section>

    <section class="card">
      <h2>登录方式与安全能力</h2>
      <ul class="module-list">
        <li v-for="row in modules" :key="row.key" class="module-row" :class="`module-${row.status}`">
          <div class="module-text">
            <p class="module-title">
              {{ row.title }}
              <span class="tag" :class="`tag-${row.status}`">{{ statusLabel[row.status] }}</span>
            </p>
            <p class="module-desc">{{ row.description }}</p>
          </div>
          <button
            v-if="row.status === 'available' && row.action"
            class="btn btn-ghost btn-sm"
            type="button"
            @click="act(row)"
          >
            {{ row.action }}
          </button>
          <button v-else class="btn btn-ghost btn-sm" type="button" disabled>未开放</button>
        </li>
      </ul>
    </section>
  </div>
</template>
