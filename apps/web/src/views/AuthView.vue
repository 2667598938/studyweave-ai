<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import OtpInput from '../components/OtpInput.vue'
import StatePanel from '../components/StatePanel.vue'
import { authApi, type DevMailboxDelivery, type IssueResponse } from '../api/auth'
import { ApiError, describeError, newRequestKey } from '../api/http'
import { checkAuthReceipt, pendingAuth, savePendingAuth, type RecoverableAuthCommand } from '../api/auth-receipt'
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
const pendingRequest = ref(pendingAuth())
const recoveryLabels = { issue: '验证码发送', verify: '验证码验证', login: '登录', register: '注册' }
const pendingLabel = computed(() => pendingRequest.value ? recoveryLabels[pendingRequest.value.command] : '')
const receiptUnavailable = ref(false)
const acceptedChallengeId = ref('')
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
const canVerify = computed(() => code.value.length === 6 && !busy.value && !pendingRequest.value)
const canRegister = computed(() => acceptedTerms.value && !busy.value && !pendingRequest.value)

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
  if (!canSend.value || pendingRequest.value) return
  error.value = ''
  notice.value = ''
  busy.value = true
  try {
    // Obtain the browser credential before dispatch so a lost response cannot also lose the binding.
    await session.ensureCsrf()
    const submittedEmail = email.value.trim()
    const key = newRequestKey()
    setPendingRequest('issue', key)
    const response = await authApi.issue(submittedEmail, key)
    if (!showIssuedChallenge(response, submittedEmail)) await recoverAuth()
  } catch (err) {
    if (pendingRequest.value && needsAuthReceipt(err)) {
      await recoverAuth()
      return
    }
    setPendingRequest('issue', null)
    error.value = explain(err)
  } finally {
    busy.value = false
  }
}

function showIssuedChallenge(response: IssueResponse, submittedEmail: string) {
  const resendAt = Date.parse(response?.resend_at)
  if (response?.state !== 'ACCEPTED' || !response.challenge_id
      || !Number.isFinite(resendAt) || !Number.isFinite(Date.parse(response.expires_at))) return false
  setPendingRequest('issue', null)
  challengeId.value = response.challenge_id
  form.email = submittedEmail
  code.value = ''
  step.value = 'code'
  notice.value = ''
  startResendCountdown(Math.max(0, Math.ceil((resendAt - Date.now()) / 1000)))
  void refreshDevMailbox()
  return true
}

async function resumeIssuedChallenge() {
  const request = pendingRequest.value
  if (request?.command !== 'issue' || !acceptedChallengeId.value || !canSend.value) return
  const submittedEmail = email.value.trim()
  busy.value = true
  error.value = ''
  try {
    const result = await authApi.issue(submittedEmail, request.key)
    if (result?.challenge_id === acceptedChallengeId.value && Date.parse(result.expires_at) <= Date.now()) {
      setPendingRequest('issue', null)
      backToEmail()
      error.value = '原验证码已过期，请重新获取。'
    } else if (result?.challenge_id !== acceptedChallengeId.value || !showIssuedChallenge(result, submittedEmail)) {
      error.value = '暂时无法恢复原验证码，请稍后重试。'
    }
  } catch (err) {
    if (err instanceof ApiError && err.code === 'IDEMPOTENCY_KEY_REUSED') {
      error.value = '请填写此次发送验证码时使用的邮箱。'
    } else if (err instanceof ApiError && err.code === 'RECEIPT_NOT_FOUND') {
      acceptedChallengeId.value = ''
      receiptUnavailable.value = true
    } else {
      error.value = explain(err)
    }
  } finally {
    busy.value = false
  }
}

async function verifyCode() {
  if (!canVerify.value) return
  error.value = ''
  notice.value = ''
  if (!challengeId.value) {
    error.value = '请先点击「重新发送验证码」获取新的验证码。'
    return
  }
  busy.value = true
  try {
    const key = newRequestKey()
    setPendingRequest('verify', key)
    const response = await authApi.verify(challengeId.value, code.value, key)
    if (!response?.proof_ref || !['LOGIN', 'CONFIRM_CREATE_OR_BIND'].includes(response.next)) {
      code.value = ''
      await recoverAuth()
      return
    }
    setPendingRequest('verify', null)
    code.value = ''
    proofRef.value = response.proof_ref
    if (response.next === 'CONFIRM_CREATE_OR_BIND') {
      step.value = 'register'
      await session.ensureCsrf()
    } else {
      await requestLogin()
    }
  } catch (err) {
    code.value = ''
    if (pendingRequest.value?.command === 'verify' && needsAuthReceipt(err)) {
      await recoverAuth()
      return
    }
    setPendingRequest('verify', null)
    if (err instanceof ApiError &&
        ['CHALLENGE_EXPIRED', 'TOO_MANY_ATTEMPTS', 'REAUTH_REQUIRED'].includes(err.code)) backToEmail()
    error.value = explain(err)
  } finally {
    busy.value = false
  }
}

function setPendingRequest(command: RecoverableAuthCommand, key: string | null) {
  pendingRequest.value = key ? { command, key } : null
  receiptUnavailable.value = false
  acceptedChallengeId.value = ''
  savePendingAuth(command, key)
}

function needsAuthReceipt(error: unknown) {
  return !(error instanceof ApiError) || error.status < 400 || error.status >= 500
    || error.status === 408 || ['REAUTH_REQUIRED', 'CSRF_INVALID'].includes(error.code)
}

async function recoverAuth() {
  const request = pendingRequest.value
  if (!request) return
  busy.value = true
  try {
    const result = await checkAuthReceipt(request)
    acceptedChallengeId.value = result.state === 'ISSUED' ? result.challengeId : ''
    if (result.state === 'ISSUED') {
      receiptUnavailable.value = false
      return
    }
    if (result.state === 'UNKNOWN' || result.state === 'UNAVAILABLE') {
      receiptUnavailable.value = result.state === 'UNAVAILABLE'
      return
    }
    if (result.state === 'SESSION_CREATED') {
      try {
        if (await finishSignIn(result.sessionId)) return
      } catch (err) {
        if (!(err instanceof ApiError) || err.status !== 401) return
      }
    }
    const label = pendingLabel.value
    setPendingRequest(request.command, null)
    if (request.command === 'verify' && result.state === 'REJECTED'
        && result.code === 'INVALID_CODE' && challengeId.value) {
      error.value = '验证码不正确，请核对后重试。'
      return
    }
    backToEmail()
    switch (result.state) {
      case 'CREATED':
        notice.value = '服务端已确认账号创建成功。请重新验证邮箱以登录。'
        break
      case 'ALREADY_CREATED':
        notice.value = '服务端已确认此邮箱已有账号。请重新验证邮箱以登录。'
        break
      case 'REJECTED':
        error.value = `服务端拒绝了这次${label}，请重新验证邮箱。`
        break
      case 'REPLACEMENT_REQUIRED':
        notice.value = '本次登录需要选择要替换的设备。请重新验证邮箱以继续。'
        break
      case 'REAUTH_REQUIRED':
        notice.value = request.command === 'verify'
          ? '原验证码已验证，请获取新验证码以继续。'
          : '原登录已处理。请重新验证邮箱以继续使用该账号。'
        break
      case 'SESSION_CREATED':
        notice.value = '原登录已处理。请重新验证邮箱以继续使用该账号。'
        break
    }
  } finally {
    busy.value = false
  }
}

function restartAfterUnavailableReceipt() {
  if (!pendingRequest.value || !receiptUnavailable.value || busy.value) return
  setPendingRequest(pendingRequest.value.command, null)
  backToEmail()
}

async function submitRegistration() {
  if (!canRegister.value) return
  error.value = ''
  busy.value = true
  try {
    const csrf = await session.ensureCsrf()
    const key = newRequestKey()
    setPendingRequest('register', key)
    const response = await authApi.register(
      proofRef.value,
      session.termsVersion,
      session.privacyNoticeVersion,
      csrf,
      key,
    )
    if (response?.account_state !== 'CREATED' && response?.account_state !== 'ALREADY_CREATED') {
      await recoverAuth()
      return
    }
    setPendingRequest('register', null)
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
    if (pendingRequest.value && needsAuthReceipt(err)) {
      await recoverAuth()
      return
    }
    setPendingRequest('register', null)
    if (err instanceof ApiError && err.code === 'REAUTH_REQUIRED') backToEmail()
    error.value = explain(err)
  } finally {
    session.consumeCsrf()
    busy.value = false
  }
}

async function requestLogin() {
  error.value = ''
  busy.value = true
  try {
    const csrf = await session.ensureCsrf()
    const key = newRequestKey()
    setPendingRequest('login', key)
    const response = await authApi.login(proofRef.value, keepSignedIn.value, csrf, key)
    if (response?.state === 'REPLACEMENT_REQUIRED' && response.replacement_ref) {
      setPendingRequest('login', null)
      session.beginReplacement(response.replacement_ref, response.sessions)
      await router.push({ name: 'sessions', query: { replacement: '1' } })
      return
    }
    if (response?.state === 'SESSION_CREATED') {
      const sessionId = response.sessions?.find((item) => item.current)?.session_id
      if (sessionId) {
        try {
          if (await finishSignIn(sessionId)) return
        } catch {
          // The login committed. A failed session probe still needs the original receipt.
        }
      }
    }
    await recoverAuth()
  } catch (err) {
    if (pendingRequest.value && needsAuthReceipt(err)) {
      await recoverAuth()
      return
    }
    setPendingRequest('login', null)
    if (err instanceof ApiError && ['IDENTITY_NOT_FOUND', 'REAUTH_REQUIRED'].includes(err.code)) backToEmail()
    error.value = explain(err)
  } finally {
    session.consumeCsrf()
    busy.value = false
  }
}

async function finishSignIn(expectedSessionId: string) {
  if (!await session.acceptSession(expectedSessionId)) return false
  setPendingRequest('login', null)
  step.value = 'signed-in'
  const target = route.query.next
  const next = typeof target === 'string' && target.startsWith('/') && !target.startsWith('//') ? target : '/'
  await router.push(next)
  return true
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
  if (pendingRequest.value) void recoverAuth()
})
</script>

<template>
  <div class="auth-page">
    <div class="auth-card card">
      <template v-if="pendingRequest">
        <h1 class="page-title">确认{{ pendingLabel }}结果</h1>
        <StatePanel
          :state="busy ? 'loading' : 'disabled'"
          :title="busy ? '正在确认' : `${pendingLabel}结果待确认`"
          :message="acceptedChallengeId
            ? '服务端已接受发送请求。请输入原邮箱以继续使用这次验证码。'
            : receiptUnavailable
              ? '当前浏览器无法查到原回执。可以重新验证邮箱，继续登录或注册。'
              : '请查询原请求的服务端结果。'"
        />
        <form v-if="acceptedChallengeId" class="form" @submit.prevent="resumeIssuedChallenge">
          <label class="field">
            <span class="field-label">原邮箱地址</span>
            <input v-model="email" class="input" type="email" inputmode="email" autocomplete="email" :disabled="busy" required />
          </label>
          <StatePanel v-if="error" state="error" :message="error" @retry="error = ''" />
          <button class="btn btn-primary" type="submit" :disabled="!canSend">恢复原验证码</button>
        </form>
        <div v-else class="row-between">
          <button class="btn btn-primary" type="button" :disabled="busy" @click="recoverAuth">查询{{ pendingLabel }}结果</button>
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
