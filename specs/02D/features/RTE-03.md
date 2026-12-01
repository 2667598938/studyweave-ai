# RTE-03 · 多模型候选排序与可解释路由

状态：L1候选实施规范。依赖：02B,02C,02E。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
AI运营与学生；AUTO按任务能力、成本、延迟和质量选取候选。

## 2. 功能边界
不承诺所有市场模型可用；未取得授权或无价格/质量证据的模型排除。

## 3. 交互主流程
任务标签→硬过滤→归一化评分→稳定排序→模型候选→构建报价；无候选说明原因，不调用。

## 4. UI布局及状态
Owner路由规则编辑器：左任务类别列表，中规则表，右候选排除原因；模拟面板标示输入和策略版本，真实发布走审批。

## 5. 前端组件与事件
RoutePolicyEditor(version,rules,weights); CandidateExplanation(items,excluded); PolicyDiffDrawer；保存草稿、模拟、提交审批，版本冲突显示差异。

## 6. 后端服务
RoutePolicyService(Core)管理不可变版本及生效指针；Python CandidateSelector读取投影；Core许可校验权威版本；02E质量下限未具备时生产关闭。

## 7. API
GET/POST /owner/o12/route-policies; GET /owner/o12/route-policies/{policy_id}; POST /owner/o12/route-policies/{policy_id}/simulate; POST /owner/o12/route-policies/{policy_id}/activation-requests

## 8. 数据实体
route_policy_versions,route_policy_heads,route_decisions,route_decision_details；02B model_release_revisions

## 9. 业务规则与安全
权重非负且和10000bps；量纲归一、缺指标不当作0；成本上界与质量最低值先过滤；tie用model_id；策略切换版本绑定，不隐式扩大consent。

## 10. 算法及性能
候选score=sum(w_i*s_i)/10000；质量、成本逆向、延迟逆向均0..10000；冷启动只用经批准的基线，不在线盲探索；记录版本及排除原因。

## 11. 计费
模拟使用本地fixture 0学生YC；排序使用成本上界而非供应商营销价。

## 12. 独立验收用例
- RTE-03-T01: 未授权模型排除。状态 NOT_RUN。
- RTE-03-T02: 缺质量证据排除。状态 NOT_RUN。
- RTE-03-T03: 同分排序稳定。状态 NOT_RUN。
- RTE-03-T04: 策略权重非法拒绝。状态 NOT_RUN。
- RTE-03-T05: 过期策略不能领取。状态 NOT_RUN。
- RTE-03-T06: 模拟不触发外部调用。状态 NOT_RUN。

## 13. 失败与恢复
权重非负且和10000bps；量纲归一、缺指标不当作0；成本上界与质量最低值先过滤；tie用model_id；策略切换版本绑定，不隐式扩大consent。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_policy_versions,route_policy_heads,route_decisions,route_decision_details；02B model_release_revisions；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
Owner路由规则编辑器：左任务类别列表，中规则表，右候选排除原因；模拟面板标示输入和策略版本，真实发布走审批。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。
