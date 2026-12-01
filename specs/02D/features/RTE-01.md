> D14/D15 已修订本地AI计费语义；正式DDL/API及其他旧引用仍待S5迁移。本文件测试均未运行。

# RTE-01 · 本地优先与意图识别

状态：L1候选实施规范。依赖：RTE-02, RTE-03。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生、教师、Owner助手；首先判断能否用已有业务工具完成任务，避免不必要的云模型费。

## 2. 功能边界
今日时长、任务、余额、日历及确定性计算；复杂讲解不伪装成模板答案。

## 3. 交互主流程
用户输入→服务器身份/教学态→命令解析→本地分类与槽位→执行/澄清/外部报价；返回来源、数据时点、覆盖范围。

## 4. UI布局及状态
AI输入框下方显示智能/指定/仅本地；结果正文下显示“研序本地执行 · 实际消耗（研序Token）”，只在执行完成后出现；缺记录与未同步使用不同文案。移动端来源可展开。

## 5. 前端组件与事件
HybridComposer(mode,selectedModel,contextRef); RouteResultCard(decision,source,coverage); emits submit,clarify,requestAnalysis；等待、澄清、拒绝、完成互斥；切换模式不修改已运行调用。

## 6. 后端服务
HybridRouter→PolicySnapshotService(Core)→IntentRegistry→LocalExecutor；Core LearningQueryService执行资源ACL，模型不参与SQL；SlotParser校验IANA时区与半开区间；有效时间并集避免重复累计。

## 7. API
POST /ai/runs (复用); GET /learning/duration (复用); GET /ai/runs/{run_id}/route；POST /ai/runs/{run_id}/clarifications

## 8. 数据实体
agent_runs,route_decisions,tool_runs；route_policy_versions；route_decision_details

## 9. 业务规则与安全
先认证后分类，低置信度或槽位冲突澄清；否定、引用、复合写意图不直接执行；本地异常不得自动外呼；所有工具权限独立重查。

## 10. 算法及性能
规则命中优先，分类器候选阈值由验证集校准；离线区间标记partial；评测macro-F1、槽位准确率、误执行、覆盖率。

## 11. 计费
按D14/D15，本地AI查询、模板及平台自有模型按后台费率计量并扣学生额度；Owner仅计量不扣费；外部意图分类不是本地路径。

## 12. 独立验收用例
- RTE-01-T01: 输入“今天学了多久”网络spy计数0且学生按有效费率幂等结算、Owner钱包不变。状态 NOT_RUN。
- RTE-01-T02: “不要删除笔记”不执行。状态 NOT_RUN。
- RTE-01-T03: 跨用户resource拒绝。状态 NOT_RUN。
- RTE-01-T04: 离线数据标未同步。状态 NOT_RUN。
- RTE-01-T05: 本地查询失败不转云。状态 NOT_RUN。
- RTE-01-T06: 跨午夜及DST正确。状态 NOT_RUN。

## 13. 失败与恢复
先认证后分类，低置信度或槽位冲突澄清；否定、引用、复合写意图不直接执行；本地异常不得自动外呼；所有工具权限独立重查。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
agent_runs,route_decisions,tool_runs；route_policy_versions；route_decision_details；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
AI输入框下方显示智能/指定/仅本地；结果正文下显示“研序本地执行 · 实际消耗（研序Token）”，只在执行完成后出现；缺记录与未同步使用不同文案。移动端来源可展开。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
