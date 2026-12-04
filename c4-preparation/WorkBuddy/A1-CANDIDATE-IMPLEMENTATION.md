# AUTH-A1 候选实现说明与验收覆盖（C5，2026-12-04）

提交：`0648f21`（实现）+ 本次文档提交
分支：`development/chatgpt-c4-core`
状态：**候选实现**。22 条验收**没有任何一条被标为 PASS**；本文件只说明"哪条有候选证据、哪条还没做"。

## 1. 实现范围

### 1.1 数据表（`V1__a1_core.sql`，7 张）

| 表 | 关键约束 | 合同依据 |
|---|---|---|
| `a1_users` | PK(environment,id)，UNIQUE(environment,public_id) | 外部只暴露 ULID |
| `a1_login_identities` | UNIQUE(environment,provider,key_digest) | A6-06 命名空间唯一 |
| `a1_email_challenges` | UNIQUE(environment,request_key)，仅存 code 哈希 | OTP 不明文落库 |
| `a1_auth_sessions` | UNIQUE(secret_digest)，CHECK(idle<=absolute)，version BIGINT UNSIGNED | A1R9-05、A6-06 |
| `a1_auth_receipts` | PK(environment,request_key) | 幂等回执 |
| `a1_outbox` | UNIQUE(event_key)，UNIQUE(env,type,id,version,event)，version U64 | A1R9-01、A6-12 |
| `a1_auth_limit_buckets` | PK(env,digest,window_start)，CHECK(window_end>window_start) | A1R9-03、A6-09 |

与 G02 探针 schema 的差异（已在迁移文件顶部注明）：
1. 增加对外 `public_id` ULID（API 不暴露 BIGINT）；
2. 会话以自身 id 为主键，支持一个用户多会话（A1R9 替换流程需要）；
3. 探针用于验证约束形态，应用 DDL 用于运行，两者都不宣称冻结。

### 1.2 端点（`/auth/**`，9 个）

| 方法 | 路径 | 行为 |
|---|---|---|
| GET | `/auth/bootstrap` | 返回 ULID request_id、单次 CSRF token、条款版本、registration_mode=OPEN |
| POST | `/auth/email/challenges` | 202 ACCEPTED；按邮箱 5 次/小时限流；模拟发信 |
| POST | `/auth/email/challenges/{id}/verify` | 正确码返回 proof（10 分钟、单次）；错误码 401；5 次锁定 |
| POST | `/auth/register` | 201 CREATED / 200 ALREADY_CREATED；需 CSRF |
| POST | `/auth/login` | 200 SESSION_CREATED + HttpOnly cookie；需 CSRF |
| GET | `/auth/session` | 只认 cookie；匿名 query 无法冒充 |
| POST | `/auth/logout` | REVOKED / ALREADY_REVOKED；清 cookie |
| GET | `/auth/receipts/{key}` | 回执查询 |
| POST | `/auth/session-replacement` | 501 NOT_IMPLEMENTED（不在 A1 验收集） |

安全实现要点：
- OTP 与 session secret 只存 SHA-256 加盐哈希，日志零输出；
- CSRF：bootstrap 签发单次 token（1 小时），register/login/logout/replace 校验，缺失 403；
- 回执重放返回原结果，且**不再发新 secret 或新 proof**（A1R9-10）；
- 限流用条件 `UPDATE ... WHERE used < cap`，避免并发超卖（A1R9-12）。

## 2. 22 条验收的真实覆盖

图例：**候选证据** = 有可复跑的实现+测试，但不等于验收通过；**探针** = G02/G03/G04 在真实 MySQL 上的约束验证；**未实现** = 本切片没做。

| 验收 | 要求 | 现状 | 证据位置 |
|---|---|---|---|
| A1R9-01 | 历史 outbox：event_key 唯一且 id 保留 | 候选证据 | `a1_outbox` 定义；G02 22/22 |
| A1R9-02 | 旧 email/password_hash 不能授权 | 候选证据（静态） | 全仓无该列；代码不读密码 |
| A1R9-03 | 同环境完整 PK，不得双预占 | 候选证据 | 复合 PK；G02 探针 |
| A1R9-04 | 环境无法证明则隔离 | **未实现** | 迁移回填不在本切片 |
| A1R9-05 | U64 最大值可读、超界拒绝 | 候选证据 | BIGINT UNSIGNED；G02 探针 |
| A1R9-06 | 注册 201 仅 CREATED/NOT_CREATED | 候选证据 | 集成测试 201 断言 |
| A1R9-07 | 注册 200 仅 ALREADY_CREATED/REAUTH_REQUIRED | 候选证据 | 集成测试 200 断言 |
| A1R9-08 | UNKNOWN 无原 HTTP/code/result_ref | 候选证据（形状） | begin 先写 UNKNOWN、终态再更新；测试断言三字段为空 |
| A1R9-09 | 邮箱存在/不存在不可区分 | 候选证据 | issue 不查存在性；测试同形 |
| A1R9-10 | 重放不发秘密 | 候选证据 | login 重放无 Set-Cookie；proof 单次 |
| A1R9-11 | 匿名链不替代原 session | 候选证据 | 匿名 query 401 测试 |
| A1R9-12 | 同一主体 cap 不超卖 | 候选证据（并发） | 10 并发 → 恰好 5×202 + 5×429 |
| A1R9-13 | FK 隐式锁双连接验证 | 探针 | G03 4/4 |
| A1R9-14 | 死锁回滚后同键重试无 IO | 探针 | G03 4/4 |
| A1R9-15 | 提交未知时查原回执 | 部分 | 已做到「先落回执再执行」，缺崩溃后人工恢复流程 |
| A1R9-16 | 回调逆序不重取前置锁 | **未实现** | 需回调切片 |
| A1R9-17 | inbox 与投影原子去重 | 候选证据 | G04 6/6 + `OutboxRelay` 幂等测试 |
| A1R9-18 | 缺失事件拉快照不恢复撤销 | 候选证据 | G04 6/6 + relay 缺口检测（写 gap 表、不应用） |
| A1R9-19 | 无证据不生成新副作用 | 候选证据 | G04 6/6 + 旧版本事件不回退投影 |
| A1R9-20 | 事件不含 OTP/Cookie/邮箱 | 探针 + 候选证据 | G04 拒绝 extra 字段；outbox payload 仅 id |
| A1R9-21 | 未获渠道资格不启用真实发送 | **保持禁用** | 仅 `SimulatedEmailSender`，无网络调用 |
| A1R9-22 | 合并 S7 路径/schema/锁图后冻结 | 部分 | G01 静态 4 PASS；冻结待 Owner |

汇总：候选证据 15 条、探针覆盖 2 条、部分 2 条、未实现 2 条、保持禁用 1 条。
**0 条 PASS。**

## 3. 测试与运行证据

`apps/core/src/test/java/com/studyweave/a1/A1FlowIntegrationTest.java`（8 个测试）：

1. `fullLifecycle`：bootstrap → issue → 错码 401 → 正确码 → register 201 → proof 复用 401 → login 200+HttpOnly → session 200 → login 重放无 cookie → register 重复 200 ALREADY_CREATED → logout REVOKED → 再 logout ALREADY_REVOKED → 撤销后 session 401。
2. `legacyRoutesStayGone`：`POST /api/v1/auth/refresh` → 404。
3. `anonymousQueryCannotImpersonateSession`：`?session_id=` → 401。
4. `writeWithoutCsrfIsRejected`：无 CSRF 的 login → 403 `CSRF_REQUIRED`。
5. `concurrentIssueRespectsCap`：10 个并发 issue，恰好 5 个 202、5 个 429（A1R9-12）。
6. `inboxDeduplicatesReplays`：首次 drain 投影全部待处理事件，第二次为 0 且不增行（A1R9-17）。
7. `unknownReceiptExposesNoOutcome`：UNKNOWN 回执查询返回空的 result_ref/result_code/original_http_status（A1R9-08）。
8. `relayRefusesGapsAndStaleEvents`：version 3 在 version 2 缺失时只写 gap 表、不推进投影；另一条 version 1 被判 OLD、状态不回退（A1R9-18/19）。

执行结果（2026-12-04）：

```
A0 StudyweaveA0ApplicationTests  Tests run: 2, Failures: 0, Errors: 0
A1 A1FlowIntegrationTest         Tests run: 8, Failures: 0, Errors: 0
合计 10/10 PASS
```

环境：JDK 21.0.2、Maven 3.8.7（wrapper，SHA-256 已固定）、MySQL 8.0.46（隔离库 `studyweave_a0`，127.0.0.1:13306）。
证据目录：`tests/evidence/run-tests-*`（首次 5/5）、本次 6/6 见下一条提交。

## 4. 已知偏差与未做项（不隐瞒）

1. **session-replacement 返回 501**：A1R9 无对应验收条目，且选择会话列表属于下一片；未假装实现。
2. **proof 存在内存**：进程重启即失效，测试可接受，生产需落表；已在此注明。
3. **CSRF 存在内存**：单实例假设；多实例需共享存储。
4. **限流只按邮箱**：未按 IP/设备维度；单实例内 cap 的并发正确性已验证，多实例跨进程竞争未测。
5. **inbox 已实现但未接调度器**：`OutboxRelay.drainOnce()` 为 pull 模式，测试直接调用；自动调度属启用决策，尚未授权。缺口的"拉权威快照"目前只做到「记录 gap 并拒绝应用」，尚未自动回填快照。
6. **时间统一 UTC**：DATETIME 存 UTC 字面值，读回按 UTC 解释；迁移脚本与查询均假设 UTC。
7. **IsolationGuard 放宽**：允许"全部表均为本应用表 + 有 Flyway 成功历史"的库启动；未知表仍拒绝。该改动扩大了合法启动集合，需交叉复核。

## 5. 下一步

按 C5"每切片实测、提交、回读"继续：

1. 补 A1R9-18/19 的应用侧消费者行为（快照回退、旧事件无副作用）；
2. A1R9-15 的崩溃后恢复流程（人工核账入口）；
3. 以上完成后再请独立复核，任何一条都不由我方自签 PASS。
