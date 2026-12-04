# AUTH-A1 工程合同收敛准备（WorkBuddy，PREP 模式；非冻结、非实施）

日期：2026-12-04。执行者：WorkBuddy（C4 任务 AUTH-A1 主导方）。
控制分支：development/chatgpt-c4-core @ 38bdd03。
定位：C4 PREP 模式产物。按 D0 授权 §2「CONDITIONAL 任务授权合同收敛与测试准备」
及 C4 文件所有权（c4-preparation/WorkBuddy/ 为我方 PREP 路径）产出。
**本文件不冻结合同、不关闭任何门禁、不实施业务代码、不伪造接入。**

## 1. A1 当前门禁事实（如实登记）

| 项 | 状态 | 依据 |
| --- | --- | --- |
| 任务 state | AUTH-A1 = CONDITIONAL（未冻结） | IMPLEMENTATION-QUEUE.json |
| contract.state | P3_P5_P6_P7_PREPARATION_CANDIDATE_NOT_FROZEN | 同上 |
| x-contract-state | CANDIDATE_PENDING_OWNER_A1 | R8 OpenAPI |
| G01 路由唯一权威 | OPEN | P7-A1-GATE-STATUS.csv（C4-AUD 06 引） |
| G02 物理 DDL 及约束 | OPEN | 同上 |
| G03 全局锁与双连接 | OPEN | 同上 |
| G04 事务事件/消费者 | OPEN | 同上 |
| G05 49 条原验收真实证据 | OPEN | 同上 |
| G06 A0 独立验收及合同冻结 | 待 ChatGPT 交叉 REVIEW + Owner 冻结 | C4-AUD 06 |
| claim | UNCONFIRMED（双方 ACK 未完成） | 02-TASK-OWNERSHIP.json |

结论：A1 业务代码当前**不得实施**。本轮只做合同收敛与测试准备。

## 2. 合同源 blob 核验（真实 git hash-object）

A1 队列 contract.refs 全部 5 项 MATCH：

| 源 | blob SHA | 核验 |
| --- | --- | --- |
| AUTH-A1-R8-openapi-merged-candidate.json | c9314a0464bc… | MATCH |
| AUTH-A1-R9-physical-map.csv | c4e18ea5e430… | MATCH |
| AUTH-A1-R9-error-candidates.csv | 4ad138588376… | MATCH |
| AUTH-A1-R9-event-candidates.csv | 5c191ea9dad1… | MATCH |
| AUTH-A1-R9-acceptance.csv | f4661cafa7c0… | MATCH |

准备参考（非队列 refs）：P5-MIGRATION ffe9d3815…、P3-CONVERGENCE 9fe6c9580…、
core_schema.sql 687ca2653…。源未漂移。

## 3. 路由唯一权威（G01 准备，需真实 HTTP 证据才可关闭）

- 新协议 base `/api/v1`，9 个操作：`/auth/bootstrap`、`/auth/email/challenges`、
  `/auth/email/challenges/{id}/verify`、`/auth/register`、`/auth/login`、
  `/auth/session-replacement`、`/auth/session`、`/auth/logout`、`/auth/receipts/{request_key}`。
- 旧 R2 有 3 个同路径操作：POST `/auth/register`、`/auth/login`、`/auth/logout`，
  但语义不等价（旧 verification_required / access_token / Bearer 不能投影为新
  proof/session 语义）。
- 收敛决策候选（待 Owner 冻结）：同路径下 **新协议为唯一权威**，旧语义不得
  静默兼容；旧客户端升级义务保留，不宣称无兼容用户（P5 §接口）。
- 当前实测：A0 隔离底座对 8 条业务路径返回 404（已验收证据）。A1 实施后需以
  真实 HTTP 复测「9 新路径存在 + 3 旧语义不复活」，此项为 G01 关闭条件之一。

## 4. 物理 DDL（G02 准备，需真实 MySQL DDL 才可关闭）

- 20 个逻辑实体、12 物理映射；三项同名表 users/auth_sessions/outbox 必须单权威。
- 旧 `users.email/password_hash`：**禁止授权**（A1R9-02）；旧会话 refresh_hash/
  family_id/expires_at NOT NULL 不可填伪值。
- 无历史同名证据的映射（user_profiles/policy_document_versions/
  account_policy_receipts/auth_budget_reservations/auth_receipts 等）：
  不伪造运行表，标注「待 S7 核定」。
- outbox：event_key UNIQUE、id 仍 PK、aggregate_version BIGINT UNSIGNED（A1R9-05 U64）。
- **旧用户及邮箱凭证迁移**：P5 明确需独立备份恢复证据、增量/回填证据和授权，
  且「若发现旧数据先读 SHOW CREATE TABLE 不导出个人数据」。仓库 README 声明
  不含真实用户数据。因此本轮**不执行任何迁移**，仅登记迁移前置条件清单：

  1. Owner 授权迁移 + 提供脱敏原件/备份恢复证据；
  2. `SHOW CREATE TABLE` 读取旧结构、索引、约束、行数与数据来源；
  3. 独立备份与恢复演练证据；
  4. 增量/回填证据；
  5. 同环境单权威校验（不双写、不假 user_id）。

  在 1–5 未满足前，绝不把旧凭证接入新系统，绝不伪造迁移结果。

## 5. 13 种登录渠道适配层边界（不伪造接入）

按 ACCOUNT-01-channels.csv：A 批（EMAIL_OTP/EMAIL_PASSWORD/PASSKEY）、
B 批（PHONE_OTP/PHONE_PASSWORD/WECHAT/QQ）、C 批（DOUYIN/GOOGLE/MICROSOFT/
APPLE/GITHUB/WEIBO）。

- 已批准产品范围 ≠ 启用资格。enablement_gate 未满足的渠道**保持禁用**。
- 第三方接口未取得时：仅开发**适配层接口**（provider adapter 接口 + 明确的
  `NOT_CONFIGURED` 状态返回 + 测试替身），**不得伪造真实 OAuth/OTP 投递成功**。
- 适配层不得产生真实外呼、真实收费、真实 AI 调用；隔离模拟器需在响应中可
  明确识别为模拟（如 `provider_mode: SIMULATED`），禁止冒充生产结果。
- 本轮 A1 仅覆盖邮箱 OTP/注册/登录/BFF；其余 11 渠道按各自任务与资格门推进。

## 6. 事件与消费者（G04 准备）

6 个候选事件：auth.account.created.v1 / auth.session.created.v1 /
auth.session.revoked.v1 / auth.challenge.accepted.v1 / auth.dispatch.evidence.v1 /
auth.verification.rejected.v1。允许字段见源 CSV（无 OTP/邮箱/秘密外泄）。
事务-事件一致性与消费者合同需真实双连接测试（G03/G04），本轮不实施。

## 7. 移交给 ChatGPT / Owner 的开放项

1. 合同冻结决定（Owner）：G01–G05 是否以收敛后的候选为准冻结；
2. 复杂安全规则（ChatGPT）：OTP 限流/重放/nsq、统一密码、会话替换证明成员的
   不变量与审计；
3. 旧凭证迁移授权与脱敏原件（Owner）；
4. A0 交付 38bdd03 的交叉 REVIEW（ChatGPT）。

**本轮不声明任何 A1 验收通过。所有 A1R9-01…22 仍 NOT_RUN。**
