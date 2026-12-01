# RES-02 · 超时、重试与故障转移

状态：L1候选实施规范。依赖：SCH-02,RES-01,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
所有AI调用；处理网络失败并保护用户费用及任务语义。

## 2. 功能边界
允许未领取前重排；已领取后不自动重试；跨模型/价格需新授权，不能用旧quote。

## 3. 交互主流程
连接/读/总deadline→失败分类→确认未领取可重排→UNKNOWN进入对账→用户选择新候选并报价；已返回部分内容显示不完整。

## 4. UI布局及状态
失败消息保留已验证片段；按钮“重新尝试”先检查旧费用状态，“选择其他模型”展示新模型及预算。不能把部分回答标完整。

## 5. 前端组件与事件
FailureRecoveryCard(runState,billingState,retryOptions); AlternativeModelDrawer; emits retryDraft,selectAlternative,viewBilling。

## 6. 后端服务
FailureClassifier→RetryPlanner→ReconciliationService(02C)；SDK自动重试关闭，代理重试关闭；新的业务尝试生成new request_id，旧许可不复用；同任务step_key去重。

## 7. API
GET /ai/runs/{run_id}/dispatch; POST /ai/runs/{run_id}/retry-requests; POST /ai/runs/{run_id}/prepare

## 8. 数据实体
dispatch_jobs,parent_job_id；model_calls,model_dispatch_permits,billing_reservation_context

## 9. 业务规则与安全
只有未领取且可证明未发送时允许有界重排；已领取后即使HTTP超时也可能计费；UNKNOWN不自动重放；用户显式新尝试须说明独立费用并受新授权。

## 10. 算法及性能
候选退避 full jitter min(cap,base*2^attempt)；遵守Retry-After和总deadline；只用于无副作用且未领取路径；禁止重试风暴。

## 11. 计费
旧费用不因重试消失；新模型新报价；供应商超额平台承担按02C。

## 12. 独立验收用例
- RES-02-T01: 连接失败但已领取不自动重发。状态 NOT_RUN。
- RES-02-T02: 429收到后不静默转模型。状态 NOT_RUN。
- RES-02-T03: 部分流保留不标成功。状态 NOT_RUN。
- RES-02-T04: 退避不越deadline。状态 NOT_RUN。
- RES-02-T05: 新请求不同ID。状态 NOT_RUN。
- RES-02-T06: 旧价格不能复用。状态 NOT_RUN。

## 13. 失败与恢复
只有未领取且可证明未发送时允许有界重排；已领取后即使HTTP超时也可能计费；UNKNOWN不自动重放；用户显式新尝试须说明独立费用并受新授权。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
dispatch_jobs,parent_job_id；model_calls,model_dispatch_permits,billing_reservation_context；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
失败消息保留已验证片段；按钮“重新尝试”先检查旧费用状态，“选择其他模型”展示新模型及预算。不能把部分回答标完整。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
