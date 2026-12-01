> D14/D15 已修订本地AI计费语义；正式DDL/API及其他旧引用仍待S5迁移。本文件测试均未运行。

# AGD-01 · Agent多步骤调度与辅助模型出站治理

状态：L1候选实施规范。依赖：RTE-02,02B,02C,P12。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
AI任务执行、教师与所有者助手；对每个子调用统一应用模式、授权、预算和工具隔离。

## 2. 功能边界
不重复设计完整Agent状态机；P12后续负责DAG/检查点/工具审批；此处仅约束每个外部推理步骤及辅助服务。

## 3. 交互主流程
运行时提出step→验证工具及场景→本地/外部分类→检查父任务剩余步数和预算→单步prepare/quote/reserve/permit→记录回执；停止后不发新步骤。

## 4. UI布局及状态
任务详情展示步骤类型、实际执行来源、预算剩余、等待审批、失败和未知状态；Owner仅脱敏轨迹，不可直接读取学生原文。

## 5. 前端组件与事件
AgentDispatchTimeline(steps); TaskBudgetStatus; StepApprovalLink；本地步骤按D14/D15展示实际来源与计量，学生扣额度、Owner仅计量，平台质量调用标平台承担。

## 6. 后端服务
DispatchFacade唯一外呼入口；ProviderAdapter与外部embedding/OCR/语音/rerank客户端全部经EgressGuard；Core重新验证任务模式和预算；网络策略禁止绕过。

## 7. API
GET /ai/runs/{run_id}/dispatch; POST /internal/routing/step-intents; 02B permits/claim及02C reserve复用

## 8. 数据实体
agent_steps,tool_runs,model_calls,dispatch_jobs,run_dispatch_controls

## 9. 业务规则与安全
每个子step唯一step_key+attempt；模型建议不能授权；禁止本地模式所有外部辅助调用；平台内部质检许可未完成时生产关闭，不能借用户授权。

## 10. 算法及性能
父任务预算按02C分配且限制step数；环路、重入和任务图完整性后续P12；本批只校验每步deadline、祖先授权及取消版本。

## 11. 计费
平台运营/必要质量调用归平台费用；学生任务按显式授权；跨模型候选需新consent；未知子步不能重放。

## 12. 独立验收用例
- AGD-01-T01: Agent直接SDK被网络层拒绝。状态 NOT_RUN。
- AGD-01-T02: LOCAL_ONLY外部embedding拒绝。状态 NOT_RUN。
- AGD-01-T03: 取消后子步骤不能领取。状态 NOT_RUN。
- AGD-01-T04: 同一步重复不双发。状态 NOT_RUN。
- AGD-01-T05: 平台质检不扣学生。状态 NOT_RUN。
- AGD-01-T06: 独立测验子工具不泄题。状态 NOT_RUN。

## 13. 失败与恢复
每个子step唯一step_key+attempt；模型建议不能授权；禁止本地模式所有外部辅助调用；平台内部质检许可未完成时生产关闭，不能借用户授权。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
agent_steps,tool_runs,model_calls,dispatch_jobs,run_dispatch_controls；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
任务详情展示步骤类型、实际执行来源、预算剩余、等待审批、失败和未知状态；Owner仅脱敏轨迹，不可直接读取学生原文。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
