# Yanshi R3 02D · 模型调度与混合执行工程
继承R1 HYBRID、R2、R3 Batch01、02A/B/C。此为独立增量候选设计，不是源码，也不是全项目最终规范。首先阅读 contracts/INTEGRATION.md、API_NOTES.md；随后按 features/ 独立规格、OpenAPI、两份DDL和验收表实施。02E质量门、O02审批、平台通用许可、隐私和Agent完整状态机尚待后续。严禁生产上架、真实供应商调用、生产SQL或推送仓库未获授权。

## 豆包实施任务
1. 核对实际源码、R2路径和02A/B/C状态，记录冲突及迁移方案。保留原账本、运行时和permit；不要创建重复服务。2. 实现本地时长切片及模式开关，证明网络spy=0、真实账本不变。3. 在临时数据库运行DDL并完善迁移，整合Core权威模式控制及02B领取门。4. 完成payload准备、报价、队列、限流、熔断、故障转移、缓存和SSE。5. 对所有外部辅助模型入口进行出站审计。6. 运行reference测试及66项真实验收场景；补并发、Redis、网络、浏览器、教学与支付证据。7. 保存每项实际结果、失败、代码SHA、截图；不将候选配置、模拟指标、纯逻辑测试当成生产证据。


---

# 02D 共享权威契约：调度、上下文与出站治理

## 0. 范围与基线裁决
本批为 R3 02D 独立增量候选设计。实际读取 R1 HYBRID、R2 AI SQL/OpenAPI、02A凭据DDL、02B INTEGRATION及DDL、02C INTEGRATION/API_NOTES及OpenAPI。继承 R2 `agent_runs/route_decisions/model_calls/run_events/tool_runs/agent_steps`，继承 Core 用户账本、02B `model_dispatch_permits`、02C `billing_quotes/consents/reservation_context/cost_holds`；禁止第二账本、第二许可或第二消息运行时。R2 `/ai/runs`、`/ai/runs/{run_id}/events|authorize|cancel` 与 `/models` 继续作为原入口，本批补充子路由和严格语义，不直接覆盖完整R2 OpenAPI。所有公开路径相对现有API基址。新旧DTO待实际源码审计后合并；生产旧绕过入口必须停用。原R2的route字段VARCHAR(24)需核对所有枚举，不擅自更改数据库已有值。02C授权单模型单价，02D不扩展多模型自动扣费授权；AUTO选新候选也须新quote与consent。02E质量证据、O02独立审批执行器、平台非探测许可、隐私及全套Agent运行时仍是生产依赖。

## 1. 权威边界与接口
Java Core: 用户/资源授权、教学状态、路由及限流策略版本、circuit权威阻断、任务出站控制、价格/预算/许可及账本。Python AI: 意图候选、排序、上下文、prepared payload、队列、适配器及模型调用、事件持久化。Redis: 速率bucket、容量提示、通知；不是权威额度或出站许可。AI侧dispatch_jobs只是调度投影，Core permit才是外呼准入权威。AI数据库不跨库外键到Core。`run_dispatch_controls` 放Core，以Core run ID映射AI agent_runs.id；Core生成/注册并绑定已认证用户、环境、mode、cancel_epoch及教学态版本；AI侧agent_runs.mode只作投影。`run_events` 的 seq在AI库通过锁agent_runs行分配；与Core run control无事务耦合。Core内部任务创建/更新接口需双向mTLS与受限scope；客户端不传权威user_id。内部身份验证并非供应商账单验证。

## 2. 安全与状态机
入口 R0认证、资源/教学策略（独立测验禁答案）、R1规则与槽位、R2本地语义分类、R3确定性本地执行或澄清/预览、R4需要云模型候选、R5准备payload及报价授权、R6有界排队、R7取得容量→Core预占→issue→claim、R8发送、R9核验/事件/结算。仅本地模式禁止外部embedding、rerank、OCR、语音、内容审核、模型探测等用户数据出站；本地不是必然离线。用户显式“进一步分析”仅允许安全问答，不覆盖模式或权限。工具独立权限与写操作绑定确认，模型返回的tool args一律不可信。拒绝时不因错误而转云。考试态由服务端绑定session/version，不相信页面路由；现有许可领取重新检查。数据源删除、ACL变化、模式切换均使旧payload不能新领取。拒绝原因区分 POLICY_DENIED、EXAM_RESTRICTED、CLARIFY_REQUIRED、LOCAL_UNAVAILABLE、MODEL_UNAVAILABLE、BUDGET_REQUIRED、RATE_LIMITED、QUEUE_FULL、STALE_PAYLOAD、STALE_POLICY、CIRCUIT_OPEN、UNKNOWN_USAGE。

### Core锁与线性化
继承02C锁序：provider_registry → credentials → provider_model_bindings → model_release_controls → model_price_versions → cost_versions → billing_cost_budgets → billing_wallet_locks → task_budgets → quota_grants → quota_reservations → quota_allocations → model_dispatch_permits → billing_cost_holds → evidence/settlement/ledger/outbox。为新门扩展：在provider锁之后、credentials之前锁相关route_circuit_states（按ID）；在model_release_controls之后、price之前锁route_policy_heads（按kind）并读取对应不可变版本；在task_budgets之前锁run_dispatch_controls（按run_id）。跨服务不持锁。所有领取/停止/策略更新/熔断操作使用有序锁子集并锁后重读；模式切换或取消以run_dispatch_controls更新提交为准；取消同时关闭父预算新步骤（按锁序）。02B现有permit本批补充引用：dispatch_permit_route_bindings 绑定run_id、cancel_epoch、mode_version、route_policy_version、limit_policy_version、payload_id/hash、job_id/fence；签发及领取由同一Core事务重新检查。切换策略需通过02B新的发布修订绑定route/limit版本，避免无意放宽已批准发布门；现有 `model_release_revisions.evidence_refs` 只读引用，不直接修改历史。没有已批准相应发布修订则阻断。版本变更使未领取的旧许可失效，已领取仍按旧价对账。租约状态不能取代Core准入；Core对job_id和fence仅作绑定/追踪，并确保每个request_id唯一许可。若重排前已有签发许可，必须撤销旧未领取许可并以Core证据证明无发送，再生成新的request_id、quote和预占；不重用原许可。取消与领取的竞争由Core门线性化；已经领取的请求可能稍后到达供应商，不承诺物理零在途。Redis不可用、新策略未同步、Core不可用一律拒绝新外呼。

## 3. 载荷准备及上下文预算
`PreparedPayload` 保存受控不可变规范字节的加密对象引用和SHA256，模型/供应商/adapter版本、context window、tokenizer revision、完整payload hash、授权数据引用版本、教学策略版本、max_qty计量向量、expires_at。canonical bytes由adapter生成；hash覆盖供应商实际请求体（不含鉴权/随机传输header），传输前复算；不能对任意JSON简单排序后声称与所有供应商一致。所有外部附件以不可变内容hash绑定。服务端验证各项ACL、语种及地域许可；不把系统指令、安全门细节或秘密回显给用户。必要项不得截断；排序后的可选项逐个装配并重新计数；tokenizer需要验证协议开销上界、推理上界及供应商强制限制；不能确定硬上界时返回 LIMIT_UNBOUNDED，不发送。删除/权限变更使payload失效，Core claim前读取权威数据授权版本（多资源以服务端授权快照及变更epoch实现，跨服务引用必须可验证，否则fail closed）；已发送无法撤回。准备好的payload服务仅向Core报价及认证worker开放，用户只读脱敏摘要；对象加密、短TTL候选15min，待结算仅保留必要审计证据，实际隐私保留由专项决定。用户取消后销毁不再需要的未发送对象。不要将payload hash当作匿名化证明。

## 4. 排队、限流与资源控制
默认建议（未经性能验证）：全局等待队列1000、用户2个等待job、请求总deadline 120s、队列deadline 30s、worker预领取租约15s、并发租约按请求最大deadline+缓冲；按模型类别另设可调限制。队列必须按scope和用户限制，入队与计数原子（Core/AI实际归属由源码落地，本批AI数据库采用单一scheduler scope gate行，`SELECT ... FOR UPDATE` 保护等待计数与job insert；恢复对账修正投影，不能使用COUNT无锁判断容量）。DRR以用户为队列，优先处理过期；可配置服务等级量子，单用户并发上限。`SELECT ... FOR UPDATE SKIP LOCKED`用于领取就绪job，但不能自动保证公平；调度器对每scope leader lease或串行gate分配候选；实际多worker公平性待集成测试。worker更新必须匹配fence及状态。未领取可安全重新安排；已领取永不因租约超时重发，UNKNOWN隔离并发容量，必须经回执或供应商最大执行时长可信证据后运营处理；业务计费UNKNOWN独立保留。HTTP请求无可靠发送证明时不重发。SDK、代理透明retry关闭。

速率bucket与并发lease分开：单一Redis hash tag `rate:{providerScope}:...`内原子处理同provider模型、该provider用户、总token等桶；跨provider用户全局限制独立入口先限流，不声称跨slot原子。两级限制如果后级拒绝不补前级token（保守）；用户YC不受影响。Lua整数单位上限须保证所有中间乘积小于2^53；可用ms和有理补充余数，生产实现压测。Redis TIME作为同scope时间源，回退不补；配置更新保留旧余额并cap截断，未初始化的新桶可按批准burst创建，不能通过刷新版本补满。Rate-limit token消耗不是用户YC、不自动退款。候选实现以脚本的单次原子检查扣减为边界，不包含MySQL事务。`dispatch_capacity_leases` 持久化容量租约由AI scheduler scope gate同事务限制（Redis仅作加速提示）；未知状态不简单释放；实际容量与上游并发是近似边界，不承诺供应商内部零超限。

## 5. 熔断与故障转移
Core circuit为额外减权门，不能覆盖02B状态或商业授权。模型及供应商范围各有circuit，任一OPEN/HALF_OPEN拒绝学生新许可；半开仅02A授权合成探测。窗口仅真实可归因、去重的终态样本；未知单独统计，不能当成功；平台429、用户取消、参数、余额不算上游失败。候选窗口60s/min20/失败率50%/冷却30s；半开单探测并发、3次连续合格关闭；探测结果须绑定circuit版本，旧样本不关闭新一轮熔断。自动关闭只解除本circuit，不恢复BLOCKED发布。运营手动OPEN有原因、step-up MFA及审计，手动恢复不提供绕过；探测申请独立执行，商业授权失效不探测。跨模型切换重新报价、用户授权、预占，不能自动沿用旧预算。已CLAIMED失败仍进入02C费用核验/UNKNOWN，用户显式新尝试必须展示旧调用费用状态，独立新授权，不用重复按钮触发双发。

## 6. 缓存和SSE
精确缓存只限公开审核内容和无私人输入的确定性结果；需要版本、权限、场景复检，考场不返回答案；私有会话不做共享缓存。语义cache只检索候选，未经过学科可信核验不可作为答案；供应商prompt cache是02C计量，不同于本地结果缓存。撤回/变更不靠Redis删除的最终一致性：读取权威内容版本，旧缓存立即拒绝；异步invalidate是清理。缓存条目引用版本和内容，不存用户query；HMAC键防枚举，不等于完全脱敏。
SSE服务端先持久化run_events，再发送序列；断线重连只读取，不重复推理。事件 envelope：run_id、seq字符串、type、occurred_at、typed data；heartbeat不持久化不占seq。客户端游标按BigInt比较，重复丢弃，gap请求回放，超过保留窗口返回410 CURSOR_EXPIRED并GET snapshot；快照与cursor一致（同读事务），客户端从cursor后订阅。慢客户端超过128事件或256KiB候选上限关闭连接；权威事件保留；多个实例可轮询或广播通知但不可仅靠PubSub。关键结论需验证后才流出；未核验片段只显示“核验中”进度而非解答，用户取消、模型输出结束与费用终态分离。页面切换停止UI订阅不代表取消任务。HTTP SSE错误需在发送headers前返回；连接中权限失效则发送无敏感错误并断开；代理buffer off、超时大于心跳。禁止私有推理、密钥、原始供应商堆栈入事件。

## 7. 监控、发布门及实现顺序
按run/request/job/permit/trace ID关联；日志仅reason和必要脱敏元数据，不存完整prompt、原始用户query、token或密钥。指标：local completion、external call ratio、unauthorized egress、route accuracy、queue age/reject、bucket rejection、lease unknown、circuit open age、TTFT/TPOT、stream reconnect/gap、context reject、cache verified hit、unknown usage age、actual cost。按模式/模型/版本分组且避免user_id高基数；未知/无样本区别0。Owner读脱敏投影；policy activation独立审批、hash/version绑定、无自审；所有敏感写幂等、环境隔离和审计。先整合R2契约及实际迁移→本地时长切片→模式与Core领取门→payload→调度与限流→熔断/缓存→SSE→Agent所有出站。生产前需网络出口spy、真实MySQL事务并发、Redis Lua/Cluster、浏览器流式重连、供应商sandbox、02E教学质量及发布门；未跑不宣称通过。参考模型仅测试纯逻辑，不替代生产实现。


---

# 02D API 合并及事件契约

- 所有新接口均相对R2现有API基址；ULID候选格式继承CHAR(26)，如源码实际使用其他ID须迁移核查；`expected_version`与seq字符串避免JS整数丢失。服务端按会话确定user_id，禁止客户端自报；serviceAuth为mTLS并在服务层附加scope。列表分页cursor绑定环境、权限、筛选及排序，列表只读脱敏。写入幂等键绑定主体+路径+规范hash；同键异payload 409。敏感读取 no-store。Schema不替代状态、跨字段、金额及权限校验。
- R2 POST /ai/runs 创建run并注册Core `run_dispatch_controls`；创建失败不能外呼。POST /ai/runs/{run_id}/mode 仅变更新步骤，Core事务更新mode_version，必要时关旧预算；重新进入云端需重新授权。不自动为已停止任务解除closed_for_new。切换模型或从LOCAL_ONLY恢复创建新授权；已领取费用独立结算。`Clarification.answer`按文本处理，不当成系统指令。
- `prepare`只使用已有run及授权资料，参数不定义权威max_qty；服务端返回脱敏摘要，Core通过内部认证读取完整prepared payload + 计量上界。公开接口不返回完整系统prompt、文件签名URL或密钥。02C `/billing/quotes`沿用prepared_payload_id；报价过期重新准备/报价；在队列内不静默延长授权。retry-requests仅生成重试决策或无发送重排，不发模型；UNKNOWN默认WAIT_RECONCILIATION，可由用户在清楚旧费风险时选择独立新任务和授权（非自动重试）。
- route/limit policy写草稿；rules_json按OpenAPI Rule/LimitRule逐项严格校验，禁止任意脚本。相同intent/范围不得重复；权重和10000；币种必须匹配采购价；规则优先级及fallback默认拒绝。`route_policy_heads`按environment一行，route+limit版本在批准时原子更新；逐模型发布修订引用新版本，未更新的生产模型先阻断；上线前应设计逐模型滚动激活或原子协调，不能假装全局零中断。Owner O02负责审批执行，未实现不能发布。模拟fixture由服务端提供固定、无敏感样本，禁止任意配置导致外呼。限流scope_id的GLOBAL_USER表示全局配置记录ID而非个人ID，按实际用户形成bucket；`queue_cap`配置调低不得破坏在途，需先排空到新cap。
- 02B POST /internal/model-dispatch/permits 及 claim 增补 mode_version,cancel_epoch,teaching_epoch,acl_epoch,route_policy_id,limit_policy_id,payload_id,job_id,worker_fence。不能仅接受AI自报；服务端对注册的run、真实prepared ref与授权版本、Core预算及circuit重新核对；02C reserve与02B issue/claim整合为同一权威链。原始OpenAPI不被本文件覆盖，实施时做契约合并及旧入口回归测试。`step-intents`只给候选决策，不签发外呼许可。
- 复用 SSE GET /ai/runs/{run_id}/events，Accept: text/event-stream，Last-Event-ID为上次已应用seq；事件格式 `id: 12\nevent: run.event\ndata: {...}\n\n`。序号为十进制字符串；cursor不存在/超保留窗口返回410，读取snapshot再订阅；heartbeat使用`: ping`注释，不改变cursor。快照verified_text不包括未核验内容，必要时后续消息分页（超100000字符须分页而非截断伪完整）。事件类型与字段见events.schema.json。不得把billing final与run terminal合并。
- 统一错误：403 DENIED/EXAM_RESTRICTED/LOCAL_ONLY，409 STALE_POLICY/STALE_PAYLOAD/VERSION_CONFLICT/IDEMPOTENCY_CONFLICT，422 CLARIFY_REQUIRED/LIMIT_UNBOUNDED/BUDGET_REQUIRED，429 RATE_LIMITED/QUEUE_FULL（Retry-After有界且可计算时返回），503 DEPENDENCY_UNAVAILABLE/CIRCUIT_OPEN，410 CURSOR_EXPIRED（现有SSE契约合并时补）。错误响应不得泄露原始上游异常。
- 运行限制和接口指标均是候选；真实负载测试前不宣称性能达标。平台通用推理许可、真实供应商价、教学评测及审批未就绪前，生产新模型及非探测平台调用禁用。


---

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

---

# AGD-01 · Agent多步骤调度与辅助模型出站治理

状态：L1候选实施规范。依赖：RTE-02,02B,02C,P12。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
AI任务执行、教师与所有者助手；对每个子调用统一应用模式、授权、预算和工具隔离。

## 2. 功能边界
不重复设计完整Agent状态机；P12后续负责DAG/检查点/工具审批；此处仅约束每个外部推理步骤及辅助服务。

## 3. 交互主流程
运行时提出step→验证工具及场景→本地/外部分类→检查父任务剩余步数和预算→单步prepare/quote/reserve/permit→记录回执；停止后不发新步骤。

## 4. UI布局及状态
任务详情展示步骤类型、实际执行来源、预算剩余、等待审批、失败和未知状态；Owner仅脱敏轨迹，不可直接读取学生原文。

## 5. 前端组件与事件
AgentDispatchTimeline(steps); TaskBudgetStatus; StepApprovalLink；本地步骤标0 YC，平台质量调用标平台承担。

## 6. 后端服务
DispatchFacade唯一外呼入口；ProviderAdapter与外部embedding/OCR/语音/rerank客户端全部经EgressGuard；Core重新验证任务模式和预算；网络策略禁止绕过。

## 7. API
GET /ai/runs/{run_id}/dispatch; POST /internal/routing/step-intents; 02B permits/claim及02C reserve复用

## 8. 数据实体
agent_steps,tool_runs,model_calls,dispatch_jobs,run_dispatch_controls

## 9. 业务规则与安全
每个子step唯一step_key+attempt；模型建议不能授权；禁止本地模式所有外部辅助调用；平台内部质检许可未完成时生产关闭，不能借用户授权。

## 10. 算法及性能
父任务预算按02C分配且限制step数；环路、重入和任务图完整性后续P12；本批只校验每步deadline、祖先授权及取消版本。

## 11. 计费
平台运营/必要质量调用归平台费用；学生任务按显式授权；跨模型候选需新consent；未知子步不能重放。

## 12. 独立验收用例
- AGD-01-T01: Agent直接SDK被网络层拒绝。状态 NOT_RUN。
- AGD-01-T02: LOCAL_ONLY外部embedding拒绝。状态 NOT_RUN。
- AGD-01-T03: 取消后子步骤不能领取。状态 NOT_RUN。
- AGD-01-T04: 同一步重复不双发。状态 NOT_RUN。
- AGD-01-T05: 平台质检不扣学生。状态 NOT_RUN。
- AGD-01-T06: 独立测验子工具不泄题。状态 NOT_RUN。

## 13. 失败与恢复
每个子step唯一step_key+attempt；模型建议不能授权；禁止本地模式所有外部辅助调用；平台内部质检许可未完成时生产关闭，不能借用户授权。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
agent_steps,tool_runs,model_calls,dispatch_jobs,run_dispatch_controls；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
任务详情展示步骤类型、实际执行来源、预算剩余、等待审批、失败和未知状态；Owner仅脱敏轨迹，不可直接读取学生原文。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# CAC-01 · 缓存与语义复用治理

状态：L1候选实施规范。依赖：RTE-01,CTX-01。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生、知识编辑、运营；复用明确可复用结果，降低延迟和外呼次数。

## 2. 功能边界
P0精确缓存限公开已审核静态知识、确定性计算；私密、考场、计费、写操作及动态数据不共享缓存。语义缓存先仅召回候选。

## 3. 交互主流程
计算cache key→授权检查→查缓存→核对内容版本/许可/TTL→命中本地返回；否则重新走路由；删除/撤回即时失效。

## 4. UI布局及状态
结果显示“已审核知识 · 本地复用 · 0 YC”；Owner显示命中、失效、错误命中抽样、版本及清理进度。

## 5. 前端组件与事件
CacheProvenanceCard(contentVersion,verifiedAt); CachePolicyPanel; InvalidationRequest；不显示其他用户query。

## 6. 后端服务
ExactCacheService→ContentVersionGuard→ACL；key HMAC绑定学科、语言、知识版本、教学模式、schema、参数规范化及策略；Redis缓存值引用不可变审核内容。

## 7. API
GET /owner/o12/cache/metrics; POST /owner/o12/cache/invalidation-requests；用户入口复用 /ai/runs

## 8. 数据实体
route_cache_entries,route_cache_invalidations；R2 retrieval_chunks；Redis短TTL

## 9. 业务规则与安全
每次命中重校验权威版本及权限，不能靠异步删除；撤回即拒绝；不缓存实时学习统计/余额；语义近似不作为答案直接返回，候选还需验证。

## 10. 算法及性能
精确参数hash，确定性实验含seed及算法版本；语义检索相似度仅召回，评价错误命中、覆盖、时延和成本。

## 11. 计费
有效本地命中0 YC；供应商prompt cache仍按02C缓存Token计费，两者不同。

## 12. 独立验收用例
- CAC-01-T01: 跨用户私有缓存拒绝。状态 NOT_RUN。
- CAC-01-T02: 撤回知识旧缓存拒绝。状态 NOT_RUN。
- CAC-01-T03: 参数或seed变化未命中。状态 NOT_RUN。
- CAC-01-T04: 考试态不能通过缓存获取答案。状态 NOT_RUN。
- CAC-01-T05: 语义近似不直接复用。状态 NOT_RUN。
- CAC-01-T06: 实时余额不缓存。状态 NOT_RUN。

## 13. 失败与恢复
每次命中重校验权威版本及权限，不能靠异步删除；撤回即拒绝；不缓存实时学习统计/余额；语义近似不作为答案直接返回，候选还需验证。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_cache_entries,route_cache_invalidations；R2 retrieval_chunks；Redis短TTL；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
结果显示“已审核知识 · 本地复用 · 0 YC”；Owner显示命中、失效、错误命中抽样、版本及清理进度。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# CTX-01 · 上下文编排、Token预算与请求准备

状态：L1候选实施规范。依赖：02C,RTE-02。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
AI运行时；为每次云端调用构建最小合法上下文及不可变请求。

## 2. 功能边界
系统指令、当前任务、选中内容、授权记忆/RAG、工具定义；不将全量档案发送供应商；本地截断不改变题义。

## 3. 交互主流程
读取授权快照→分层检索→过滤数据→序列化供应商payload→计算上界→冻结hash→02C报价；变化重建。

## 4. UI布局及状态
AI上下文抽屉显示使用的资料、知识点、记忆类别及可移除项；不显示内部安全提示词。预算超限时说明缩减哪些非必要内容。

## 5. 前端组件与事件
ContextInspector(items,estimate,expiresAt); AttachmentConsent; BudgetNotice；移除条目创建新draft，不修改已授权payload。

## 6. 后端服务
ContextAssembler→ACLFilter→PromptRenderer→AdapterTokenBounder→PreparedPayloadStore；模型上下文窗口扣除输出及协议开销；独立检索权限重查。

## 7. API
POST /ai/runs/{run_id}/prepare; GET /ai/runs/{run_id}/prepared/{payload_id}; 02C POST /billing/quotes 复用

## 8. 数据实体
prepared_payloads,prepared_payload_items；agent_runs, retrieval_chunks,memory_items；02C billing_quotes

## 9. 业务规则与安全
Canonical bytes hash绑定模型、adapter、工具schema、附件版本、输出上限；严格UTF8和拒绝NaN；引用已删除/失权即失效；外部辅助检索亦经过模式及授权门。

## 10. 算法及性能
优先级 P0系统/安全与任务 P1当前证据 P2近期历史 P3相关记忆；必需内容超限拒绝；摘要必须本地或独立批准，不把估计当硬上界。

## 11. 计费
准备与本地tokenizer0 YC；无可证明上界禁止报价；生成摘要若云端需另走授权；外呼payload hash必须完全一致。

## 12. 独立验收用例
- CTX-01-T01: 必需上下文超限拒绝。状态 NOT_RUN。
- CTX-01-T02: 删除记忆后旧payload失效。状态 NOT_RUN。
- CTX-01-T03: 同hash复现。状态 NOT_RUN。
- CTX-01-T04: 模型变更新hash。状态 NOT_RUN。
- CTX-01-T05: 附件未授权不外传。状态 NOT_RUN。
- CTX-01-T06: 无token硬上界不报价。状态 NOT_RUN。

## 13. 失败与恢复
Canonical bytes hash绑定模型、adapter、工具schema、附件版本、输出上限；严格UTF8和拒绝NaN；引用已删除/失权即失效；外部辅助检索亦经过模式及授权门。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
prepared_payloads,prepared_payload_items；agent_runs, retrieval_chunks,memory_items；02C billing_quotes；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
AI上下文抽屉显示使用的资料、知识点、记忆类别及可移除项；不显示内部安全提示词。预算超限时说明缩减哪些非必要内容。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# RES-01 · 供应商熔断、健康检查及半开恢复

状态：L1候选实施规范。依赖：02A,02B,SCH-01。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
平台运营、AI网关；隔离异常供应商或模型，不将局部故障放大。

## 2. 功能边界
独立于02B发布状态；熔断只能收紧可用性，不能自行恢复已BLOCKED模型。

## 3. 交互主流程
统计可归因失败→达到窗口阈值OPEN→冷却→有限HALF_OPEN探测→成功关闭/失败重开；授权过期仍禁止。

## 4. UI布局及状态
Owner健康页展示Circuit状态、窗口分母、失败率、最后错误、下次探测时间；学生只显示服务暂不可用及可选路径。

## 5. 前端组件与事件
CircuitStatusPanel(scope,state,sampleSize); HealthTimeline; ProbeRequestDrawer；未知数据用“无样本”。

## 6. 后端服务
CircuitBreakerService；权威运行时状态存Core，失败样本从已认证回执聚合；许可issue/claim额外复查circuit；半开探测使用02A合成预算或后续平台许可，不用用户私密数据。

## 7. API
GET /owner/o12/circuits; POST /owner/o12/circuits/{circuit_id}/open; POST /owner/o12/circuits/{circuit_id}/probe-requests

## 8. 数据实体
route_circuit_states,route_circuit_observations；02A probe jobs、02B release controls

## 9. 业务规则与安全
CLOSED→OPEN→HALF_OPEN→CLOSED/OPEN；CAS version防并发探测；用户取消、参数校验、用户余额不足不计供应商失败；OPEN后阻止新领取；成功样本不足不自动关闭。

## 10. 算法及性能
候选窗口60s、min20、故障率50%、冷却30s、半开1个并发/3个连续成功；均待压测；429按来源单独统计，平台限流不算供应商失败。

## 11. 计费
探测使用平台预算且受授权范围；生产平台许可未完成则仅隔离测试。

## 12. 独立验收用例
- RES-01-T01: 低样本不熔断。状态 NOT_RUN。
- RES-01-T02: 达阈值开启。状态 NOT_RUN。
- RES-01-T03: 冷却前拒绝探测。状态 NOT_RUN。
- RES-01-T04: 半开仅有限探测。状态 NOT_RUN。
- RES-01-T05: 失败重开。状态 NOT_RUN。
- RES-01-T06: 已BLOCKED不能自动恢复。状态 NOT_RUN。

## 13. 失败与恢复
CLOSED→OPEN→HALF_OPEN→CLOSED/OPEN；CAS version防并发探测；用户取消、参数校验、用户余额不足不计供应商失败；OPEN后阻止新领取；成功样本不足不自动关闭。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_circuit_states,route_circuit_observations；02A probe jobs、02B release controls；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
Owner健康页展示Circuit状态、窗口分母、失败率、最后错误、下次探测时间；学生只显示服务暂不可用及可选路径。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# RES-02 · 超时、重试与故障转移

状态：L1候选实施规范。依赖：SCH-02,RES-01,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
所有AI调用；处理网络失败并保护用户费用及任务语义。

## 2. 功能边界
允许未领取前重排；已领取后不自动重试；跨模型/价格需新授权，不能用旧quote。

## 3. 交互主流程
连接/读/总deadline→失败分类→确认未领取可重排→UNKNOWN进入对账→用户选择新候选并报价；已返回部分内容显示不完整。

## 4. UI布局及状态
失败消息保留已验证片段；按钮“重新尝试”先检查旧费用状态，“选择其他模型”展示新模型及预算。不能把部分回答标完整。

## 5. 前端组件与事件
FailureRecoveryCard(runState,billingState,retryOptions); AlternativeModelDrawer; emits retryDraft,selectAlternative,viewBilling。

## 6. 后端服务
FailureClassifier→RetryPlanner→ReconciliationService(02C)；SDK自动重试关闭，代理重试关闭；新的业务尝试生成new request_id，旧许可不复用；同任务step_key去重。

## 7. API
GET /ai/runs/{run_id}/dispatch; POST /ai/runs/{run_id}/retry-requests; POST /ai/runs/{run_id}/prepare

## 8. 数据实体
dispatch_jobs,parent_job_id；model_calls,model_dispatch_permits,billing_reservation_context

## 9. 业务规则与安全
只有未领取且可证明未发送时允许有界重排；已领取后即使HTTP超时也可能计费；UNKNOWN不自动重放；用户显式新尝试须说明独立费用并受新授权。

## 10. 算法及性能
候选退避 full jitter min(cap,base*2^attempt)；遵守Retry-After和总deadline；只用于无副作用且未领取路径；禁止重试风暴。

## 11. 计费
旧费用不因重试消失；新模型新报价；供应商超额平台承担按02C。

## 12. 独立验收用例
- RES-02-T01: 连接失败但已领取不自动重发。状态 NOT_RUN。
- RES-02-T02: 429收到后不静默转模型。状态 NOT_RUN。
- RES-02-T03: 部分流保留不标成功。状态 NOT_RUN。
- RES-02-T04: 退避不越deadline。状态 NOT_RUN。
- RES-02-T05: 新请求不同ID。状态 NOT_RUN。
- RES-02-T06: 旧价格不能复用。状态 NOT_RUN。

## 13. 失败与恢复
只有未领取且可证明未发送时允许有界重排；已领取后即使HTTP超时也可能计费；UNKNOWN不自动重放；用户显式新尝试须说明独立费用并受新授权。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
dispatch_jobs,parent_job_id；model_calls,model_dispatch_permits,billing_reservation_context；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
失败消息保留已验证片段；按钮“重新尝试”先检查旧费用状态，“选择其他模型”展示新模型及预算。不能把部分回答标完整。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# RTE-01 · 本地优先与意图识别

状态：L1候选实施规范。依赖：RTE-02, RTE-03。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生、教师、Owner助手；首先判断能否用已有业务工具完成任务，避免不必要的云模型费。

## 2. 功能边界
今日时长、任务、余额、日历及确定性计算；复杂讲解不伪装成模板答案。

## 3. 交互主流程
用户输入→服务器身份/教学态→命令解析→本地分类与槽位→执行/澄清/外部报价；返回来源、数据时点、覆盖范围。

## 4. UI布局及状态
AI输入框下方显示智能/指定/仅本地；结果正文下显示“研时服务器 · 0 YC”，只在执行完成后出现；缺记录与未同步使用不同文案。移动端来源可展开。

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
本地查询、模板、平台自有模型0 YC，仍记录服务资源成本；外部意图分类不是本地路径。

## 12. 独立验收用例
- RTE-01-T01: 输入“今天学了多久”网络spy计数0且账本不变。状态 NOT_RUN。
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
AI输入框下方显示智能/指定/仅本地；结果正文下显示“研时服务器 · 0 YC”，只在执行完成后出现；缺记录与未同步使用不同文案。移动端来源可展开。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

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
外部调用使用02C quote/consent；本地无YC；更换模型/价格新授权。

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


---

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


---

# SCH-01 · 多级限流与Token Bucket

状态：L1候选实施规范。依赖：CTX-01,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
平台运营、模型网关；限制每用户/模型/供应商请求和Token峰值。

## 2. 功能边界
请求速率、token上界速率、并发槽是不同约束；Redis为容量闸门非账本。

## 3. 交互主流程
确定模型和上界→检查用户/供应商/模型bucket→原子扣速率→请求并发槽→再走Core reserve/permit；失败返回等待建议。

## 4. UI布局及状态
Owner限流配置表列范围、RPM/TPM、burst、并发上限及配置版本；AI界面显示排队或重试时间，不自动换模型。

## 5. 前端组件与事件
LimitPolicyTable, BucketSimulator, RateLimitNotice；秒/分钟单位清晰，服务端返回retry_after_ms；禁止客户端自行循环刷新。

## 6. 后端服务
RateLimiter使用Redis Lua同一hash tag分片实现单次bucket组原子检查与扣减；全局用户跨分片限制由独立入口限流，不能声称全局原子；Redis不可用外部新调用fail-closed。

## 7. API
GET/POST /owner/o12/limit-policies; POST /owner/o12/limit-policies/{policy_id}/activation-requests; GET /owner/o12/scheduler/metrics

## 8. 数据实体
route_limit_policy_versions；route_policy_heads；Redis rate:{scope}:...；不增加余额表

## 9. 业务规则与安全
使用Redis TIME及整数微单位；时钟倒退不补token；容量不足不部分扣；限流消耗不因失败自动返还；并发通过唯一lease；策略改版不重置满桶。

## 10. 算法及性能
令牌桶 refill=min(cap,old+floor(elapsed*rate))；保留分数余量；retry_after=max(ceil(deficit/rate))；配置0视为停用，区分硬拒绝。

## 11. 计费
速率桶不是YC预占；排队/限流失败不得扣学生YC；已预占未领取须02C no_send释放。

## 12. 独立验收用例
- SCH-01-T01: 两桶一满一空不部分扣。状态 NOT_RUN。
- SCH-01-T02: 并发竞争不负数。状态 NOT_RUN。
- SCH-01-T03: 时钟倒退。状态 NOT_RUN。
- SCH-01-T04: Redis故障不外呼。状态 NOT_RUN。
- SCH-01-T05: 策略切换不瞬间补满。状态 NOT_RUN。
- SCH-01-T06: 超大请求拒绝。状态 NOT_RUN。

## 13. 失败与恢复
使用Redis TIME及整数微单位；时钟倒退不补token；容量不足不部分扣；限流消耗不因失败自动返还；并发通过唯一lease；策略改版不重置满桶。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
route_limit_policy_versions；route_policy_heads；Redis rate:{scope}:...；不增加余额表；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
Owner限流配置表列范围、RPM/TPM、burst、并发上限及配置版本；AI界面显示排队或重试时间，不自动换模型。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# SCH-02 · 公平排队、并发租约与取消

状态：L1候选实施规范。依赖：SCH-01,02B,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生、Agent和运营；在资源紧张时有界等待，避免请求无限堆积。

## 2. 功能边界
一个逻辑步骤一个dispatch job；付费优先可配置但不饿死基础用户；不自动重放已领取的外呼。

## 3. 交互主流程
请求进入有界队列→按租户/用户公平调度→领取短租约→重新校验模式/报价→限流→预占/许可；取消或超时停止。

## 4. UI布局及状态
AI消息显示排队状态、等待时长、取消按钮；队列位置只能标近似；Owner显示年龄分布、租约、过期与拒绝数。

## 5. 前端组件与事件
QueueStatus(runId,state,elapsedMs,cancelable); SchedulerQueueTable；取消按钮需显示“停止新步骤，已发起调用可能仍结算”。

## 6. 后端服务
SchedulerWorker + Core AdmissionService；MySQL durable job SKIP LOCKED短事务，Redis仅唤醒/容量；worker fencing_token 防旧租约写；所有远程操作在事务外。

## 7. API
GET /ai/runs/{run_id}/dispatch; POST /ai/runs/{run_id}/cancel (复用); GET /owner/o12/scheduler/metrics

## 8. 数据实体
dispatch_jobs,dispatch_capacity_leases,run_dispatch_controls；model_calls,model_dispatch_permits

## 9. 业务规则与安全
WAITING→LEASED→PREPARING→CLAIMED→DONE/UNKNOWN；未领取可超时回队列（同job、递增fence、新quote按需）；CLAIMED绝不重新调度；租约过期不证明外呼结束。

## 10. 算法及性能
DRR按用户轮询，cost=请求token上界的有界权重，量子配置，deadline先过期；队列上限、单用户等待上限、age告警；候选公平指标最大等待和Jain指数。

## 11. 计费
排队前只报价不预占；worker拿到容量后再reserve；超时且未领取可释放；UNKNOWN保留成本、隔离并发槽或运营复核。

## 12. 独立验收用例
- SCH-02-T01: 队列满立即拒绝。状态 NOT_RUN。
- SCH-02-T02: 取消等待无扣费。状态 NOT_RUN。
- SCH-02-T03: 租约过期旧worker写入失败。状态 NOT_RUN。
- SCH-02-T04: 领取响应丢失不重发。状态 NOT_RUN。
- SCH-02-T05: 不同用户轮询不饿死。状态 NOT_RUN。
- SCH-02-T06: 重启后恢复待调度任务。状态 NOT_RUN。

## 13. 失败与恢复
WAITING→LEASED→PREPARING→CLAIMED→DONE/UNKNOWN；未领取可超时回队列（同job、递增fence、新quote按需）；CLAIMED绝不重新调度；租约过期不证明外呼结束。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
dispatch_jobs,dispatch_capacity_leases,run_dispatch_controls；model_calls,model_dispatch_permits；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
AI消息显示排队状态、等待时长、取消按钮；队列位置只能标近似；Owner显示年龄分布、租约、过期与拒绝数。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# STR-01 · SSE流式通信、断线重连与背压

状态：L1候选实施规范。依赖：SCH-02,RES-02,02C。所有发布前置依赖必须通过，不得用Mock冒充真实服务。

## 1. 目标与角色
学生及Owner助手；可靠展示AI、实验、工具及计费事件。

## 2. 功能边界
SSE是传输，不代表模型重新执行；只向本run授权主体开放；不泄露模型私有推理。

## 3. 交互主流程
创建run→返回run_id→订阅SSE→持久化seq事件→客户端去重→断线Last-Event-ID补拉→终态快照；慢客户端断开重连。

## 4. UI布局及状态
回答区区分生成中、核验中、已核验片段、部分失败、费用对账；停止按钮及重连状态；屏幕阅读器节流宣读。

## 5. 前端组件与事件
RunStreamClient(runId,cursor,abortSignal); StreamMessage; VerificationBanner; UsageChip；事件按seq去重、检测gap，不能用浏览器EventSource任意传token。

## 6. 后端服务
RunEventWriter事务锁run或seq行，写run_events后广播；SSE endpoint认证、分页重放；客户端fetch流支持Authorization或同源HttpOnly会话；Nginx关闭该路由缓冲。

## 7. API
GET /ai/runs/{run_id}/events (复用, SSE); GET /ai/runs/{run_id}/snapshot; POST /ai/runs/{run_id}/cancel (复用)

## 8. 数据实体
run_events,agent_runs；agent_runs row lock for sequence allocation；消息正文按已有权限存储

## 9. 业务规则与安全
序列号单调，持久化先于发送；heartbeat无seq；保留期后返回cursor_expired并取snapshot；不执行模型重发；错误流结束不代表账本终结；未核验关键知识不直接流给用户。

## 10. 算法及性能
候选心跳15s、单连接缓冲128事件或256KiB、事件批量≤16KiB、保留7天；按实际SLO调整；慢消费者断开不丢权威事件。

## 11. 计费
断线重连免费；原调用按实际用量结算；UI最终YC仅来自02C ledger，不信任stream字节计数。

## 12. 独立验收用例
- STR-01-T01: 重复事件只展示一次。状态 NOT_RUN。
- STR-01-T02: 断线续传不新增调用。状态 NOT_RUN。
- STR-01-T03: 权限变更断开。状态 NOT_RUN。
- STR-01-T04: 超保留期取快照。状态 NOT_RUN。
- STR-01-T05: 慢客户端断开恢复。状态 NOT_RUN。
- STR-01-T06: 取消后费用未知正确呈现。状态 NOT_RUN。

## 13. 失败与恢复
序列号单调，持久化先于发送；heartbeat无seq；保留期后返回cursor_expired并取snapshot；不执行模型重发；错误流结束不代表账本终结；未核验关键知识不直接流给用户。 操作失败保持原授权边界，使用对应run/request/job ID查询权威状态；错误处理不得增加未授权外呼。

## 14. 数据与隐私
run_events,agent_runs；agent_runs row lock for sequence allocation；消息正文按已有权限存储；跨服务只传必要字段及引用，不向Owner展示学生原文；审计保留版本和reason code。

## 15. 视觉及无障碍验收
回答区区分生成中、核验中、已核验片段、部分失败、费用对账；停止按钮及重连状态；屏幕阅读器节流宣读。 键盘可操作、焦点恢复、颜色之外有文字、错误可读；须在1440×900、1280×800、390×844实际渲染检查。

## 16. 开发与证据
按共享 INTEGRATION.md、API契约及DDL实现；提交时给出代码SHA、迁移日志、真实测试与截图。暂未编写生产代码或执行上述验收。


---

# 02D 交付质量记录

- 11项独立候选功能规格，23项增量API操作，33个组件Schema，15张新增候选表（Core 7、AI 8），66项业务验收均NOT_RUN。
- Python 43项纯参考策略测试实际通过，命令 `cd tests && python -B test_reference_dispatch.py`，详见reference_results.txt。Node脚本语法检查与6条模拟器断言通过。未执行真实浏览器测试。
- YAML解析、operationId唯一性、组件JSON Schema元校验、$ref目标检查通过；新增path与实际R2/02A/B/C无重复，未执行完整OpenAPI规范验证或跨包合并验证。事件JSON Schema元校验通过；未运行真实事件生产者消费者。
- SQL CREATE TABLE命名与本服务已有表无冲突、外键目标及创建先后静态检查通过；没有实际MySQL执行、迁移、索引EXPLAIN、锁顺序并发、Redis Lua/Cluster实测。DDL只作候选，不得直接生产执行。
- 基线5个ZIP的SHA256已记录并复核，未修改旧包。新增设计需核对真实源码及R2契约后合并；本批未拉取或修改GitHub。
- HTML纯本地、无CDN依赖；提供章节搜索、路由/令牌桶/许可策略模拟器；不是后台或学生端高保真产品UI，实际浏览器及移动端渲染未验证。所有参数仅候选。
- 02E质量门、O02审批执行器、平台通用外呼许可、隐私服务、Agent完整状态机、真实供应商接入仍待专项；生产外呼与高风险操作不得开放。
