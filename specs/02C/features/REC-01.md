# REC-01 · 未知费用与账单异常对账

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O17/O18/O02；P25/P26；owner.billing.reconcile.request

## 产品目标与功能边界
解决断流、超时、供应商账单延迟、回执丢失等未知费用；不因为任务显示失败就自动退款。

## 视觉设计与布局
/owner/o18/reconciliation；按未知年龄、供应商、币种、用户影响筛选；详情显示许可、证据、预占、供应商账单匹配与处理建议；敏感字段脱敏。

## 交互流程与UX
自动发现UNKNOWN/冲突→创建幂等case→拉取受权供应商账单或人工证据→匹配request→提出结算/无发送释放/平台承担建议→独立复核→执行原结算服务。

## 前端组件与状态契约
ReconQueue props filters, cursor; emits openCase。ReconDecisionForm props caseVersion, evidenceRefs, allowedActions; emits submitReview，不提供任意修改余额入口。

## 后端领域服务
ReconciliationService 以请求+异常类型唯一建案；EvidenceMatcher 严格匹配供应商请求号、模型、时间、币种、账户；无法逐条匹配的汇总账单只标差异。

## 数据库实体与数据所有权
reconciliation_cases 沿用；billing_recon_links 新增关联及版本/证据；终态修正使用补偿流水及独立退款业务，不覆盖旧账。

## API接口契约
GET /owner/o18/billing-cases；POST /owner/o18/billing-cases/{id}/resolution-requests；复核依赖O02。

## 业务规则与算法
UNKNOWN超过SLA仅告警升级，不自动释放；若平台决定主动补偿，保留原预占的财务责任，另发平台补偿grant且防止重复补偿；核验完成后原账按规则结算。

## AI融合与执行边界
AI可摘要脱敏差异、提出待核验建议；禁止将AI猜测作为核销证据。

## 计费与成本
采购真实账单与估算分开，差异不得直接转嫁学生。

## 安全权限
财务提案、独立审核、审计；只允许既定操作类型；不展示用户聊天内容。

## 异常与恢复
供应商无细粒度账单时记录不可归因差异，继续对账；证据不一致阻断执行；重复审批不重复扣费。

## 验收测试
超时不释放、重复建案、汇总账单不可强行分摊、证据冲突、终态重复、独立补偿。

## 具体接口映射
- `GET /owner/o18/billing-cases` — `c02_listBillingCases`
- `POST /owner/o18/billing-cases/{id}/resolution-requests` — `c02_requestResolution`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|REC-01-T01|超时|UNKNOWN已超过24h|告警但不自动退款|
|REC-01-T02|重复建案|同请求异常类型多次发现|唯一case|
|REC-01-T03|汇总账单|无法定位请求号|不按比例伪造个人账单|
|REC-01-T04|证据变化|审批后证据hash变化|STALE，不能执行|
|REC-01-T05|独立补偿|已终态用户反馈错账|新补偿流水，不改原ledger|
|REC-01-T06|越权审核|请求者本人审批|拒绝|
