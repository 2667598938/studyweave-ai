# C5-R6 切片报告 · 审计整改 + 前端落地 + PLAN 业务切片

执行者：GLM（主要工程研发）。日期：2026-12-04。
基线：开发分支 `development/chatgpt-c4-core @ 764cf74`；审计父
`audit/e01-e03-20261204 @ df987d2`（第六轮报告）。本文由执行方撰写，**不构成独立验收**。

## 一、任务与审计项

| 类型 | 编号 | 内容 | 结果 |
|---|---|---|---|
| 审计 P1 | C5-R6-01 | V10 迁移 DROP 并重建 proof/消费账本，丢数据且中断不可恢复 | 改为就地转换；新增升级演练测试 |
| 审计 P1 | C5-R6-02 | 同邮箱不同 proof 并发注册留下"无身份空账户" | 身份命名空间先占锁，再判存在 |
| 审计 P2 | C5-R6-03 | 替换登录重放列表包含已过期会话 | 与首次签发共用同一权威过滤 |
| 审计 P1 | C5-R6-04 / R5-05 | 替换凭证以原值存于意图表与回执 | 意图与回执均只存摘要；重放时重新武装 |
| 任务 | AUTH-A1 | 邮箱验证码注册/登录/会话/替换 | 前端真实接通 |
| 任务 | PLAN-01 | 考试目标与自定义考试年份 | 后端 + 前端 |
| 任务 | PLAN-04 | 每日学习任务与专注记录 | 后端 + 前端 |
| 任务 | PLAN-05 | 番茄钟 / 正计时 / 倒计时与专注记录联动 | 前端 |

## 二、代码变更

### A 线：审计整改

- `V10__a1_proof_digest.sql`：不再 `DROP TABLE`。改为
  `proof_digest = SHA2(CONCAT('proof:', proof_ref), 256)` 就地转换，摘要成为主键后再删原值列。
  逐表逐语句，失败可修复后重跑（Flyway 记录失败attempt）。
- `V11__a1_identity_claims.sql` + `AuthService.claimIdentityNamespace()`：注册事务先
  `INSERT IGNORE` + `SELECT … FOR UPDATE` 占住 (environment, provider, key_digest)，
  存在性判断与两条插入都在锁内完成。`DuplicateKeyException` 不再返回"成功"，
  而是抛 `REGISTRATION_CONFLICT` 让事务回滚（原来会提交无身份的用户行）。
- `V12__a1_replacement_digest.sql`：意图表与回执的 `result_ref` 都改为存
  `SHA2(CONCAT('replacement:', ref), 256)`，原值列删除。
- `AuthService`：替换凭证只以摘要参与查询；重放登录时 `rotateReplacementRef()`
  为**同一意图**签发新 ref 并作废旧 ref（不读取任何已存储的原值）；
  `sessionsForReplacement()` 增加 idle/absolute 有效期条件。
- `IsolationGuard`：登记新增表（`a1_auth_identity_claims`、`plan_*`）。

### B 线：前端真实功能

`apps/web` 从"仅健康检查 shell"变为可运行产品（Vue 3 + Pinia + vue-router）：

| 模块 | 实现 |
|---|---|
| 首页 | 游客 hero + 能力说明 + Core 真实 readiness；登录后为今日任务/连续天数/累计完成仪表盘 |
| 登录注册 | 统一入口：邮箱 → 6 位验证码（分格输入、粘贴、60s 重发倒计时）→ 新地址进注册确认 → 已存在直接登录 |
| 注册后登录 | 注册消耗一次性凭据，必须用新验证码登录（修正了用同一 proof 登录必然 401 的缺陷） |
| 会话管理 | 当前会话（标识/强度/空闲与绝对失效/版本）、退出登录、满额替换选择页 |
| 账号设置 | 只启用后端真实支持的项；密码/找回/二次验证/换绑显示"未交付"，第三方渠道标"仅模拟" |
| 学习计划 | 目标建档（自定义年份、日期、目标分、周投入）、每日任务、完成时记录真实专注分钟、28 天热力图 |
| 专注计时 | 番茄钟（25+5）、自定义倒计时、正计时；实时秒数作为「记录完成」的默认证据，不自动写入任何学习记录 |
| 状态设计 | 每个视图都有 loading / error / empty / success / disabled 五态，无占位假数据 |
| 开发模拟邮箱 | 面板自发现：后端 404/403 时自动隐藏，不假装可用 |

工程要点：
- `api/http.ts` 统一 15s 超时、`credentials: 'include'`、单次 CSRF 令牌、错误码→中文可执行提示。
- 代理只转发具体 API 路径，避免 `/plan`、`/auth` 页面路由被 Core 404 覆盖（浏览器走查发现并修复）。
- `npm run build`（vue-tsc 严格类型 + vite）通过：`tests/evidence/web-build-20261204.log`。

### C 线：PLAN 业务切片

- `V13__plan_core.sql`：`plan_goals`、`plan_tasks`、`plan_receipts`。
- `PlanService` / `PlanController`：目标创建、任务创建、完成（记录真实专注秒）、
  概览（目标 + 今日 + 统计 + 28 天热力图）、按日查询；`request_key` 幂等。
- 未实现自动排期/诊断/变式训练：相关产品规则未冻结，不猜测启用。

## 三、测试与证据

`tests/evidence/run-tests-20261204T151846Z/`：**57 tests, 0 failures, 0 errors, 0 skipped**，exit 0。

| 测试类 | 数量 | 覆盖 |
|---|---|---|
| `A1MigrationRehearsalTest` | 2 | 在 scratch schema 上 V9→V13 升级：proof/消费账本/替换意图行数与摘要全部保留；断言无 `proof_ref`、无 `replacement_ref` 列；并静态禁止迁移脚本重新引入 `DROP TABLE` |
| `A1FlowIntegrationTest` | 22 | 新增：同邮箱不同 proof 并发注册 → 恰好 1 用户 / 1 身份 / 1 注册事件，响应 {201,200}；替换凭证仅以摘要存储且旧 ref 立即失效；重放列表剔除过期会话；默认无开发邮箱端点 |
| `A1DevMailboxTest` | 3 | 开启时 loopback 可读验证码、非 loopback 403、未知地址返回空数组 |
| `PlanFlowIntegrationTest` | 4 | 目标→任务→完成证据→概览/热力图；未登录 401、缺 CSRF 403；跨账号读/写/完成一律 404；非法输入不建行 |
| 其余 A0/A1 既有测试 | 26 | 未改动行为 |

浏览器证据：`tests/evidence/browser-20261204/`（14 步，含截图与 transcript.json），
新增计时器两步：正计时运行 3 秒暂停显示 00:03、计时秒数预填进完成证据输入框。

## 四、仍未完成 / 未验证

1. **MySQL 8.0.46 正式复验未完成**：本沙箱 Docker Hub 与镜像源均不可达，仅在 MariaDB 10.11.14
   兼容环境执行。迁移演练与全部测试结果**不得**当作 MySQL 8 证据。
2. **满额会话替换的浏览器路径未自动化**：后端与集成测试已覆盖，UI 替换页仅代码审阅。
3. **密码登录 / 找回 / 二次验证 / 换绑**：后端 AUTH-A2 候选未交付，前端保持禁用态。
4. **真实外部渠道**：邮件仍为受控模拟；第三方登录仅预留。
5. A0/A1 正式验收未签核；本报告为执行方自述。
EOF
