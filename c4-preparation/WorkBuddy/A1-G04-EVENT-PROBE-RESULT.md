# AUTH-A1 G04 事务事件真实验证（准备证据，非冻结实施）

日期：2026-12-04。执行者：WorkBuddy。定位：G04「事务事件/消费者」门禁的
**候选可行性验证**，不是正式业务代码、不关闭门禁、不冒充正式验收。

## 环境
- 隔离库 `studyweave_a1_contract_probe`（与 A0 库、生产物理隔离），MySQL 8.0.46。
- pymysql 真实事务，inbox+投影同事务提交/回滚；合成数据，无真实用户/邮箱/OTP。
- 脚本：`g04-schema.sql`（候选表）、`g04-event-probe.py`（可重复运行，自动清理）。
- 源：P6-A1-CONSUMER-CONTRACT.csv（atomicity: 投影与 inbox 同事务，
  consumer+event_key 去重，同ID异载荷/同语义异ID隔离）、
  AUTH-A1-R9-event-candidates.csv（payload_allowlist）。

## 验证项与结果（6/6 PASS，真实执行）

| 验收项 | 验证方法 | 结果 |
| --- | --- | --- |
| A1R9-17 重复事件去重 | 同 event_key 二次消费，inbox 主键冲突→整事务回滚，投影不变 | PASS：state 保持 CREATED，inbox 仅1行 |
| A1R9-17 同ID异载荷隔离 | 同 event_key 不同 payload 再次消费 | PASS：被去重拒绝，未覆盖投影 |
| A1R9-18 缺失事件读权威 | 权威态 REVOKED，迟到的 create 事件 | PASS：未复活已撤销会话 |
| A1R9-19 旧事件无证据 | account.created 无 policy_receipt_ref 证据 | PASS：仅记 inbox 标记，未写投影（无权威副作用） |
| A1R9-20 事件最小化 | 允许字段事件 / 含 OTP+邮箱+秘密事件 | PASS：允许字段通过；泄漏字段被拒(extra=email/otp/session_secret) |

## 过程真实性
首轮运行 0 PASS/1 FAIL——`payload_digest CHAR(64)` 存不下 SHA-512(128 hex)，
是探针 schema 自身的列宽缺陷；改 CHAR(128) 后 6/6 PASS。未掩盖。

## 边界与未决（仍 OPEN）
- 只验证了 6 个候选事件中的 account.created/session 相关的通用消费模式；
  dispatch.evidence 的预算关闭、verification.rejected 的失败计数未单独验证。
- gap_replay_rule 的"拉权威快照"用简化状态模拟，真实会话/epoch 查询需业务代码。
- G04 整体仍 OPEN；需 S7 全局合并、消费者真实实现与 ChatGPT 独立审计。
- pymysql 仅为测试工具，未引入生产依赖。

## 累计 A1 准备证据
- G02 候选约束 22/22 PASS、G03 双连接锁 4/4 PASS、G04 事务事件 6/6 PASS
- 审计整改 A0-SC-01/02 21/21 + 11/11 PASS，SC-03 缺口如实留 OPEN
- 所有产物均为准备工作，A1 正式验收项仍 NOT_RUN。
