# 研发实现与接口时序细化

## 1. 纵向切片：查询今天学习时长
Web `AiComposer` POST /ai/runs，Core先登记run控制与认证主体，AI记录route_decisions，规则匹配learning.duration.query，按用户时区算UTC区间，调用Core已有 /learning/duration。Core查询有效学习区间，裁剪至[begin,end)，排序合并，sum持续秒。返回seconds、as_of、timezone、coverage、pending_sync、metric_version（实际与R2 DTO核对扩展），AI模板渲染并写入run_events。无记录≠离线未同步；后者提示部分数据。测试用真实外部网络spy与账本前后快照；仅本地0 YC。前端不把路由预测“LOCAL”当已完成结果。

## 2. Java Controller/Domain/Repository 候选
OwnerRoutingController→RoutePolicyApplicationService→PolicyVersionAggregate/PolicyHeadRepository；OwnerCircuitController→CircuitApplicationService→CircuitRepository；RunModeController→DispatchControlService→RunDispatchControlRepository；PermitService扩展validateRouteGate，必须在Core领取事务内执行。DAO SELECT FOR UPDATE 按INTEGRATION锁序。O02执行器以批准hash及expected_revision调用service，不从前端直接publish。内部服务传递trace_id和受限scope；任何不确定写操作先按幂等键查询。

## 3. Python 调度类与接口
- `HybridRouter.decide(request, policy_snapshot) -> RouteDecision`：只返回候选，不具备执行权限。
- `ContextAssembler.prepare(run, candidate, exclusions) -> PreparedPayloadRef`：取版本与ACL、计算硬上界，冻结加密payload；报价服务核验。
- `Scheduler.enqueue(run, step_key, quote_ref, deadline)`：锁scope gate，去重、计数、deadline；DRR选候选，租约及fence同事务。
- `DispatchFacade.execute(job, fence)`：校验lease→限流→持久化model_call→Core reserve→issue→claim→尝试发送一次→回执；核心业务调用在事务外；仅首次成功领取的执行上下文发送。
- `ProviderAdapter.send_once(prepared_bytes, timeout)`：关闭SDK重试；固定白名单端点、凭据由02A管理；返回stream及规范化usage evidence；无可信final时UNKNOWN。代理、服务网格也不得透明重试。
- `EventWriter.append_verified(run, type, data)`：AI事务锁run、分配seq、插入run_events；广播为提示，失败不丢权威事件。

## 4. 并发执行伪代码（不是生产代码）
```text
job = lease_waiting(scope, fence, deadline)
if cancelled_or_stale(job): close_without_send(job); return
if !rate_and_capacity(job): requeue_before_claim(job); return
reserve = Core.reserve(quote, consent, request_id)
permit = Core.issue(reserve, run_versions, payload_hash, job_fence)
claim = Core.claim(permit, same_binding)
if claim.response_lost: mark_unknown(); retain_hold(); return
if !claim.granted: prove_no_claim_and_release(); return
persist_dispatching_once(job, claim)
try: adapter.send_once(payload_bytes)
except uncertain: mark_unknown(); reconcile(); return
verify_and_settle_using_original_price()
```
如果claim已经成功但本地持久化失败，仍归UNKNOWN，不能重发。容量释放与费用释放是两条独立状态线。Redis并非跨MySQL事务。真实发送之前强制网络出口白名单与服务认证；无法依赖仅在代码里约定的Facade。

## 5. 前端状态/尺寸
Vue3 `features/ai` 的 composer/store/useRunStream；Pinia仅缓存视图状态，后台权威数据由API更新。SSE `lastSeq`用字符串/BigInt，生成态不持久化未经核验片段，重连先snapshot或回放。取消、模式变更、报价确认使用独立pending状态；重复点击禁用并幂等。Owner `features/owner/routing` 建立PolicyEditor/CircuitPanel/QueueTable/ContextInspector，共用Design System。1440×900桌面侧栏224、内容弹层右宽400、表格行高48；1280保持主要列，低优先列入详情；390×844底部操作区44px触控，表格转摘要+详情，审批表全屏。候选色#315BEA品牌、#7950D8 AI、#169873正常、#D97706未知、#DC2626阻断；不只靠颜色表达状态。所有数据必须有时间/单位/来源，不能把演示指标显示成真实指标。

## 6. 验收层级
纯逻辑测试→契约测试→Testcontainers MySQL并发/事务故障注入→Redis Cluster同slot及跨slot拒绝→外部adapter spy/网络出口→Playwright桌面移动、断流/重连/取消→真实供应商隔离小额sandbox（另行授权）→02E教学质量及发布门。任何失败都阻止对应生产能力；未执行的测试仍NOT_RUN。