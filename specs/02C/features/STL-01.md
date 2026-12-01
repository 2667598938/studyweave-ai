# STL-01 · 实际结算、取消与过期释放

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
U23/O18；P25/P26；internal.billing.settle

## 产品目标与功能边界
按真实用量扣费，多余预占归还；已过期额度不得复活。取消不等于免费或供应商退款。

## 视觉设计与布局
消费详情显示原始用量、倍率版本、预占、实扣、释放、释放时已过期、平台承担差额及对账状态；单条记录随状态刷新。

## 交互流程与UX
收到可信终态证据→锁reservation和allocations→按原价重算→按原分配顺序消费→释放剩余（已过期转expired）→采购成本结算→Outbox/用户账单。

## 前端组件与状态契约
BillingDetail props reservation, usage, allocationLines; emits refresh, reportIssue。状态 PENDING/UNKNOWN/SETTLED/RELEASED；取消按钮说明在途仍可能产生费用。

## 后端领域服务
SettlementService 仅执行一次最终账本变化，预算 allocated减少全额、settled增加实际；CostHoldService记录原币已知支出，超过上限冻结预算并登记差额。

## 数据库实体与数据所有权
quota_ledger, quota_allocations, quota_grants, quota_reservations, task_budgets, billing_cost_holds, billing_settlement_records；唯一reservation终态记录。

## API接口契约
POST /internal/billing/settle；POST /internal/billing/release；GET /billing/requests/{request_id}。

## 业务规则与算法
用户实扣=min(经核验YC,max_yc)，超出差额平台承担且可审计；未发送只有权威证明才释放；UNKNOWN保留预占；部分回答按可信usage及公示规则结算，平台质量纠错另走补偿。

## AI融合与执行边界
AI只上报执行状态和用量证据，不直接写用户账本；用户取消传递Agent停止信号，不盲目清除费用。

## 计费与成本
同一次请求聚合所有计量项后取整；不同实际外呼分别计费；价格快照不可变。

## 安全权限
对账证据绑定permit/claim；无发送许可的本地执行无扣费记录；禁止人工直接改ledger历史。

## 异常与恢复
重复settle同hash返回原结果；不同hash进入冲突；DB提交后回执丢失可查询；grant到期释放入expired；费用超限不超扣。

## 验收测试
12000YC报价实际9000释放3000、过期释放、UNKNOWN保留、终态重复、供应商超限、取消与结算竞态。

## 具体接口映射
- `POST /internal/billing/settle` — `c02_settle`
- `POST /internal/billing/release` — `c02_release`
- `GET /billing/requests/{request_id}` — `c02_getBill`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|STL-01-T01|正常结算|预占12000实耗9000|扣9000释放3000|
|STL-01-T02|到期释放|预占80，grant到期，实耗30|余50计expired，不复活|
|STL-01-T03|未知费用|领取后连接中断|保留全部hold|
|STL-01-T04|超额|预占100实际150|扣100，waived50，真实采购成本记全|
|STL-01-T05|重复结算|提交后响应丢失，重复同hash|同结果、无重复流水|
|STL-01-T06|取消竞态|取消和终态同时执行|仅一次终态，既有费用核实后结算|
|STL-01-T07|未发释放|已领取却无未发送证明|拒绝release|
