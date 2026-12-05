# C6-01 · 认证回执原子领取与未知恢复

日期 2026-12-05（北京时间）。代码提交 `5509435182c2c41582377ed2ffe6923f611ea0b6`。依据 [C5-TX-01、C5-TX-02 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-04-C5-bf8e4b7-transaction-event-review.md) 和 [AUTH-A1-R9 合同汇合](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/AUTH-A1-R9-contract-convergence.md)。

Core 先单独提交带环境、操作、请求指纹和权威请求 ID 的意图，再通过同一行的数据库锁取得执行权。业务写入和最终回执同事务提交，完成更新检查原状态与迁移标记。新意图在取锁后仍为 `UNKNOWN` 时，可以继续同一个请求。已提交的回执沿用原请求 ID，拒绝回执保留原状态码与错误码。历史 `UNKNOWN` 继续可查，需核对原操作结果。V17 保留历史终态并将历史行标记为旧协议。

隔离模拟邮件只在数据库成功提交后交付。模拟进程内的投递状态无法跨进程恢复。真实渠道、正式独立验收及生产验证均为 `NOT_RUN`。

## 开发者实测

MySQL 8.0.46、Java 21。执行 `mvn -Dtest=A1FlowIntegrationTest,A1PlanOwnershipMigrationTest#v17KeepsLegacyUnknownNonReplayableAndPreservesTerminalReceipts test`，29 项通过，0 失败、0 错误、0 跳过。

- 在注册事务提交前主动中止 JDBC 连接。意图仍为 `UNKNOWN`，账户及注册事件只有恢复执行后才出现，沿用原请求 ID。
- 在 MySQL 已提交后、发出响应前注入中断。原回执可以核对，重试只返回原账户，注册事件只有一条。
- 在第一个注册事务提交前并发提交相同请求，两个执行线程得到同一结果。对同键拒绝两次调用，错误码、HTTP 状态和请求 ID 与回执一致，验证码尝试只计一次。
- 从 V16 迁移到 V17，历史终态保留，历史未知行无法作为新协议意图再次执行。

AUTH-A1 整项继续为部分实现。事件投影单调性、环境隔离、U64 边界与缺口恢复仍按 C5-EV 审计跟踪。
