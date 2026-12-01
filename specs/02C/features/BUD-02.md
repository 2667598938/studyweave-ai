# BUD-02 · 额度与采购成本双重预占

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O18/O12；P25/P26；internal.billing.reserve

## 产品目标与功能边界
防止多个浏览器、多Agent及并发模型请求透支同一个学生余额或平台采购预算。现有R2账本是唯一用户额度权威。

## 视觉设计与布局
学生侧显示预占、可用、实际消费；所有者侧显示按供应商/币种成本预算和排队情况。额度不足显示需要量与当前可用量，不自动充值。

## 交互流程与UX
校验子报价及授权→锁平台预算与用户钱包锁→按到期优先挑选grant→校验任务余额→事务写reservation/allocations/ledger/cost_hold→提交后签发02B许可。

## 前端组件与状态契约
BalanceBreakdown props grants, asOf; emits refresh。ReserveStatus 只展示结果，前端不决定grant分配。

## 后端领域服务
ReservationService 与 CostHoldService 在同一Core事务；幂等request_id+hash；固定锁顺序；余额与采购上限原子校验，失败全部回滚。

## 数据库实体与数据所有权
quota_grants/reservations/allocations/ledger/task_budgets 沿用；billing_wallet_locks, billing_cost_budgets, billing_cost_holds, billing_reservation_context 新增；每请求唯一hold。

## API接口契约
POST /internal/billing/reserve；既有 /internal/quota/reserve 禁止绕过双预占，迁移后仅代理同一服务。

## 业务规则与算法
grant按 expires_at非空优先、到期升序、id升序；锁按id升序，分配顺序另算；所有发放/过期/退款也先锁wallet。任务allocated+settled<=max。平台预算reserved+settled<=cap，异常费用单列。

## AI融合与执行边界
Agent每一步使用独立request_id与同一父任务授权；重复消息只复用已存在reservation，不新增发送许可。

## 计费与成本
学生与平台原币采购预算均成功才允许外呼；平台内部探测沿用02A专用预算，不借学生账本。

## 安全权限
内部mTLS服务主体；user从quote/consent解析；拒绝负数、超大整数、重复请求hash不一致；Redis仅预筛非权威。

## 异常与恢复
预占成功但签发失败，仅确认未领取时释放；死锁可有限重试整个未提交事务；Core故障禁止新增。

## 验收测试
100并发争抢额度、两个grant分摊、到期边界、同id重复、平台预算不足回滚、Redis不可用仍守恒。

## 具体接口映射
- `POST /internal/billing/reserve` — `c02_reserve`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|BUD-02-T01|并发防超扣|100个并发请求争100YC，单笔10|最多10个成功，守恒且平台预算一致|
|BUD-02-T02|多批次分摊|先到期300、无期限500，预占450|分配300+150，按固定ordinal|
|BUD-02-T03|双预占原子|用户余额充足、采购budget不足|全事务回滚|
|BUD-02-T04|同id重试|同request_id同hash提交两次|唯一reservation，账本一次|
|BUD-02-T05|幂等冲突|同request_id不同hash|409，不改原记录|
|BUD-02-T06|缓存失效|Redis不可用|Core权威校验，不超额|
|BUD-02-T07|到期边界|UTC等于expires_at|不可用于新预占|
