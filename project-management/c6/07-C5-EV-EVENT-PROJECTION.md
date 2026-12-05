# C6-01 · C5-EV 事件投影整改

日期 2026-12-05（北京时间）。代码提交 `4b356b533a9dc5cec16a6a0f1292c7244b1c92aa`。依据 [C5-EV-01 至 EV-04 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-04-C5-bf8e4b7-transaction-event-review.md) 和 [AUTH-A1-R9 事件候选合同](https://github.com/2667598938/studyweave-ai/blob/d6b256c5e1abf688c99378def9e182da1c255b13/engineering-spec/product-freeze/reviews/AUTH-A1-R9-contract-convergence.md)。

- EV-01。每个环境及消费者拥有独立事务锁。游标按旧版本条件单调推进，与 inbox 和缺口状态原子提交。同版本的不同事件归为旧事件，同键异载荷留存冲突证据。
- EV-02。Outbox、inbox、冲突、游标和缺口键均纳入环境。V18 保留无法归属的历史游标与缺口，旧 inbox 仅在留存的原事件唯一对应时补充环境，消费时重新核对摘要。
- EV-03。Java 使用精确整数计算，MySQL 按 `BIGINT UNSIGNED` 存储。验证越过 `2^63`、到达 `2^64-1`、末版本的旧事件及越界拒绝。
- EV-04。重复轮询跳过仍缺失前序的缺口，保留首次缺口证据。前序事件到达或同环境权威快照覆盖缺口后，正常轮询关闭缺口。用户及会话快照版本和业务写入同事务维护。旧会话创建事件无法推回已撤销会话。

## 开发者实测

Java 21、MySQL 8.0.46 隔离实例。均为 0 失败、0 错误、0 跳过。

| 验证 | 通过 | 覆盖 |
|---|---:|---|
| `A1FlowIntegrationTest`, `A1OutboxProjectionIntegrationTest`, `A1PlanOwnershipMigrationTest#v18RetainsUnmappedCursorsAndBackfillsOnlyCorroboratedInboxScope` | 34 | 真实双连接竞争和回滚、跨环境同键、U64 边界、连续缺口与撤销快照、V17 至 V18 中断续跑及历史归属。 |
| `A0DefaultProfileTest`, `StudyweaveA0ApplicationTests`, `A1ResendCooldownTest`, `PlanFlowIntegrationTest`, `PlanEvidenceIntegrationTest` | 19 | 默认隔离启动、验证码冷却及学习计划回归。 |

事件消费者沿用现有拉取入口。生产调度、生产数据迁移与正式独立验收为 `NOT_RUN`。AUTH-A1 整项仍为部分实现。
