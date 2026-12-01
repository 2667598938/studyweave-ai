# SRC-08 · 权利暂停、投诉与撤回传播

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

发现版权争议、来源错误、授权范围变化或安全事故时，必须先限制使用，再处理分布式索引与历史内容。

## 2. 功能边界

平台内部暂停/撤回不等同司法认定或宣告许可撤销。支持限制性立即阻断、权利投诉调查、影响清单、删除/隔离任务、恢复独立审核。保留最少审计证据，不能承诺撤回已下载离线包、第三方已收到数据或训练权重。

## 3. UI视觉规格

所有者O05/O08下「来源风险」：投诉编号、来源、范围、状态、时间、责任人；源详情红色状态条展示阻断生效点；影响页按知识/题库/动画/图谱/索引/缓存/外部调用分类，逐项显示PENDING/ACKED/FAILED/NOT_APPLICABLE；恢复按钮仅发起审批。

## 4. UX与业务操作路径

收到投诉→受权人员MFA同步暂停→权利头epoch递增、状态BLOCKED、风险记录与Outbox同事务→全部新读取/解析/索引/外部调用拒绝→异步发现依赖与清理→记录各消费者回执→调查结案或提出新授权→独立复核并重建衍生版本。

## 5. 前端实现

RightsIncidentPanel、ImpactTree、PurgeProgressTable、SuspendConfirm、RestoreRequest；props incident, affectedCounts, receipts；emit suspend, refresh, retryCleanup, requestRestore。数字注明快照时间和未知范围。

## 6. 后端实现

RightsEmergencyService（同步限制，继承02F-R1）→RightsHeadRepository→Outbox；ImpactPlanner沿依赖反查，PurgeWorker按目标消费者幂等处理，Core记录回执。恢复使用SRC-02，不另建授权。

## 7. API接口

kgSuspendSource、kgGetRightsIncident、kgListImpacts、kgAckCleanup；投诉提交沿现有客服/举报入口映射，不允许普通用户直接阻断。

## 8. 数据库

kg_rights_incidents保存作用域、原因码、原epoch、新epoch、证据、状态；kg_cleanup_tasks按incident+consumer+artifact唯一，记录目标epoch、回执hash、尝试与状态。

## 9. 业务规则与事务

暂停采集与暂停全部用途分离（FETCH_ONLY/ALL）；ALL必须阻断权威读取，不依赖异步删索引成功。恢复不复活旧manifest或旧许可；新epoch必须重新核验。删除物理对象前检查法定留存/合同及其他引用，记录隔离与删除区别。

## 10. AI融合

可由所有者AI助手生成影响报告草稿，但不能自行恢复授权；不发送受限原文。

## 11. 算法与性能

反向索引按source_item→snapshots→manifest deps→artifact；事件按epoch单调处理，消费者先比较epoch再执行；已领取/外发的数据进入事故追踪，无法保证撤回。

## 12. 计费

清理和质量纠错平台承担；不向学生扣费；平台对外传输事故独立成本记录。

## 13. 权限与安全

紧急限制仅有专用权限+MFA+事件原因；恢复需独立审核；不暴露投诉人身份；审计与法定留存例外单独控制。

## 14. 失败与恢复

消费者失联则清理待处理，不解除读门；重试幂等，回执必须携带目标epoch和对象hash；恢复需新授权证据与独立审查；训练权重影响须停止相关模型使用并专项处理。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-08-T01|紧急阻断|普通审批队列拥堵|Core事务立即生效|
|SRC-08-T02|索引清理失败|旧chunk仍存在|检索出站拒绝|
|SRC-08-T03|迟到事件|旧epoch清理回执|不得覆盖新状态|
|SRC-08-T04|恢复旧授权|旧manifest直接复用|拒绝|
|SRC-08-T05|离线包|用户已下载|提示不可保证远程删除，记录风险|
|SRC-08-T06|多来源资产|一个来源暂停|整个版本暂不可用|
|SRC-08-T07|幂等清理|同事件重复消费|单一任务及回执|
|SRC-08-T08|普通学生调用暂停|无专用权限|403，无状态变化|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
