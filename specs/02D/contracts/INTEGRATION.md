> S5迁移提示（2026-12-01）：D14–D17已改变旧模型专属计费前提。参见 [S5统一计费合同](../../../engineering-spec/S5/02-unified-billing-contract.md) 与 [配置发布](../../../engineering-spec/S5/03-control-plane-release-contract.md)。下文为历史增量输入；旧SQL/API未完成迁移，禁止直接启用新收费或平台外呼。原安全及账本不变量保留。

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
