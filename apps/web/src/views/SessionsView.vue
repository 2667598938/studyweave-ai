<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import StatePanel from '../components/StatePanel.vue'
import { authApi } from '../api/auth'
import { checkAuthReceipt, needsAuthReceipt } from '../api/auth-receipt'
import { ApiError, describeError, newRequestKey } from '../api/http'
import { useSessionStore } from '../stores/session'

/**
 * Two real situations share this page.
 *
 * Normal: the session cookie identifies one device. Core exposes no "list every
 * session" endpoint outside the replacement flow, so this page shows what it can
 * actually prove — the current session and its windows — instead of inventing a
 * device table.
 *
 * Replacement (query ?replacement=1): the account already holds ten live
 * sessions, so the login handed back a limited-purpose intent plus the session
 * list. The user picks one to revoke; Core revokes it and mints the new session
 * in a single transaction.
 */
const route = useRoute()
const router = useRouter()
const session = useSessionStore()

const replacing = ref(route.query.replacement === '1')
const sessions = computed(() => session.replacementContext?.sessions ?? [])
const selectedId = ref('')
const busy = ref(false)
const error = ref('')
const info = ref('')
const receiptUnavailable = ref(false)
const currentAfterLogout = ref<'active' | 'none' | 'unknown'>('unknown')
const actionLabel = computed(() => session.deviceAction?.command === 'logout' ? '退出' : '设备替换')
const checkingDeviceAction = computed(() => busy.value || session.deviceWriteInFlight)
const unavailableLogoutMessages = {
  none: '当前浏览器已无有效会话，原退出回执无法确认。',
  active: '当前浏览器仍有有效会话，原退出回执无法确认。',
  unknown: '当前浏览器无法确认原退出结果，请稍后查询。',
}
const actionMessage = computed(() => {
  if (!receiptUnavailable.value) return '请查询原请求的服务端结果。'
  if (session.deviceAction?.command === 'replace') return '当前浏览器无法取得原替换回执。可重新验证邮箱以继续。'
  return unavailableLogoutMessages[currentAfterLogout.value]
})

const selected = computed(() => sessions.value.find((s) => s.session_id === selectedId.value) ?? null)
const canReplace = computed(() => !!selected.value && !checkingDeviceAction.value && !session.deviceAction)

function formatTime(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString('zh-CN', { hour12: false })
}

function remaining(value: string): string {
  const ms = new Date(value).getTime() - Date.now()
  if (ms <= 0) return '已到期'
  const minutes = Math.round(ms / 60000)
  if (minutes < 60) return `约 ${minutes} 分钟`
  const hours = Math.round(minutes / 60)
  if (hours < 48) return `约 ${hours} 小时`
  return `约 ${Math.round(hours / 24)} 天`
}

async function confirmReplacement() {
  const context = session.replacementContext
  if (!context || !canReplace.value) return
  error.value = ''
  busy.value = true
  session.deviceWriteInFlight = true
  try {
    const csrf = await session.ensureCsrf()
    const key = newRequestKey()
    session.saveDeviceAction('replace', key)
    try {
      await authApi.replace(context.reference, selectedId.value, csrf, key)
    } finally {
      session.deviceWriteInFlight = false
    }
    await recoverDeviceAction()
  } catch (err) {
    if (session.deviceAction && needsAuthReceipt(err)) {
      await recoverDeviceAction()
      return
    }
    session.saveDeviceAction('replace', null)
    if (err instanceof ApiError &&
        ['REPLACEMENT_INVALID', 'REPLACEMENT_CONSUMED', 'REPLACEMENT_EXPIRED', 'REAUTH_REQUIRED'].includes(err.code)) {
      // The intent expired or was consumed: the only honest way forward is a
      // fresh authentication.
      session.clearReplacement()
      error.value = '这次替换授权已失效，请重新登录后再选择要替换的设备。'
      replacing.value = false
      return
    }
    error.value = describeError(err)
  } finally {
    session.consumeCsrf()
    session.deviceWriteInFlight = false
    busy.value = false
  }
}

async function recoverDeviceAction() {
  const request = session.deviceAction
  if (!request || session.deviceWriteInFlight) return
  busy.value = true
  try {
    const result = await checkAuthReceipt(request)
    receiptUnavailable.value = result.state === 'UNAVAILABLE'
    currentAfterLogout.value = 'unknown'
    if (result.state === 'UNAVAILABLE' && request.command === 'logout') {
      // The unavailable receipt cannot prove revocation. The session check only describes this browser now.
      try {
        if ((await authApi.session())?.session_id) currentAfterLogout.value = 'active'
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) currentAfterLogout.value = 'none'
      }
      return
    }
    if (result.state === 'UNKNOWN' || result.state === 'UNAVAILABLE') return
    if (result.state === 'REVOKED') {
      session.saveDeviceAction('logout', null)
      session.expire()
      await router.replace({ name: 'auth' })
      return
    }
    if (result.state === 'SESSION_CREATED') {
      try {
        if (await session.acceptSession(result.sessionId)) {
          session.saveDeviceAction('replace', null)
          await router.replace({ name: 'home' })
          return
        }
      } catch (err) {
        if (!(err instanceof ApiError) || err.status !== 401) return
      }
    }
    session.saveDeviceAction(request.command, null)
    if (request.command === 'logout') {
      await session.restore()
      error.value = '服务端拒绝了这次退出请求。'
    } else {
      session.clearReplacement()
      replacing.value = false
      error.value = result.state === 'REJECTED'
        ? '服务端拒绝了这次设备替换，请重新验证邮箱后再试。'
        : '原设备替换已处理，请重新验证邮箱以继续登录。'
    }
  } finally {
    busy.value = false
  }
}

async function leaveUnavailableReceipt() {
  const request = session.deviceAction
  if (!request || !receiptUnavailable.value || checkingDeviceAction.value) return
  if (request.command === 'logout' && currentAfterLogout.value === 'unknown') return
  session.saveDeviceAction(request.command, null)
  if (request.command === 'logout' && currentAfterLogout.value === 'active') {
    await session.restore()
    return
  }
  session.expire()
  await router.replace({ name: 'auth' })
}

function cancelReplacement() {
  session.clearReplacement()
  replacing.value = false
  router.push({ name: 'auth' })
}

async function signOutCurrentDevice() {
  error.value = ''
  info.value = ''
  busy.value = true
  try {
    if (await session.signOut()) await router.push({ name: 'auth' })
    else await recoverDeviceAction()
  } catch (err) {
    error.value = describeError(err)
  } finally {
    busy.value = false
  }
}

const needsAuth = computed(() => !replacing.value && !session.authenticated)

onMounted(() => {
  if (session.deviceAction) {
    void recoverDeviceAction()
    return
  }
  if (replacing.value) {
    if (!session.replacementContext) {
      session.clearReplacement()
      // A reload without the intent context cannot continue; say so instead of
      // showing an empty selectable list.
      info.value = '没有待处理的替换请求。如果你刚才在登录时看到"设备已满"，请重新登录。'
      replacing.value = false
    }
    return
  }
  if (!session.authenticated) {
    router.push({ name: 'auth', query: { next: '/sessions' } })
  }
})

watch(() => session.deviceWriteInFlight, (inFlight) => {
  if (!inFlight && !busy.value && session.deviceAction) void recoverDeviceAction()
})
</script>

<template>
  <div class="page">
    <header class="page-header">
      <div>
        <p class="eyebrow">账号安全</p>
        <h1 class="page-title">{{ session.deviceAction ? `确认${actionLabel}结果` : replacing ? '选择要替换的设备' : '登录设备' }}</h1>
      </div>
    </header>

    <section v-if="session.deviceAction" class="card">
      <StatePanel
        :state="checkingDeviceAction ? 'loading' : 'disabled'"
        :title="checkingDeviceAction ? '正在处理' : `${actionLabel}结果待确认`"
        :message="actionMessage"
      />
      <div class="row-between">
        <button class="btn btn-primary" type="button" :disabled="checkingDeviceAction" @click="recoverDeviceAction">
          查询{{ actionLabel }}结果
        </button>
        <button
          v-if="receiptUnavailable && (session.deviceAction.command === 'replace' || currentAfterLogout !== 'unknown')"
          class="btn btn-ghost" type="button" :disabled="checkingDeviceAction" @click="leaveUnavailableReceipt"
        >
          {{ currentAfterLogout === 'active' ? '返回当前会话' : '去登录' }}
        </button>
      </div>
    </section>

    <!-- Replacement flow -->
    <template v-else-if="replacing">
      <section class="card">
        <p class="muted">
          你的账号已达到 10 个在线会话上限。请选择一台设备下线，新的登录会顶替它的位置；
          其余设备不受影响。
        </p>

        <StatePanel
          v-if="sessions.length === 0"
          state="empty"
          title="没有可替换的会话"
          message="会话列表为空，请重新登录后再试。"
        />

        <ul v-else class="session-list" role="radiogroup" aria-label="选择要替换的会话">
          <li v-for="item in sessions" :key="item.session_id">
            <label class="session-row" :class="{ selected: item.session_id === selectedId }">
              <input
                v-model="selectedId"
                type="radio"
                name="replace-session"
                :value="item.session_id"
                :disabled="busy"
              />
              <span class="session-main">
                <span class="session-title">会话 {{ item.session_id.slice(-6) }}</span>
                <span class="session-meta">创建于 {{ formatTime(item.created_at) }}</span>
              </span>
              <span class="session-remaining">{{ remaining(item.idle_expires_at) }}</span>
            </label>
          </li>
        </ul>

        <StatePanel v-if="error" state="error" :message="error" @retry="error = ''" />

        <div class="row-between">
          <button class="btn btn-ghost" type="button" :disabled="busy" @click="cancelReplacement">
            取消，暂不登录
          </button>
          <button class="btn btn-primary" type="button" :disabled="!canReplace" @click="confirmReplacement">
            {{ busy ? '正在替换…' : '替换并登录' }}
          </button>
        </div>
      </section>
    </template>

    <!-- Normal session view -->
    <template v-else-if="needsAuth">
      <StatePanel state="disabled" title="需要登录后查看" :message="error || info || '登录后可以查看当前会话并退出当前设备。'" />
      <RouterLink :to="{ name: 'auth', query: { next: '/sessions' } }" class="btn btn-primary">
        去登录
      </RouterLink>
    </template>

    <template v-else>
      <section class="card">
        <StatePanel
          v-if="info"
          state="disabled"
          title="没有待处理的替换请求"
          :message="info"
        />

        <h2>当前设备</h2>
        <dl v-if="session.profile" class="detail-list">
          <div>
            <dt>会话标识</dt>
            <dd class="mono">{{ session.profile.session_id }}</dd>
          </div>
          <div>
            <dt>登录强度</dt>
            <dd>邮箱验证码（{{ session.profile.strength }}）</dd>
          </div>
          <div>
            <dt>空闲失效</dt>
            <dd>{{ formatTime(session.profile.idle_expires_at) }}</dd>
          </div>
          <div>
            <dt>绝对失效</dt>
            <dd>{{ formatTime(session.profile.absolute_expires_at) }}</dd>
          </div>
          <div>
            <dt>凭据版本</dt>
            <dd class="mono">{{ session.profile.version }}</dd>
          </div>
        </dl>
        <StatePanel v-else state="loading" title="正在读取当前会话…" />

        <StatePanel v-if="error" state="error" :message="error" @retry="error = ''" />

        <div class="row-between">
          <button class="btn btn-ghost" type="button" :disabled="checkingDeviceAction" @click="signOutCurrentDevice">
            {{ busy ? '正在退出…' : '退出当前设备' }}
          </button>
        </div>
      </section>

      <section class="card">
        <h2>多设备规则</h2>
        <ul class="rule-list">
          <li>同一账号最多 10 个在线会话（AUTH-01 Q5）。</li>
          <li>达到上限时不会静默下线任何设备：登录会返回可选会话列表，由你决定替换哪一台。</li>
          <li>普通会话 24 小时绝对失效、2 小时空闲失效；勾选"保持登录"后为 30 天 / 7 天。</li>
          <li>被替换的会话立即失效，新会话继承这次登录的保持登录设置。</li>
        </ul>
      </section>
    </template>
  </div>
</template>
