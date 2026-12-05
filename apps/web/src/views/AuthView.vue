<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import OtpInput from '../components/OtpInput.vue'
import StatePanel from '../components/StatePanel.vue'
import { authApi, type DevMailboxDelivery, type LoginResponse, type SessionSummary } from '../api/auth'
import { ApiError, describeError, newRequestKey } from '../api/http'
import { checkRegistrationReceipt, pendingRegistrationKey, savePendingRegistration } from '../api/registration-receipt'
import { useSessionStore } from '../stores/session'

type Step = 'email' | 'code' | 'register' | 'signed-in'

const route = useRoute()
const router = useRouter()
const session = useSessionStore()

const step = ref<Step>('email')
const email = ref('')
const challengeId = ref('')
const code = ref('')
const proofRef = ref('')
const keepSignedIn = ref(false)
const acceptedTerms = ref(false)
const busy = ref(false)
const error = ref('')
const notice = ref('')
const pendingRegistration = ref(pendingRegistrationKey())
const receiptUnavailable = ref(false)
const resendInSeconds = ref(0)
/** Present only when Core runs with the simulated mailbox enabled; otherwise []. */
const devMailbox = ref<DevMailboxDelivery[]>([])
let resendTimer: number | undefined

/**
 * Fetch the simulated mailbox for the address on screen. When Core does not
 * expose the dev endpoint this stays empty and the panel is not rendered, so the
 * page never claims a capability the backend does not have.
 */
async function refreshDevMailbox() {
  if (!form.email) {
    devMailbox.value = []
    return
  }
  try {
    devMailbox.value = await authApi.devMailbox(form.email)
  } catch {
    devMailbox.value = []
  }
}

const emailValid = computed(() => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim()))
const canSend = computed(() => emailValid.value && !busy.value)
const canVerify = computed(() => code.value.length === 6 && !busy.value)
const canRegister = computed(() => acceptedTerms.value && !busy.value && !pendingRegistration.value)

const form = reactive({ email: '' })

/** Human explanation for the codes the UI handles explicitly. */
function explain(err: unknown): string {
  if (!(err instanceof ApiError)) return describeError(err)
  switch (err.code) {
    case 'INVALID_EMAIL':
      return '邮箱格式不正确，请检查后重试。'
    case 'RESEND_TOO_SOON':
      return '发送得太频繁了，请稍候再试。'
    case 'RATE_LIMITED':
      return '该邮箱今天请求的验证码次数已达上限，请明天再试。'
    case 'CHALLENGE_EXPIRED':
      return '验证码已过期（有效期 5 分钟），请重新获取。'
    case 'TOO_MANY_ATTEMPTS':
      return '错误次数过多，这个验证码已失效，请重新获取。'
    case 'INVALID_CODE':
      return '验证码不正确，请核对后重试。'
    case 'PROOF_EXPIRED':
    case 'PROOF_CONSUMED':
    case 'REAUTH_REQUIRED':
      return '这次验证已失效，请重新获取验证码。'
    case 'CSRF_REQUIRED':
    case 'CSRF_INVALID':
      return '页面令牌已失效，请重试一次。'
    case 'ACCOUNT_NOT_ACTIVE':
      return '该账号当前不可用，请联系支持。'
    case 'NETWORK':
      return '无法连接 Core 服务。本地开发请先启动 Core（8080）。'
    case 'TIMEOUT':
      return '请求超时，请重试。'
    default:
      return err.message
  }
}

function startResendCountdown(seconds: number) {
  window.clearInterval(resendTimer)
  resendInSeconds.value = seconds
  resendTimer = window.setInterval(() => {
    if (resendInSeconds.value > 0) resendInSeconds.value -= 1
    else window.clearInterval(resendTimer)
  }, 1000)
}

async function sendCode() {
  error.value = ''
  notice.value = ''
  busy.value = true
  try {
    const response = await authApi.issue(email.value.trim())
    challengeId.value = response.challenge_id
    form.email = email.value.trim()
    code.value = ''
    step.value = 'code'
    notice.value = ''
    void refreshDevMailbox()
    const seconds = Math.max(0, Math.round((new Date(response.resend_at).getTime() - Date.now()) / 1000))
    startResendCountdown(seconds)
  } catch (err) {
    error.value = explain(err)
  } finally {
    busy.value = false
  }
}

async function verifyCode() {
  error.value = ''
  notice.value = ''
  if (!challengeId.value) {
    error.value = '请先点击「重新发送验证码」获取新的验证码。'
    return
  }
  busy.value = true
  try {
    const response = await authApi.verify(challengeId.value, code.value)
    proofRef.value = response.proof_ref
    if (response.next === 'CONFIRM_CREATE_OR_BIND') {
      step.value = 'register'
      await session.ensureCsrf()
    } else {
      await login()
    }
  } catch (err) {
    if (err instanceof ApiError &&
        ['CHALLENGE_EXPIRED', 'TOO_MANY_ATTEMPTS', 'REAUTH_REQUIRED'].includes(err.code)) backToEmail()
    error.value = explain(err)
  } finally {
    busy.value = false
  }
}

function setPendingRegistration(key: string | null) {
  pendingRegistration.value = key
  receiptUnavailable.value = false
  savePendingRegistration(key)
}

async function recoverRegistration() {
  const key = pendingRegistration.value
  if (!key) return
  busy.value = true
  try {
    const result = await checkRegistrationReceipt(key)
    if (result === 'UNKNOWN' || result === 'UNAVAILABLE') {
      receiptUnavailable.value = result === 'UNAVAILABLE'
      return
    }
    setPendingRegistration(null)
    backToEmail()
    if (result === 'REJECTED') {
      error.value = '服务端拒绝了这次注册，请重新验证邮箱。'
    } else {
      notice.value = result === 'CREATED'
        ? '服务端已确认账号创建成功。请重新验证邮箱以登录。'
        : '服务端已确认此邮箱已有账号。请重新验证邮箱以登录。'
    }
  } finally {
    busy.value = false
  }
}

function restartAfterUnavailableReceipt() {
  if (!receiptUnavailable.value || busy.value) return
  setPendingRegistration(null)
  backToEmail()
}

async function submitRegistration() {
  if (!canRegister.value) return
  error.value = ''
  busy.value = true
  try {
    const csrf = await session.ensureCsrf()
    const key = newRequestKey()
    setPendingRegistration(key)
    const response = await authApi.register(
      proofRef.value,
      session.termsVersion,
      session.privacyNoticeVersion,
      csrf,
      key,
    )
    if (response?.account_state !== 'CREATED' && response?.account_state !== 'ALREADY_CREATED') {
      await recoverRegistration()
      return
    }
    setPendingRegistration(null)
    if (response.account_state === 'ALREADY_CREATED') {
      // The address already has an account: continue with a normal login.
      error.value = '该邮箱已有账号，已为你切换到登录流程，请重新验证。'
      step.value = 'email'
      code.value = ''
      proofRef.value = ''
      return
    }
    // Registration consumes the one-time proof, and the server forbids reusing
    // a consumed proof. A fresh challenge is therefore required to sign in; the
    // resend cooldown of the first code still applies.
    challengeId.value = ''
    code.value = ''
    proofRef.value = ''
    step.value = 'code'
    notice.value =
      '账号已创建。注册用过的验证凭据不能复用，请等待倒计时结束后点击「重新发送验证码」完成登录。'
  } catch (err) {
    const definitive = err instanceof ApiError && err.status >= 400 && err.status < 500 && err.status !== 408
    if (pendingRegistration.value && !definitive) {
      await recoverRegistration()
      return
    }
    setPendingRegistration(null)
    if (err instanceof ApiError && err.code === 'REAUTH_REQUIRED') backToEmail()
    error.value = explain(err)
  } finally {
    session.consumeCsrf()
    busy.value = false
  }
}

/** After a successful verification we may log in without a second challenge. */
async function login() {
  await requestLogin()
}

async function requestLogin() {
  error.value = ''
  busy.value = true
  try {
    const csrf = await session.ensureCsrf()
    let response: LoginResponse
    try {
      response = await authApi.login(proofRef.value, keepSignedIn.value, csrf)
    } finally {
      session.consumeCsrf()
    }
    if (response.state === 'REPLACEMENT_REQUIRED' && response.replacement_ref) {
      session.beginReplacement(response.replacement_ref, response.sessions)
      await router.push({ name: 'sessions', query: { replacement: '1' } })
      return
    }
    await finishSignIn(response.sessions)
  } catch (err) {
    if (err instanceof ApiError && ['IDENTITY_NOT_FOUND', 'REAUTH_REQUIRED'].includes(err.code)) backToEmail()
    error.value = explain(err)
  } finally {
    busy.value = false
  }
}

async function finishSignIn(sessions: SessionSummary[]) {
  await session.acceptSession()
  step.value = 'signed-in'
  const next = typeof route.query.next === 'string' && route.query.next.startsWith('/') ? route.query.next : '/'
  if (sessions.length === 0) {
    // Session created but the server did not echo a summary: still signed in.
    await router.push(next)
    return
  }
  await router.push(next)
}

function backToEmail() {
  step.value = 'email'
  code.value = ''
  proofRef.value = ''
  challengeId.value = ''
  error.value = ''
  notice.value = ''
  window.clearInterval(resendTimer)
}

onMounted(() => {
  if (pendingRegistration.value) void recoverRegistration()
})
</script>

<template>
  <div class="auth-page">
    <div class="auth-card card">
      <template v-if="pendingRegistration">
        <h1 class="page-title">确认注册结果</h1>
        <StatePanel
          :state="busy ? 'loading' : 'disabled'"
          :title="busy ? '正在确认' : '注册结果待确认'"
          :message="receiptUnavailable
            ? '当前浏览器无法查到原回执。可以重新验证邮箱，继续登录或注册。'
            : '请查询原请求的服务端结果。'"
        />
        <div class="row-between">
          <button class="btn btn-primary" type="button" :disabled="busy" @click="recoverRegistration">查询注册结果</button>
          <button v-if="receiptUnavailable" class="btn btn-ghost" type="button" :disabled="busy" @click="restartAfterUnavailableReceipt">
            重新验证邮箱
          </button>
        </div>
      </template>
      <!-- Step 1: email -->
      <template v-else-if="step === 'email'">
        <p class="eyebrow">统一登录入口</p>
        <h1 class="page-title">欢迎使用 StudyWeave</h1>
        <p class="muted">
          输入邮箱后我们会发送 6 位验证码。新地址将进入注册，已有账号直接登录。
        </p>

        <form class="form" @submit.prevent="sendCode">
          <label class="field">
            <span class="field-label">邮箱地址</span>
            <input
              v-model="email"
              class="input"
              type="email"
              inputmode="email"
              autocomplete="email"
              placeholder="you@example.com"
              :disabled="busy"
              required
            />
          </label>

          <StatePanel v-if="notice" state="success" :message="notice" />
          <StatePanel v-if="error" state="error" :message="error" @retry="error = ''" />

          <button class="btn btn-primary btn-block" type="submit" :disabled="!canSend">
            {{ busy ? '正在发送…' : '发送验证码' }}
          </button>
        </form>

        <p class="note">
          模拟邮箱提示：候选环境不发送真实邮件，验证码会写入 Core 进程内的模拟邮箱。
        </p>
      </template>

      <!-- Step 2: code -->
      <template v-else-if="step === 'code'">
        <p class="eyebrow">验证身份</p>
        <h1 class="page-title">输入验证码</h1>
        <p class="muted">
          已向 <strong>{{ form.email }}</strong> 发送验证码，5 分钟内有效。
        </p>

        <form class="form" @submit.prevent="challengeId ? verifyCode() : sendCode()">
          <section v-if="devMailbox.length" class="dev-mailbox">
            <p class="dev-title">开发模拟邮箱（仅本地候选环境可用）</p>
            <p v-for="item in devMailbox" :key="item.challenge_id" class="dev-line">
              {{ item.email }} · 验证码 <code>{{ item.code }}</code> ·
              {{ new Date(item.delivered_at).toLocaleTimeString('zh-CN', { hour12: false }) }}
            </p>
            <p class="note">真实邮件渠道尚未取得资格，此处只读取 Core 进程内的模拟投递。</p>
          </section>

          <StatePanel v-if="notice" state="success" :message="notice" />

          <OtpInput
            v-model="code"
            :length="6"
            :disabled="busy || !challengeId"
            :invalid="error.includes('验证码')"
          />

          <StatePanel v-if="error" state="error" :message="error" @retry="error = ''" />

          <button
            class="btn btn-primary btn-block"
            type="submit"
            :disabled="challengeId ? !canVerify : true"
          >
            {{ busy ? '正在验证…' : '验证并继续' }}
          </button>

          <label class="check">
            <input v-model="keepSignedIn" type="checkbox" :disabled="busy" />
            <span>保持登录 30 天（不勾选则为 24 小时）</span>
          </label>

          <div class="row-between">
            <button class="btn btn-ghost btn-sm" type="button" @click="backToEmail">换一个邮箱</button>
            <button
              class="btn btn-link btn-sm"
              type="button"
              :disabled="resendInSeconds > 0 || busy"
              @click="sendCode"
            >
              {{
                !challengeId
                  ? resendInSeconds > 0
                    ? `${resendInSeconds} 秒后可发送登录验证码`
                    : '发送登录验证码'
                  : resendInSeconds > 0
                    ? `${resendInSeconds} 秒后可重发`
                    : '重新发送'
              }}
            </button>
          </div>
        </form>
      </template>

      <!-- Step 3: first registration -->
      <template v-else-if="step === 'register'">
        <p class="eyebrow">创建账号</p>
        <h1 class="page-title">确认创建账号</h1>
        <p class="muted">
          这个邮箱还没有账号。创建后即可使用学习计划、专注记录与多设备会话管理。
        </p>

        <form class="form" @submit.prevent="submitRegistration">
          <label class="check">
            <input v-model="acceptedTerms" type="checkbox" :disabled="busy" />
            <span>
              我已阅读并同意用户协议与隐私说明
              <span class="muted">（{{ session.termsVersion }} / {{ session.privacyNoticeVersion }}）</span>
            </span>
          </label>

          <StatePanel v-if="error" state="error" :message="error" @retry="error = ''" />

          <button class="btn btn-primary btn-block" type="submit" :disabled="!canRegister">
            {{ busy ? '正在创建…' : '同意并创建账号' }}
          </button>
          <button class="btn btn-ghost btn-block" type="button" @click="backToEmail">返回</button>
        </form>
      </template>

      <!-- Step 4: signed in -->
      <template v-else>
        <StatePanel state="success" title="已登录" message="正在进入你的学习空间…" />
      </template>
    </div>

    <p class="auth-footnote">
      登录即表示你了解：当前为候选版本，密码登录、找回密码与二次验证尚未由后端提供。
    </p>
  </div>
</template>
