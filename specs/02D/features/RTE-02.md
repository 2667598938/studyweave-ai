> D14/D15 已修订本地AI计费语义；正式DDL/API及其他旧引用仍待S5迁移。本文件测试均未运行。

# RTE-02 · 指定模型、智能模式及仅本地

状态：L1候选实施规范。依赖：RTE-01,02B,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生通过统一模型选择器控制实际推理，切换模型不丢历史。

## 2. 功能边界
指定模式只决定需要云推理时的模型，不强制所有操作外呼；仅本地禁所有第三方推理辅助服务。

## 3. 交互主流程
选择模式/模型→本地可满足先执行→确需云则候选→不可用时提示→授权后执行；显式进一步分析需通过策略。

## 4. UI布局及状态
模型选择器320px弹层，按能力、可用性、YC计量分组；顶部状态说明本地可用与云不可用；不可用模型保留历史标签而不允许发起。

## 5. 前端组件与事件
ModelPicker(models,mode,selectedId); ExecutionModeControl; AvailabilityNotice(reasonCode); emits select,modeChange,requestAlternative；区分本地结果与真实模型名。

## 6. 后端服务
ModePolicy、ModelEligibilityService、ProviderCapabilityRegistry；Core根据02A/B发布证据和身份核查；每次步骤和出站重新读取模式版本；仅本地切换禁止后续外呼。

## 7. API
GET /models (复用); POST /ai/runs (复用); POST /ai/runs/{run_id}/mode

## 8. 数据实体
agent_runs.mode,selected_model；route_decision_details；run_dispatch_controls

## 9. 业务规则与安全
LOCAL_ONLY 优先于显式模型请求；考场及隐私策略不能被模式覆盖；SELECTED 不可用不改选；已领取许可的在途费用仍结算；切换仅本地同时关闭任务新步骤。

## 10. 算法及性能
能力矩阵匹配 text/tools/vision/audio/context；模型评分仅在合法可用候选中；选择不可覆盖硬门。

## 11. 计费
外部调用使用02C quote/consent；本地AI按D14/D15后台费率计量，学生扣额度、Owner仅计量；更换模型/价格新授权。旧02C契约待迁移。

## 12. 独立验收用例
- RTE-02-T01: 仅本地禁止外部OCR/embedding/审查。状态 NOT_RUN。
- RTE-02-T02: 指定模型不可用不给替代收费。状态 NOT_RUN。
- RTE-02-T03: 切换本地后后续领取被拒。状态 NOT_RUN。
- RTE-02-T04: 旧模型历史仍显示。状态 NOT_RUN。
- RTE-02-T05: 显式进一步分析仍须预算。状态 NOT_RUN。
- RTE-02-T06: 考试态禁止答案工具。状态 NOT_RUN。

## 13. 失败与恢复
LOCAL_ONLY 优先于显式模型请求；考场及隐私策略不能被模式覆盖；SELECTED 不可用不改选；已领取许可的在途费用仍结算；切换仅本地同时关闭任务新步骤。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
agent_runs.mode,selected_model；route_decision_details；run_dispatch_controls；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
模型选择器320px弹层，按能力、可用性、YC计量分组；顶部状态说明本地可用与云不可用；不可用模型保留历史标签而不允许发起。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
