# AUTH-A1 G05 验收映射覆盖索引（准备工作，非验收通过）

日期：2026-12-04。执行者：WorkBuddy。定位：G05「49条原验收映射」门禁的
**覆盖索引准备**，把已产出的真实候选证据映射到 P7-A1-ACCEPTANCE-EXECUTION.csv
的 49 条验收项，**绝不把候选证据标记为正式 PASS**。

## 数据来源（只读核对）
- 源：`project-management/preparation/P7-A1-ACCEPTANCE-EXECUTION.csv`，49 条，
  origin 分布 R9=22 / R6=18 / R7=9，全部 `actual=NOT_RUN`。
- 本索引：`A1-G05-acceptance-coverage.csv`（49 行，逐条对应）。

## 覆盖统计
| 类别 | 数量 | 说明 |
| --- | --- | --- |
| 已有候选证据 (CANDIDATE_EVIDENCE_ONLY_NOT_PASS) | 9 | G02/G03/G04 真实隔离库验证，但仅覆盖候选约束/锁/事务模式，非完整验收 |
| 待执行 (NOT_RUN) | 40 | 需业务代码、真实 HTTP、合同冻结或 S7 全局合并后执行 |

9 项有候选证据的映射：
- A1R9-01/05 → G02（outbox 唯一性、U64 边界）
- A1R9-12/13/14 → G03（不超卖、FK隐式锁、死锁重试）
- A1R9-17/18/19/20 → G04（inbox去重、缺失事件、旧事件、事件最小化）

## 为什么不是 PASS
1. 候选证据在隔离验证库、用合成数据、针对候选约束；生产/隔离 DDL 兼容、真实 HTTP
   端点、S7 全局合并、权限校验、客户端真实性均未验证。
2. 源 P7 CSV 的 `actual` 列仍为 NOT_RUN，未改动（冻结源保护）。
3. A1 合同未冻结，A0 独立验收待 ChatGPT 审计，正式验收门保持。

## 剩余 40 项待办分类
- API/命令语义类（06~11、15~16 等）：需 A1 BFF/命令业务代码 + 真实 HTTP。
- 旧字段/兼容类（02/04）：需旧凭证迁移授权、脱敏原件、SHOW CREATE TABLE 证据。
- 事件/消费者深化（dispatch.evidence、verification.rejected 专用路径）：需 G04 业务实现。
- 全仓冲突（A1R9-22）：需 S7 全局合并。

## 边界
本产物不关闭 G05，不改变队列状态，不伪造任何证据；供 Owner 冻结与 ChatGPT 审计参考。
