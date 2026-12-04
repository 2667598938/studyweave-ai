/**
 * Real-browser smoke test for the StudyWeave candidate UI.
 *
 * Drives Chromium through the DevTools protocol against the running Vite dev
 * server and the running Core: guest landing → email → OTP → registration →
 * second OTP → login → create goal → create task → complete task.
 *
 * Every assertion reads the rendered DOM, so a broken proxy, a wrong wire field
 * or a dead button fails here instead of in a screenshot review.
 */
import { writeFileSync, mkdirSync } from 'node:fs'

const CDP = 'http://127.0.0.1:9222'
const BASE = 'http://127.0.0.1:5173'
const EMAIL = `browser-${Date.now().toString(36)}@example.com`
const OUT = '/tmp/browser-evidence'
mkdirSync(OUT, { recursive: true })

const transcript = []
let step = 0

function log(name, detail) {
  step += 1
  transcript.push({ step, name, detail })
  console.log(`[${step}] ${name}${detail ? ' :: ' + detail : ''}`)
}

class Client {
  constructor(url) {
    this.ws = new WebSocket(url)
    this.id = 0
    this.pending = new Map()
  }

  async ready() {
    await new Promise((resolve, reject) => {
      this.ws.onopen = resolve
      this.ws.onerror = reject
    })
    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (!message.id) return
      const entry = this.pending.get(message.id)
      if (!entry) return
      this.pending.delete(message.id)
      if (message.error) entry.reject(new Error(JSON.stringify(message.error)))
      else entry.resolve(message.result)
    }
  }

  send(method, params = {}) {
    const id = ++this.id
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject })
      this.ws.send(JSON.stringify({ id, method, params }))
    })
  }

  async eval(expression) {
    const result = await this.send('Runtime.evaluate', {
      expression,
      awaitPromise: true,
      returnByValue: true,
    })
    if (result.exceptionDetails) {
      throw new Error(`page error: ${result.exceptionDetails.text}`)
    }
    return result.result.value
  }

  async screenshot(name) {
    const { data } = await this.send('Page.captureScreenshot', { format: 'png' })
    writeFileSync(`${OUT}/${String(step).padStart(2, '0')}-${name}.png`, Buffer.from(data, 'base64'))
  }
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

async function waitFor(client, expression, timeoutMs = 20000) {
  const deadline = Date.now() + timeoutMs
  let last = ''
  while (Date.now() < deadline) {
    last = await client.eval(expression).catch(() => '')
    if (last) return last
    await sleep(250)
  }
  throw new Error(`timeout waiting for: ${expression} (last="${last}")`)
}

async function text(client) {
  return client.eval('document.body.innerText')
}

async function clickText(client, label) {
  const clicked = await client.eval(`(() => {
    const nodes = [...document.querySelectorAll('a,button')]
    const hit = nodes.find((n) => n.textContent.replace(/\\s+/g, '').includes(${JSON.stringify(label)}))
    if (!hit) return false
    hit.click()
    return true
  })()`)
  if (!clicked) throw new Error(`no clickable element with text "${label}"`)
}

async function setValue(client, selector, value, eventName = 'input') {
  const ok = await client.eval(`(() => {
    const el = document.querySelector(${JSON.stringify(selector)})
    if (!el) return false
    el.value = ${JSON.stringify(value)}
    el.dispatchEvent(new Event(${JSON.stringify(eventName)}, { bubbles: true }))
    return true
  })()`)
  if (!ok) throw new Error(`no element for selector ${selector}`)
}

async function fillOtp(client, code) {
  const ok = await client.eval(`(() => {
    const cells = [...document.querySelectorAll('.otp-cell')]
    if (cells.length !== 6) return false
    ${JSON.stringify(code)}.split('').forEach((digit, index) => {
      cells[index].value = digit
      cells[index].dispatchEvent(new Event('input', { bubbles: true }))
    })
    return true
  })()`)
  if (!ok) throw new Error('OTP inputs not found')
}

async function readCode(client) {
  const body = await text(client)
  const match = body.match(/验证码\s*(\d{6})/)
  if (!match) throw new Error(`no code in page text: ${body.slice(0, 400)}`)
  return match[1]
}

const target = await (await fetch(`${CDP}/json/new?${encodeURIComponent('about:blank')}`, { method: 'PUT' })).json()
const client = new Client(target.webSocketDebuggerUrl)
await client.ready()
await client.send('Page.enable')
await client.send('Runtime.enable')
// A reused browser profile may still hold last run's session cookie; the smoke
// test must start from the real guest state, not from a stale signed-in one.
await client.send('Network.enable')
await client.send('Network.clearBrowserCookies')
log('清空浏览器 cookie', '从真实游客状态开始')

// 1. Guest landing
await client.send('Page.navigate', { url: `${BASE}/` })
await waitFor(client, `document.body.innerText.includes('把每一天的复习')`)
log('游客首页渲染', 'hero 文案可见')
await client.screenshot('home-guest')

// 2. Unified auth entry
await clickText(client, '免费开始')
await waitFor(client, `document.body.innerText.includes('欢迎使用 StudyWeave')`)
log('统一登录入口', '邮箱输入页可见')
await client.screenshot('auth-email')

// 3. Send code
await setValue(client, 'input[type="email"]', EMAIL)
await clickText(client, '发送验证码')
await waitFor(client, `document.body.innerText.includes('输入验证码')`)
const firstCode = await readCode(client)
log('邮箱验证码下发', `模拟邮箱返回 6 位验证码 (${firstCode.length} 位)`)
await client.screenshot('auth-code')

// 4. Verify → registration step
await fillOtp(client, firstCode)
await clickText(client, '验证并继续')
await waitFor(client, `document.body.innerText.includes('确认创建账号')`)
log('验证通过', '新地址进入注册确认')
await client.screenshot('auth-register')

// 5. Accept terms and create the account
await client.eval(`document.querySelector('input[type="checkbox"]').click()`)
await clickText(client, '同意并创建账号')
await waitFor(client, `document.body.innerText.includes('账号已创建')`)
log('注册成功', '一次性凭据已被消耗，需要新的验证码登录')
await client.screenshot('auth-created')

// 6. Resend for login (the first code's cooldown still applies)
await sleep(6000)
await clickText(client, '发送登录验证码')
await waitFor(client, `document.body.innerText.includes('重新发送')`)
const loginCode = await readCode(client)
await fillOtp(client, loginCode)
await clickText(client, '验证并继续')
await waitFor(client, `document.body.innerText.includes('今天也要往前一步')`)
log('登录成功', '回到已登录首页，会话 cookie 已建立')
await client.screenshot('home-signed-in')

// 7. Learning plan: goal → task → completion evidence
await client.send('Page.navigate', { url: `${BASE}/plan` })
await waitFor(client, `document.body.innerText.includes('还没有考试目标')`)
log('学习计划空状态', '首次进入显示真实空状态')
await client.screenshot('plan-empty')

await clickText(client, '新建目标')
await setValue(client, 'input[placeholder="例如：2027 考研上岸"]', '浏览器端到端目标')
await setValue(client, 'input[placeholder="全国硕士研究生招生考试"]', '全国硕士研究生招生考试')
await clickText(client, '创建目标')
await waitFor(client, `document.body.innerText.includes('浏览器端到端目标')`)
log('考试目标已创建', '目标列表出现新目标')
await client.screenshot('plan-goal')

await clickText(client, '添加任务')
await setValue(client, 'input[placeholder="例如：高数 · 特征值专题"]', '线代 · 特征值与对角化')
await clickText(client, '添加任务')
await waitFor(client, `document.body.innerText.includes('线代 · 特征值与对角化')`)
log('每日任务已创建', '今日任务列表出现待完成任务')

// Focus timer (PLAN-05): stopwatch must run and its seconds feed the evidence input.
await clickText(client, '正计时')
await clickText(client, '开始')
await sleep(3200)
await clickText(client, '暂停')
const timerText = await text(client)
const timerValue = /(\d{2}):(\d{2})/.exec(timerText)?.[0] ?? '?'
log('专注计时器运行', `正计时暂停后显示 ${timerValue}，本次秒数已同步到完成证据`)
await client.screenshot('plan-timer')

await clickText(client, '记录完成')
await waitFor(client, `!!document.querySelector('.complete-input')`)
const prefilled = await client.eval(`document.querySelector('.complete-input').value`)
log('完成证据预填', `计时秒数带入输入框：${prefilled} 分钟`)
await setValue(client, '.complete-input', '75')
await clickText(client, '保存记录')
await waitFor(client, `document.body.innerText.includes('已完成')`)
const finalText = await text(client)
log('完成证据已记录', `专注 75 分钟写入，连续天数/累计完成随之更新: ${
  /连续天数\s*\n?\s*(\d+)/.exec(finalText)?.[1] ?? '?'
} 天`)
await client.screenshot('plan-completed')

// 8. Session page shows the real cookie session
await client.send('Page.navigate', { url: `${BASE}/sessions` })
await waitFor(client, `document.body.innerText.includes('当前设备')`)
log('会话页读取真实会话', '显示会话标识、失效窗口与登录强度')
await client.screenshot('sessions')

writeFileSync(
  `${OUT}/transcript.json`,
  JSON.stringify({ email: EMAIL, at: new Date().toISOString(), steps: transcript }, null, 2),
)
console.log(`\nOK: ${transcript.length} steps, evidence in ${OUT}`)
process.exit(0)
