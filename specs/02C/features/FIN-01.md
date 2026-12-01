# FIN-01 · 平台成本预算、限额与成本监控

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O12/O17/O01；P26/P28/P29；owner.cost.budget.request

## 产品目标与功能边界
平台所有者限制每个供应商采购支出，区分学生付费请求、平台探测、内部质检、本地推理。用户有余额不代表平台有采购预算。

## 视觉设计与布局
/owner/o12/budgets；供应商/原币/周期筛选，显示cap、reserved、settled、已知超额、UNKNOWN、账单差异；不得将不同币种直接相加。

## 交互流程与UX
选择预算周期→录入原币cap→独立审批→启用预算→每次外呼双重预占→临界预警→不足拒绝→对账→关闭周期（在途保留）。

## 前端组件与状态契约
CostBudgetTable props rows, asOf; emits requestChange。BudgetGauge 同时显示预占和已结算；超额红色+文本，未结算不冒充0。

## 后端领域服务
PlatformCostBudgetService 校验每供应商币种周期唯一、窗口无重叠；锁行；额度变更不得低于现有已承诺；超额冻结且不允许新增。

## 数据库实体与数据所有权
billing_cost_budgets/holds, cost_versions；02A platform_probe_budgets 独立专用，汇总投影防重复计费；后续平台质检许可独立于学生permit。

## API接口契约
POST /owner/o12/cost-budgets；GET /owner/o12/cost-budgets；GET /owner/o12/cost-summary。

## 业务规则与算法
正常 cap>=reserved+settled；超额用 overage_minor 记录真实差额，状态FROZEN；独立审批增加cap后迁移差额至settled并恢复需另审。02C仅学生外呼预算；平台内部质检生产门未实现时禁止外呼。

## AI融合与执行边界
所有者助手可读取脱敏成本、生成预警草稿；复杂分析由平台承担且另需平台许可。

## 计费与成本
成本币种与原始token独立；计算成本不等于实际付款；发票/账单差异保留。

## 安全权限
财务权限、限额变更审批、禁止通过拆多个预算绕过单供应商周期上限；全平台总额多币种治理在后续专项。

## 异常与恢复
跨周期在途仍结算原budget；新周期不能挪用旧预占；预算不足禁外呼；成本超限冻结；不自动追加预算。

## 验收测试
跨期、重复预算、预算不足、超额冻结、币种过滤、学生YC与平台探测隔离。

## 具体接口映射
- `POST /owner/o12/cost-budgets` — `c02_requestCostBudget`
- `GET /owner/o12/cost-budgets` — `c02_listCostBudgets`
- `GET /owner/o12/cost-summary` — `c02_getCostSummary`
- `POST /owner/o12/cost-budgets/{id}/amendment-requests` — `c02_requestBudgetAmendment`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|FIN-01-T01|采购预算耗尽|学生有额度，平台cap不足|拒绝新增外呼|
|FIN-01-T02|跨期|上周期hold本周期结算|原周期结算|
|FIN-01-T03|重复周期|同供应商币种交叠窗口|拒绝创建|
|FIN-01-T04|超额冻结|hold40实际60|真实60=settled增40+overage20，冻结|
|FIN-01-T05|变更cap|新cap低于承诺|拒绝|
|FIN-01-T06|币种统计|CNY、USD混合|分别汇总，禁止相加|
|FIN-01-T07|探测隔离|02A合成探测|不动学生账本|

本批新增的审批申请端点见API映射；实际审批执行仍依赖O02。
