# C5 AUTH-A1 审计整改记录（2026-12-04）

审计来源：`audit/e01-e03-20261204 @ 95815fb` 的
`reports/2026-12-04-C5-b2b25da-auth-candidate-review.md`
审计对象：`development/chatgpt-c4-core @ b2b25da`（本轮整改后 head 见提交）

原则：逐条对应，能测的给测试，没测的写"未测"，不把"改了代码"当"问题已关闭"。

## 总览

| ID | 严重度 | 状态 | 一句话 |
|---|---|---|---|
| C5-A1-01 | P1 | 已整改并验证 | 错码计数独立事务持久化；状态迁移条件更新 |
| C5-A1-02 | P1 | 已整改并验证 | proof 原子消费；并发 2 调用只有 1 个成功 |
| C5-A1-03 | P1 | 已整改并验证 | SecureRandom + resend 冷却；429 路径实测 |
| C5-A1-04 | P1 | 已整改并验证 | A1 改为显式 profile；默认启动无 A1 bean/路由 |
| C5-A1-05 | P1 | 已整改并验证 | EffectiveConfigGuard 校验实际 JDBC URL 与监听地址，4 个单测 |
| C5-A1-06 | P1 | 已整改并验证 | 回执绑定命令与请求摘要，复用 key 冲突返回 409 |
| C5-A1-07 | P1 | 已整改并验证 | 同 ID 异 payload 记入冲突表，不覆盖投影 |
| C5-A1-08 | P1 | 已整改 | 账号状态过滤、会话上限、cookie secure 可配置；替换仍 501 |
| C5-A1-09 | P2 | 已整改并验证 | optional JAR 只豁免 404；schema 失败跳过依赖探针 |

## 逐条说明

### C5-A1-01（P1）错码计数被回滚 + 无锁 + 未检查影响行数

问题原文：`@Transactional` 方法错码后抛异常，默认回滚，attempts 可能不持久化；
读取无锁；成功条件 UPDATE 未检查影响行数。

整改：
1. 错码时用 `TransactionTemplate`（`PROPAGATION_REQUIRES_NEW`）单独提交 attempts+1，
   外层事务回滚不再带走计数；
2. 状态迁移改为条件更新 `WHERE state='ISSUED'`，并断言影响行数必须为 1，
   否则返回 409 CHALLENGE_NOT_ACTIVE；
3. 移除了 `FOR UPDATE`：它与独立事务写同一行会自锁等待（实测 51 秒超时），
   并发安全改由「计数只增 + 状态只能迁一次」保证。

验证：`failedAttemptsPersistAndLockChallenge`
- 连续 5 次错码均 401 INVALID_CODE；
- 第 6 次 400 TOO_MANY_ATTEMPTS；
- 直接查库 `attempts = 5`，证明计数未被回滚。

### C5-A1-02（P1）proof 消费非原子

问题原文：`get → put` 之间可被两个并发调用同时通过，且内存态与数据库事务不一致。

整改：改为 `ConcurrentHashMap.compute`，把「存在性、已用、未过期、标记已用」
放在同一个 key 的 bin 锁内完成，只有一个调用能拿到 proof。

验证：`concurrentProofConsumptionOnlyOneWins`
- 两个线程用同一 proof 并发注册（各自不同 request_key 与 CSRF）；
- 结果恰好 `[201, 401]`，只有一个能消费 proof。

未做：proof 持久化（仍为内存态，重启失效）。

### C5-A1-03（P1）OTP 非密码学随机 + resend 未强制

整改：
1. `Math.random()` 改为静态 `SecureRandom.nextInt(900000)`；
2. `issue` 前置 `enforceResendCooldown`：查最近一次 challenge 的 `created_at`，
   未到 `created_at + resendDelay` 直接 429 RESEND_TOO_SOON；
3. 冷却时长可配置 `studyweave.a1.resend-delay-seconds`（默认 60）。

验证：`A1ResendCooldownTest`（独立上下文，`resend-delay-seconds=60`）
- 同邮箱 60s 内第二次签发 → 429 `RESEND_TOO_SOON`；
- 不同邮箱互不影响，均 202。

说明：主集成测试为便于多次签发把该值设为 0，冷却路径单独覆盖。

### C5-A1-04（P1）A1 随默认 A0 启动生效

问题原文：`scanBasePackages` 全包 + 普通 `@RestController` + 默认 Flyway 位置，
使候选路由与 DDL 随 A0 默认启动生效，A0-05/A0-10 边界被污染。

整改：
1. 三个迁移移到 `db/migration-a1/`，默认 Flyway 位置只有 `db/migration`（A0 空基线）；
2. 六个 A1 组件（AuthService、CsrfService、SimulatedEmailSender、OutboxRelay、
   AuthController、A1ErrorHandler）统一加
   `@ConditionalOnProperty(prefix="studyweave.a1", name="enabled", havingValue="true")`；
3. `application.yml` 增加 `a1` profile 段，只有激活该 profile 才追加
   `classpath:db/migration-a1` 并置 `studyweave.a1.enabled=true`；
4. 默认 profile 配置 `ignore-migration-patterns: "*:missing"`，
   避免已迁移库在 A0 启动时因找不到 V1–V3 而 validate 失败。

验证：`A0DefaultProfileTest`（3 项）
- 容器内不存在 `AuthService` bean；
- `GET /auth/bootstrap` 与 `POST /auth/register` 均 404；
- `/actuator/health/readiness` 仍 200 UP。

### C5-A1-05（P1）guard 未校验 Spring 最终生效配置

问题原文：只验证原始环境变量，`SpringApplication.run(args)` 可用命令行/配置覆盖
datasource 与监听地址；表名 + 任意成功迁移不证明库身份。

整改：
1. `IsolationGuard` 增加 `allowMigratedSchema` 参数：默认 A0 启动遇到非空库直接拒绝，
   只有 a1 profile 才允许已迁移库；表清单含 `a1_inbox`、`a1_projection_state`、
   `a1_projection_gap`、`a1_inbox_conflict`。
2. 新增 `EffectiveConfigGuard`（Spring 容器内组件）：从 `DataSource` 实际连接读
   `DatabaseMetaData.getURL()`，与允许目标比对；同时拒绝空/非回环的 `server.address`。
   命令行覆盖因此无法绕过。

验证：`EffectiveConfigGuardTest` 4 项
- 外部库 URL（10.0.0.9/production）→ 拒绝；
- `0.0.0.0` 监听 → 拒绝；
- 未设置 `server.address` → 拒绝；
- 合法隔离目标 → 通过。
所有 Spring 集成测试都同时构成正向覆盖（容器每次都成功构造该 bean）。

### C5-A1-06（P1）回执缺主体绑定

问题原文：`GET /auth/receipts/{requestKey}` 仅凭 key 返回，未校验 command/主体/请求摘要；
跨命令同 key 可能返回错误结果；issue 重放重算时间而非原值。

整改：
1. `V4` 给回执加 `request_digest CHAR(64)`，记录命令输入的规范化哈希；
2. 每个命令在复用检查前调用 `verifyBinding`：command 不符返回 409 COMMAND_MISMATCH，
   摘要不符返回 409 IDEMPOTENCY_KEY_REUSED；
3. 回执仍按 `(environment, request_key)` 存储，但内容不再可跨命令/跨载荷复用。

验证：`requestKeyIsBoundToCommandAndPayload`
- 同 key 换邮箱 → 409 IDEMPOTENCY_KEY_REUSED；
- 同 key 换命令 → 409 COMMAND_MISMATCH。

仍未做：`GET /auth/receipts/{key}` 的调用者身份校验（无登录态时无法判定主体），
以及 issue 重放返回原始时间为而非重算时间。

### C5-A1-07（P1）inbox 去重不等于投影原子

整改：
1. inbox 写入与投影状态更新仍在同一 `@Transactional` 内；
2. 新增 `V5 a1_inbox_conflict`；
3. `markInbox` 在 `INSERT IGNORE` 返回 0 时比对已存摘要与来件摘要，
   不同则写入冲突表且不覆盖投影；
4. 新增 `auditConflicts()` 扫描 outbox 与 inbox 的同 key 摘要差异，
   覆盖「pending 查询按 key 反连接、已见 key 不再复查」的盲区。

验证：`inboxRecordsPayloadConflict`
- 预置 inbox 摘要为 `{"k":"original"}`，outbox 放同 key 的 `{"k":"tampered"}`；
- `auditConflicts()` 返回 ≥1，冲突表新增 1 行；
- inbox 存储的摘要仍为原值，未被覆盖。

### C5-A1-08（P1）登录未过滤账号状态、无会话上限

整改：
1. `login` 前校验 `a1_users.status = 'ACTIVE'`，否则 403 ACCOUNT_NOT_ACTIVE；
2. 会话上限 5：先对 user 行 `FOR UPDATE`，再统计活跃会话数，超限 409 SESSION_LIMIT_REACHED；
3. cookie `secure` 改为配置项 `studyweave.a1.cookie-secure`（默认 false 仅回环候选），
   登出清理 cookie 同步使用同一标志。

未做：会话替换仍 501；TLS 与 CSRF 的主体绑定未做；会话上限的并发实测未补。

### C5-A1-09（P2）遗留项

整改：
1. `install_artifact`：原来 `code not in (404, -1)` 把完整性失败（-1）一并豁免，
   与「fail closed」注释矛盾；改为只豁免真正的 404；
2. `run-all-probes.sh`：`apply_schema` 失败后不再继续运行依赖该 schema 的探针，
   改为打印 `SKIP G0x probe: schema failed` 并计入失败。

验证：
- `test-fetch-maven-deps.py` 新增 2 例（pom 打包 JAR 404 可接受；JAR 校验失败必须拒绝），
  该脚本 13/13 PASS；
- `test-runner-skip-on-schema-failure.sh`：临时把两个 schema 替换为非法 SQL，
  断言 runner 退出非 0、G03 与 G04 均被 SKIP，随后 trap 恢复原文件。3/3 PASS。

附带修复（探针自身缺陷）：G01 的 Express 正则把 Java 的 `row.get("state")`
误判为 GET 路由，产生 10 条假重复。已限定「仅非 Java 文件使用 Express 正则」
且路径必须以 `/` 开头。修复后 G01 恢复 4 PASS / 0 FAIL。

## 测试与证据

```
A0 StudyweaveA0ApplicationTests   2 PASS
A0 A0DefaultProfileTest           3 PASS
A0 EffectiveConfigGuardTest       4 PASS
A1 A1FlowIntegrationTest          12 PASS
A1 A1ResendCooldownTest            2 PASS
合计 23/23 PASS
```

环境：JDK 21.0.2、MySQL 8.0.46（隔离库 studyweave_a0，127.0.0.1:13306）。
证据目录：`tests/evidence/run-tests-<stamp>/`（surefire 原始报告 + 完整日志 + 退出码）。

## 边界

- 本文件不代表审计结论，只记录我方整改动作与验证范围。
- 仅 C5-A1-09（P2）未整改；P1 八项全部有代码整改，其中七项有实测，
  A1-08 的会话替换（501）明确留待后续。
- 不得据此宣称审计通过：审计方仍需独立复核，且未做真实浏览器端到端与启用验证。
- 未做真实浏览器端到端、未启用真实邮件、未部署。

---

# C5-R3 第三轮复审整改（2026-12-04，GLM 接管后）

审计来源：`audit/e01-e03-20261204 @ c9620d7` 的
`reports/2026-12-04-C5-ae20dd7-auth-remediation-review.md`（C5-R3-01..07）。
整改基线：`development/chatgpt-c4-core @ 860151f`。

| ID | 级别 | 状态 | 实际整改与验证 |
|---|---|---|---|
| C5-R3-01 | P1 | 已整改并验证 | 失败计数与成功迁移改为单条条件 UPDATE（`state='ISSUED' AND attempts<5 AND expires_at>now`），不再用「读快照→独立事务计数」；并发 10 个错码恰好 5 个 401、5 个 400，DB attempts=5。 |
| C5-R3-02 | P1 | 已整改并验证 | `verify`/`issue` 不再是 `@Transactional`，不再在持有外层连接时开 `REQUIRES_NEW`；每条语句短事务。Hikari 池从 2 调整为 10（本地候选值），10 并发 issue 不再出现连接池等待 500。 |
| C5-R3-03 | P1 | 已整改并验证 | 新增 V6 `a1_auth_resend_guards`；`INSERT IGNORE` 建行后在 `SELECT ... FOR UPDATE` 内完成「冷却判断 + 时间戳占用」，10 个并发同地址 issue 恰好 1 个 202、9 个 429。 |
| C5-R3-04 | P1 | 已整改并验证 | `main()` 的 a1 profile 判定改为精确 token 匹配并解析 CLI `--spring.profiles.active=`；默认 A0 仍不注册 A1 bean/路由（A0DefaultProfileTest 3 项）。真实空库默认启动另由启动脚本证据核验。 |
| C5-R3-05 | P1 | 已整改并验证 | 新增 `JdbcTarget` 严格解析（精确 host/port/schema、拒绝 userinfo、参数白名单）与 `EffectiveConfigEnvironmentPostProcessor`（在 DataSource/Flyway 之前校验最终配置）；`EffectiveConfigGuard` 不再用 `url.contains`。9 项解析单测 + 5 项环境后置处理单测。 |
| C5-R3-06 | P1 | 已整改并验证 | 会话上限按 AUTH-A1-R3 改为 10；锁用户行后用 `SELECT ... FOR UPDATE` 当前读统计活跃会话，避免 REPEATABLE READ 旧快照。测试：预置 10 个会话后第 11 次登录 409，撤销 1 个后登录成功。 |
| C5-R3-07 | P1 | 已整改并验证 | `/auth/session` 查询加入 `u.status='ACTIVE'` 与 `absolute_expires_at > now`；禁用账号的既有会话返回 401，登录返回 403 ACCOUNT_NOT_ACTIVE。 |

## 产品规则对账（AUTH-03 / AUTH-A1-R3）

接管复核发现实现参数与已批准产品规则不一致，已按原合同修正（未改变产品规则）：

- 验证码有效期：10 分钟 → **5 分钟**；
- 每邮箱发送限制：仅每小时 5 次 → **每小时 5 次 + 每日 10 次**；
- 普通会话：12 小时绝对 / 30 分钟空闲 → **24 小时绝对 / 2 小时空闲**；
- 保持登录：无 → **30 天绝对 / 7 天空闲**；
- 并发会话上限：5 → **10**。

## 测试与证据

```
A0 StudyweaveA0ApplicationTests              2 PASS
A0 A0DefaultProfileTest                      3 PASS
A0 EffectiveConfigGuardTest                  4 PASS
A0 EffectiveConfigEnvironmentPostProcessorTest 5 PASS
A0 JdbcTargetTest                            9 PASS
A1 A1FlowIntegrationTest                    15 PASS
A1 A1ResendCooldownTest                      3 PASS
合计 41/41 PASS
```

环境：JDK 21.0.13.1、MariaDB 11.8.9（MySQL 兼容，隔离库 studyweave_a0，127.0.0.1:13306）。
证据目录：`tests/evidence/run-tests-20261204T133718Z/`（完整日志、surefire XML、退出码）。
进程级隔离证据：`tests/evidence/process-a0-a1-20261204T134415Z/`（默认 A0 空库启动 404/无业务表；显式 a1 profile 应用 V1–V6 并暴露 bootstrap）。
说明：本次环境没有 MySQL 8 与 Docker，使用工作区内 MariaDB 兼容层真实执行；SQL 已去除
`CAST(? AS JSON)`（MariaDB 不支持，MySQL 隐式转换等价）。这不代表 MySQL 8 环境验收通过。

## 仍未关闭（如实保留）

- 会话替换（满额后选择旧会话原子撤销并新建）仍为 501，属 A1 明确范围外。
- `GET /auth/receipts/{key}` 的调用主体绑定仍未实现（当前仅命令+摘要绑定）。
- 未做真实浏览器端到端、未启用真实邮件、未部署、未做 MySQL 8 复验。


---

# 同日后续切片：凭据持久化、会话替换与连接隔离（2026-12-04）

| 项 | 实现 | 验证 |
|---|---|---|
| 一次性凭据持久化 | V7 `a1_auth_proofs` + V9 `a1_auth_proof_consumptions`；验证成功写入 proof，注册/登录用唯一键 INSERT 原子消费，重启后仍有效 | 并发同 proof 注册恰好 `[201, 401]`；重复消费返回 PROOF_CONSUMED |
| 会话满额替换（AUTH-01 Q5） | V8 `a1_auth_replacement_intents`；满 10 会话时登录返回 200 `REPLACEMENT_REQUIRED` + 本人会话列表 + 单次意图，不再静默撤销或发放第 11 个会话；`POST /auth/session-replacement` 在一个事务内撤销所选会话并创建新会话、写 cookie | 预置 10 会话→登录 200/无 cookie/10 条列表；替换后仍为 10 个 ACTIVE、新 cookie；重放意图 409 REPLACEMENT_CONSUMED |
| Cookie 期限/路径 | maxAge 由 12h 改为 24h（普通）/30d（保持登录），Path=/；与 AUTH-A1-R3 绝对窗口一致 | 集成测试断言 Set-Cookie 存在；登出清理同路径 |
| 事务隔离 | Hikari `TRANSACTION_READ_COMMITTED`；避免 MariaDB 在 REPEATABLE READ 下对并发唯一键插入报 1020 快照冲突 | 41/41 全绿 |

证据：`tests/evidence/run-tests-20261204T133718Z/` 为 R3 主切片；本切片提交前再次执行 41/41 PASS。
说明：`READ_COMMITTED` 是应用连接级配置，不改变数据库全局设置。

---

# C5-R5 第五轮审计整改（2026-12-04）

审计来源：`audit/e01-e03-20261204 @ 9b9f19b` 的
`reports/2026-12-04-C5-dfbbe01-proof-session-replacement.md` 与
`reports/2026-12-04-C5-dfbbe01-replacement-receipt-addendum.md`（C5-R5-01..05）。

| ID | 级别 | 状态 | 实际整改与验证 |
|---|---|---|---|
| C5-R5-01 | P1 | 已整改并验证 | 替换兑换前先锁定 `a1_users` 行并重验 `status='ACTIVE'`；签发意图前也在同一事务锁定并重验账号状态。测试：签发后禁用账号，兑换返回 403 ACCOUNT_NOT_ACTIVE，无撤销/新建，意图仍为 OPEN。 |
| C5-R5-02 | P1 | 已整改并验证 | 兑换在同一用户锁内重新读取有效会话（空闲+绝对期限均有效），所选会话必须仍在列表中，且账号仍处于满额状态。测试：签发后使所选会话过期，兑换返回 409 SESSION_NOT_ACTIVE，原会话未被替换。 |
| C5-R5-03 | P1 | 已整改并验证 | V10 重建 proof 表，数据库只保存 `SHA-256("proof:"+proof_ref)`；消费在 `SELECT ... FOR UPDATE` 内裁决状态/有效期，唯一账本插入与 proof 状态同步在同一事务。测试：按摘要可查到 1 行，按原始 ref 查询为 0 行。 |
| C5-R5-04 | P2 | 已整改并验证 | 本切片提交后以固定 SHA 重新执行完整测试，保存 mvn 日志、surefire XML、退出码与迁移结果；见下方证据目录。 |
| C5-R5-05 | P1 | 已整改并验证 | 公共 `GET /auth/receipts/{key}` 对 `REPLACEMENT_REQUIRED` 回执将 `result_ref` 置空；登录重放只有在意图仍 OPEN、未过期、账号 ACTIVE 时才返回替换引用，否则 409 REPLACEMENT_INVALID。测试：回执查询 result_ref 为 null；意图消费后重放登录 409。 |

## 测试与证据

```
A0 23 PASS
A1 21 PASS（含 R5 新增 3 项）
合计 44/44 PASS
```

环境：JDK 21.0.13.1、MariaDB 11.8.9（MySQL 兼容，隔离库 studyweave_a0，127.0.0.1:13306）。
证据目录：`tests/evidence/run-tests-20261204T<stamp>-r5/`（固定开发 SHA、完整日志、surefire XML、退出码、Flyway V10 结果）。
说明：本轮仍在 MariaDB 兼容层执行，MySQL 8 复验开放；未做真实浏览器端到端（下一前端切片）。
