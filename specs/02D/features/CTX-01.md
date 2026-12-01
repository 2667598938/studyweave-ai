# CTX-01 · 上下文编排、Token预算与请求准备

状态：L1候选实施规范。依赖：02C,RTE-02。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
AI运行时；为每次云端调用构建最小合法上下文及不可变请求。

## 2. 功能边界
系统指令、当前任务、选中内容、授权记忆/RAG、工具定义；不将全量档案发送供应商；本地截断不改变题义。

## 3. 交互主流程
读取授权快照→分层检索→过滤数据→序列化供应商payload→计算上界→冻结hash→02C报价；变化重建。

## 4. UI布局及状态
AI上下文抽屉显示使用的资料、知识点、记忆类别及可移除项；不显示内部安全提示词。预算超限时说明缩减哪些非必要内容。

## 5. 前端组件与事件
ContextInspector(items,estimate,expiresAt); AttachmentConsent; BudgetNotice；移除条目创建新draft，不修改已授权payload。

## 6. 后端服务
ContextAssembler→ACLFilter→PromptRenderer→AdapterTokenBounder→PreparedPayloadStore；模型上下文窗口扣除输出及协议开销；独立检索权限重查。

## 7. API
POST /ai/runs/{run_id}/prepare; GET /ai/runs/{run_id}/prepared/{payload_id}; 02C POST /billing/quotes 复用

## 8. 数据实体
prepared_payloads,prepared_payload_items；agent_runs, retrieval_chunks,memory_items；02C billing_quotes

## 9. 业务规则与安全
Canonical bytes hash绑定模型、adapter、工具schema、附件版本、输出上限；严格UTF8和拒绝NaN；引用已删除/失权即失效；外部辅助检索亦经过模式及授权门。

## 10. 算法及性能
优先级 P0系统/安全与任务 P1当前证据 P2近期历史 P3相关记忆；必需内容超限拒绝；摘要必须本地或独立批准，不把估计当硬上界。

## 11. 计费
准备与本地tokenizer0 YC；无可证明上界禁止报价；生成摘要若云端需另走授权；外呼payload hash必须完全一致。

## 12. 独立验收用例
- CTX-01-T01: 必需上下文超限拒绝。状态 NOT_RUN。
- CTX-01-T02: 删除记忆后旧payload失效。状态 NOT_RUN。
- CTX-01-T03: 同hash复现。状态 NOT_RUN。
- CTX-01-T04: 模型变更新hash。状态 NOT_RUN。
- CTX-01-T05: 附件未授权不外传。状态 NOT_RUN。
- CTX-01-T06: 无token硬上界不报价。状态 NOT_RUN。

## 13. 失败与恢复
Canonical bytes hash绑定模型、adapter、工具schema、附件版本、输出上限；严格UTF8和拒绝NaN；引用已删除/失权即失效；外部辅助检索亦经过模式及授权门。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
prepared_payloads,prepared_payload_items；agent_runs, retrieval_chunks,memory_items；02C billing_quotes；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
AI上下文抽屉显示使用的资料、知识点、记忆类别及可移除项；不显示内部安全提示词。预算超限时说明缩减哪些非必要内容。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
