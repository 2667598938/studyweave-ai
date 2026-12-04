# 真实浏览器端到端证据（2026-12-04）

本目录是 **真实 Chromium 驱动真实候选 UI、连真实 Core、写真实数据库** 的记录，
不是手工截图，也不是静态页面。`browser-smoke.mjs` 通过 DevTools 协议执行全部步骤，
每一步都读取渲染后的 DOM 文本做断言；代理配错、字段名不对、按钮失效都会在这里失败。

## 运行环境（如实记录）

| 项 | 值 |
|---|---|
| Web | Vite 7.3.8 dev server，`http://127.0.0.1:5173`，代理到 Core |
| Core | `studyweave-core-a0-0.1.0-A0.jar`，`--spring.profiles.active=a1` |
| 附加开关 | `--studyweave.a1.simulated-mailbox-enabled=true`、`--studyweave.a1.resend-delay-seconds=5` |
| 数据库 | MariaDB 10.11.14（本机），库名 `studyweave_a0`，Flyway 版本 13 |
| 浏览器 | Chrome 156 headless，`--remote-debugging-port=9222` |
| 未完成 | **MySQL 8.0.46 正式复验仍未完成**（镜像源在本沙箱不可达，仅 MariaDB 兼容环境） |

## 步骤（transcript.json 为原始记录）

| # | 步骤 | 断言 |
|---|---|---|
| 1 | 清空浏览器 cookie | 从真实游客状态开始，避免沿用上一轮会话 |
| 2 | 游客首页 | hero 文案渲染 |
| 3 | 统一登录入口 | 邮箱输入页可见 |
| 4 | 下发验证码 | 模拟邮箱返回 6 位验证码 |
| 5 | 验证通过 | 新地址进入注册确认（`CONFIRM_CREATE_OR_BIND`） |
| 6 | 注册成功 | 一次性凭据已被消耗，需要新的验证码登录 |
| 7 | 登录成功 | 会话 cookie 建立，回到已登录首页 |
| 8 | 学习计划空状态 | 首次进入显示真实空状态 |
| 9 | 创建考试目标 | 目标列表出现新目标 |
| 10 | 创建每日任务 | 今日任务出现待完成任务 |
| 11 | 专注计时器 | 切到正计时 → 开始 → 3 秒 → 暂停，显示 00:03 |
| 12 | 完成证据预填 | 计时秒数带入「记录完成」输入框（1 分钟） |
| 13 | 记录完成 | 专注 75 分钟写入，连续天数 1 天、累计 1/1 |
| 14 | 会话页 | 读取真实会话标识、失效窗口、登录强度 |

## 这次验证实际修掉的两个缺陷

1. **前端路由与 API 命名空间冲突**：原代理 `/plan` 前缀把页面导航也转发给 Core，
   直接访问 `/plan` 得到 Core 的 404 JSON。改为只代理具体 API 路径。
2. **注册后无法登录**：注册会消耗一次性 proof，原实现却用同一个 proof 直接登录，
   必然 401 `PROOF_CONSUMED`。改为注册后回到验证码步骤、等待重发冷却后用新验证码登录。

## 复现

```sh
# 1. Core（a1 profile + 开发模拟邮箱）
export STUDYWEAVE_DB_URL='jdbc:mysql://127.0.0.1:13306/studyweave_a0?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC'
export STUDYWEAVE_DB_USER=studyweave_a0
export STUDYWEAVE_DB_PASSWORD='<local-only>'
java -jar apps/core/target/studyweave-core-a0-0.1.0-A0.jar \
  --spring.profiles.active=a1 \
  --studyweave.a1.simulated-mailbox-enabled=true \
  --studyweave.a1.resend-delay-seconds=5

# 2. Web
cd apps/web && npm install && npx vite --host 127.0.0.1 --port 5173

# 3. Browser
chromium --headless=new --remote-debugging-port=9222 \
  --user-data-dir=/tmp/sw-chrome --no-sandbox --disable-gpu --disable-dev-shm-usage about:blank
node tests/evidence/browser-20261204/browser-smoke.mjs
```

## 边界

- 邮件渠道仍是**受控模拟**：`/auth/dev/mailbox` 默认不存在（`A1FlowIntegrationTest.devMailboxIsAbsentByDefault`
  断言默认 404），仅显式开启时对 loopback 调用返回验证码。
- 未验证：真实外部邮箱、第三方登录、密码登录、二次验证、多设备满额替换的浏览器路径
  （后端与集成测试已覆盖，UI 替换流程未做浏览器自动化）。
- 本证据由 GLM 自行执行，**不构成独立验收**；A0/A1 正式验收仍未签核。
