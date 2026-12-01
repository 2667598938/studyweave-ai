# SCH-02 · 公平排队、并发租约与取消

状态：L1候选实施规范。依赖：SCH-01,02B,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生、Agent和运营；在资源紧张时有界等待，避免请求无限堆积。

## 2. 功能边界
一个逻辑步骤一个dispatch job；付费优先可配置但不饿死基础用户；不自动重放已领取的外呼。

## 3. 交互主流程
请求进入有界队列→按租户/用户公平调度→领取短租约→重新校验模式/报价→限流→预占/许可；取消或超时停止。

## 4. UI布局及状态
AI消息显示排队状态、等待时长、取消按钮；队列位置只能标近似；Owner显示年龄分布、租约、过期与拒绝数。

## 5. 前端组件与事件
QueueStatus(runId,state,elapsedMs,cancelable); SchedulerQueueTable；取消按钮需显示“停止新步骤，已发起调用可能仍结算”。

## 6. 后端服务
SchedulerWorker + Core AdmissionService；MySQL durable job SKIP LOCKED短事务，Redis仅唤醒/容量；worker fencing_token 防旧租约写；所有远程操作在事务外。

## 7. API
GET /ai/runs/{run_id}/dispatch; POST /ai/runs/{run_id}/cancel (复用); GET /owner/o12/scheduler/metrics

## 8. 数据实体
dispatch_jobs,dispatch_capacity_leases,run_dispatch_controls；model_calls,model_dispatch_permits

## 9. 业务规则与安全
WAITING→LEASED→PREPARING→CLAIMED→DONE/UNKNOWN；未领取可超时回队列（同job、递增fence、新quote按需）；CLAIMED绝不重新调度；租约过期不证明外呼结束。

## 10. 算法及性能
DRR按用户轮询，cost=请求token上界的有界权重，量子配置，deadline先过期；队列上限、单用户等待上限、age告警；候选公平指标最大等待和Jain指数。

## 11. 计费
排队前只报价不预占；worker拿到容量后再reserve；超时且未领取可释放；UNKNOWN保留成本、隔离并发槽或运营复核。

## 12. 独立验收用例
- SCH-02-T01: 队列满立即拒绝。状态 NOT_RUN。
- SCH-02-T02: 取消等待无扣费。状态 NOT_RUN。
- SCH-02-T03: 租约过期旧worker写入失败。状态 NOT_RUN。
- SCH-02-T04: 领取响应丢失不重发。状态 NOT_RUN。
- SCH-02-T05: 不同用户轮询不饿死。状态 NOT_RUN。
- SCH-02-T06: 重启后恢复待调度任务。状态 NOT_RUN。

## 13. 失败与恢复
WAITING→LEASED→PREPARING→CLAIMED→DONE/UNKNOWN；未领取可超时回队列（同job、递增fence、新quote按需）；CLAIMED绝不重新调度；租约过期不证明外呼结束。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
dispatch_jobs,dispatch_capacity_leases,run_dispatch_controls；model_calls,model_dispatch_permits；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
AI消息显示排队状态、等待时长、取消按钮；队列位置只能标近似；Owner显示年龄分布、租约、过期与拒绝数。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
