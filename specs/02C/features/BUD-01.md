# BUD-01 · 用户报价、费用上限与任务预算授权

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
U18/U19/U20/U23；P09/P12/P26；billing.quote/create-consent

## 产品目标与功能边界
用户知道一次对话/任务最多消耗多少YC，不对复杂任务无限扣费。AUTO本地路由成功不需要报价；LOCAL_ONLY不创建外呼报价。

## 视觉设计与布局
AI输入框显示执行模式、选中模型、费用上限（不是承诺实际费用）；报价抽屉列输入上界、输出上界、工具步数、已授权预算、有效期。超预算提供缩短上下文或改为本地。

## 交互流程与UX
本地路由→需要外呼时构建规范化payload摘要→按模型能力给出保守上界→报价→用户确认一次或任务预算→服务端保存授权；模型或价格变化重新确认。

## 前端组件与状态契约
QuoteDrawer props quote, remaining, mode; emits authorize, cancel, shorten。BudgetMeter 显示已用+预占+剩余，禁止将预占显示成实际消费。

## 后端领域服务
QuoteService 依据可信tokenizer/供应商保守上界，固定模型、payload_hash、上限、价格、有效期；ConsentService 校验当前用户、授权范围和证据，建立task_budgets。

## 数据库实体与数据所有权
billing_quotes, billing_consents, task_budgets；任务预算授权不可变，停止后不准新增预占；现存结算继续。

## API接口契约
POST /billing/quotes；POST /billing/quotes/{id}/confirm；GET /billing/tasks/{budget_id}；POST /billing/tasks/{budget_id}/cancel。

## 业务规则与算法
报价本身不外呼、不预占；无可靠上界的模型不接受报价；一次性授权绑定一个quote，任务授权绑定允许模型/价格版本、用途、最大YC、最大步数和有效期。每次外呼仍有子报价。

## AI融合与执行边界
HYBRID先本地；指定模型也不意味着每个命令外呼；任何辅助模型必须明确付款方并遵守用户隐私/模式。

## 计费与成本
用户确认的上限不是实际扣费；用户无需在既有授权范围内反复弹窗；平台主动质检不进入学生额度。

## 安全权限
主体由会话确定，服务端验证任务归属；quote不存原始提示词；不可伪造payload_hash或预算上限。

## 异常与恢复
报价过期、价格变化、预算取消、会话切换时拒绝；缺可信tokenizer或输出硬上限时提示不支持。

## 验收测试
本地0 YC且0外呼；未确认无预占；篡改quote拒绝；过期重新报价；任务预算取消不清除在途。

## 具体接口映射
- `POST /billing/quotes` — `c02_createQuote`
- `POST /billing/quotes/{id}/confirm` — `c02_confirmQuote`
- `GET /billing/tasks/{budget_id}` — `c02_getBudget`
- `POST /billing/tasks/{budget_id}/cancel` — `c02_cancelBudget`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|BUD-01-T01|本地执行|问今日时长，规则命中|无外呼无quote无YC账本变化|
|BUD-01-T02|未确认|外部教学询问后取消报价|没有预占或供应商调用|
|BUD-01-T03|报价篡改|修改max_yc或payload hash|拒绝|
|BUD-01-T04|过期报价|expires_at<=UTC|要求重新报价|
|BUD-01-T05|任务取消|有一笔在途，取消任务|不新增预占，在途结算仍进行|
|BUD-01-T06|上界未知|无可靠max_output或reasoning cap|拒绝收费外呼|
