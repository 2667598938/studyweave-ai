# 02F 共享权威契约与跨服务实施设计

## 0. 本批目标
补齐02E发现的关键阻断：平台自己发起的评测、模型评委、内容生成、索引构建和所有者AI调用，不能借学生额度、学生授权或02A探测预算；同时把R3 Batch01定义但未实现的O02审批执行链变成可开发的Core服务规格。

本批是增量设计，不覆盖R2完整OpenAPI，不修改既有表，不宣称已完成生产迁移。

## 1. 数据所有权与复用裁决

| 数据 | 权威所有者 | 本批处理 |
|---|---|---|
| `owner_change_requests` | Java Core | 复用，唯一变更申请 |
| `owner_change_reviews` | Java Core | 复用，唯一审核记录 |
| `owner_role_grants` | Java Core | 复用角色范围；每次审核重验有效性 |
| `outbox` / `inbox` | Java Core / 各消费服务 | 复用，at-least-once + 去重 |
| `audit_logs` | Java Core | 复用追加式审计 |
| `cost_versions` / `cost_rate_lines` | Java Core | 复用供应商采购价；不创建第二采购价体系 |
| `platform_probe_budgets` | Java Core | 仅02A探测；不并入02F通用预算 |
| `provider_authorization_use_scopes` | Java Core | 02F新增商业授权用途桥接；逐purpose/data_scope/operation/region明确允许范围 |
| `quota_grants` / `quota_ledger` | Java Core | 学生账本唯一；平台AI不得写入 |
| `model_dispatch_permits` | Java Core | 学生调用许可；02F不复用 |
| `approvals` | Java Core | 用户/Agent交互确认；不是Owner审批 |
| `eval_runs` / `eval_results` | Python AI | 评测运行及样本结果权威；Core只保存授权和预算 |

跨数据库不创建外键。Core只存AI域资源引用、环境、版本、manifest hash；AI域通过受认证内网接口查询授权结果，不直接读取Core数据库。

## 2. 平台预算口径

### 2.1 预算维度
每个预算账户绑定：`environment + project_key + purpose_code + provider_id + currency + window_start + window_end`。唯一键由服务端创建。多供应商、多币种必须分开建账户；不得将USD、CNY等直接相加。可另行展示各币种原币合计，换算报表需有独立汇率版本。

### 2.2 purpose白名单
初始候选：`EVAL_BENCHMARK`、`EVAL_JUDGE`、`CONTENT_GENERATION`、`CONTENT_REVIEW`、`EMBEDDING_INDEX`、`RERANK_INDEX`、`OWNER_ASSISTANT`、`SECURITY_TEST`。`PROVIDER_PROBE`不属于02F，由02A旧预算单独管理。未知purpose一律拒绝。

### 2.3 账务不变量
- `cap_minor > 0`；`reserved_minor >= 0`；`settled_minor >= 0`；`overage_minor >= 0`。
- 正常状态要求 `reserved_minor + settled_minor <= cap_minor`。
- 供应商最终成本高于hold时，不截断真实成本；`platform_ai_settlements.actual_cost_minor`与hold的actual字段保存全额真实成本，但预算cap内的`settled_minor`仅增加`min(actual, hold)`，差额`max(actual-hold,0)`进入`overage_minor`并冻结账户，阻止新permit。授权target同样维护独立overage/state。这样满足02C的cap约束`reserved+settled<=cap`，同时不丢失真实采购成本。
- `UNKNOWN` hold继续占用reserved，不自动释放。
- 只有证明未发送（permit未领取且已不可再领取，或可信供应商证据证明请求未受理）才允许RELEASED。
- 每个permit最多一份终态结算；相同证据hash重放，冲突证据进入对账。
- 预算cap增加、预算恢复、授权签发/撤销都必须走owner_change审批；没有审批执行器时保持禁用。预算修订时新cap不得小于reserved+settled+overage。

## 3. 平台授权与单次调用permit

### 3.1 授权Envelope
`platform_ai_authorizations`表示一项有期限、有目的、有数据范围、有模型范围、有总调用数上限的内部工作授权，例如“在STAGING环境使用合成408数据集，对模型A进行离线benchmark”。它不是某个请求的单次许可。

授权必须绑定：project、purpose、environment、dataset/data scope、policy hash、有效期、总调用次数、审批change_id。模型目标列表放在`platform_ai_authorization_targets`，每个目标绑定provider/model、bundle/config hash、cost_version、预算账户/币种、单模型调用数、总成本上限及usage上限。

### 3.2 单次permit
每个真实外呼生成独立`platform_ai_call_permits`，绑定`request_id`、授权目标、预算账户、模型/供应商/凭据版本、payload hash、data reference hash、usage上界、max_cost、currency、有效期。Core先原子预占平台预算和授权目标预算，再签发permit。

状态：`ISSUED → CLAIMED → SETTLED`；领取后结果未知可进入`UNKNOWN`；仅有可信no-send证明时`ISSUED → RELEASED/EXPIRED`；未领取的许可可撤销。`CLAIMED`绝不因HTTP超时自动重发。

### 3.3 与学生调用严格隔离
平台调用不创建学生quote/consent/task_budget，不写quota_grants、quota_allocations、quota_ledger，不签发model_dispatch_permits。学生调用也不得拿platform_ai_call_permits。两个服务身份、账本、预算和permit表分开。

## 4. 允许数据范围

- `SYNTHETIC`：合成数据，默认可用于已批准内部测试。
- `LICENSED_PUBLIC`：需记录来源和许可范围，许可撤回立即阻止新调用。
- `INTERNAL_REDACTED`：脱敏平台数据，必须有目的限制、字段白名单和独立审批。
- `PRIVATE_USER_CONTENT`：默认禁止送外部模型。若未来确有产品必要，必须另做用户明示授权、隐私评估、最小化、删除传播和地域规则，本批不开放。
- `SECRET_OR_CREDENTIAL`：禁止进入模型payload；只允许密钥服务处理。

Owner Assistant默认只读聚合经营指标和脱敏状态，不默认读取学生笔记、私聊、原始提示词或完整学习档案。

### 4.1 Purpose × Data Scope候选矩阵
- `EVAL_BENCHMARK` / `EVAL_JUDGE`：默认仅`SYNTHETIC`、`LICENSED_PUBLIC`；`INTERNAL_REDACTED`需独立审批和字段白名单。
- `CONTENT_GENERATION` / `CONTENT_REVIEW`：默认`SYNTHETIC`、`LICENSED_PUBLIC`；禁止学生私密内容。
- `EMBEDDING_INDEX` / `RERANK_INDEX`：默认合成或已授权公开语料；内部脱敏数据需独立审批；禁止私人学习内容默认入库。
- `OWNER_ASSISTANT`：仅`INTERNAL_REDACTED`聚合指标和运维摘要；禁止学生私密数据。
- `SECURITY_TEST`：仅`SYNTHETIC`测试数据。
每次permit校验授权的purpose/data_scope与供应商use-scope记录完全匹配。

### 4.1 Purpose × Data Scope候选矩阵
- `EVAL_BENCHMARK` / `EVAL_JUDGE`：默认仅`SYNTHETIC`、`LICENSED_PUBLIC`；`INTERNAL_REDACTED`需独立审批和字段白名单。
- `CONTENT_GENERATION` / `CONTENT_REVIEW`：默认`SYNTHETIC`、`LICENSED_PUBLIC`；禁止学生私密内容。
- `EMBEDDING_INDEX` / `RERANK_INDEX`：默认合成或已授权公开语料；内部脱敏数据需独立审批；禁止私人学习内容默认入库。
- `OWNER_ASSISTANT`：仅`INTERNAL_REDACTED`聚合指标和运维摘要；禁止学生私密数据。
- `SECURITY_TEST`：仅`SYNTHETIC`测试数据。
每次permit校验授权的purpose/data_scope与供应商use-scope记录完全匹配。

## 4.2 总控后台UI/UX交互规格

- 桌面基础壳：左侧导航240px（可收至72px），顶栏64px，主内容最大宽度1440px；12列栅格，内容区左右边距32px；表格卡片圆角12px，边框1px，阴影只用于浮层。
- 预算组合页：顶部4张KPI卡（预算cap、预占、已结算、超额/UNKNOWN分开展示）；筛选条含环境、purpose、供应商、币种、时间窗；表格列为项目、用途、供应商、币种、周期、cap、reserved、settled、overage、状态、as_of；点击行打开右侧480px详情抽屉。
- 授权向导：五步（项目与环境→数据来源/等级→purpose与地区→模型/供应商use-scope与成本版本→调用次数/成本/期限预览）；最后一步必须显示“允许发送的数据”和“禁止发送的数据”。
- Permit运营页：以permit状态时间线展示ISSUED、CLAIMED、SEND_STARTED、UNKNOWN、SETTLED/RELEASED；UNKNOWN卡片固定显示“预算仍占用/禁止重发/下一步对账”。
- O02审批页：左侧待办列表320px，中间申请差异区，右侧审核证据/执行时间线；before/after必须并排显示；金额、环境、目标版本、权限范围不能折叠隐藏；审核按钮需先完成MFA step-up。
- 应急操作：必须有环境标签、目标完整名称、影响预览、事件编号、原因、MFA确认；只允许限制性动作，不能把红色按钮作为通用快捷入口。
- 移动端：导航变为抽屉；预算表改为纵向卡片，金额和币种不截断；审批差异按字段分组，不允许横向滚动隐藏关键变更。390px视口无横向溢出。
- 颜色：深海军蓝`#101A33`作导航，主蓝`#365CF5`，紫`#8254E8`，成功`#0E9D88`，警告`#D68A18`，危险`#D94A61`；危险色只用于真实阻断/超额，不作装饰。
- 所有指标显示数据新鲜度：FRESH/STALE/UNKNOWN；缺失不能显示为0；模拟数据必须有“演示”标识。

## 5. 工作负载身份与Egress

Python EvalRunner、ContentWorker、OwnerAssistant等服务使用独立workload identity。Core内部接口要求mTLS、短时访问令牌、明确`audience`、`scope`、`environment`、`project`和调用服务主体。建议采用OAuth client authentication并将访问令牌绑定客户端证书（RFC 8705）；Core还要检查服务注册表中的允许purpose/model范围。请求body中的`actor_id`、`environment`、`project_key`不能覆盖认证身份。

所有外部AI网络流量必须经统一DispatchFacade/EgressGuard；应用服务不能直接持有供应商API Key或绕过网关调用SDK。网络层对供应商域名/端口采用allowlist，阻断任意URL，防SSRF；审计DNS解析和出站目标。mTLS证明工作负载身份，不证明供应商账单真实，也不替代payload数据权限校验。

## 6. 单次调用执行顺序

1. 内部服务创建工作项（如eval_run），绑定环境、目的、dataset manifest hash、bundle/config hash。
2. 服务以workload identity向Core申请permit，传入引用、hash、最大用量和最大成本，不传自报user_id。
3. Core锁定授权、目标、provider授权/凭据、cost_version、平台budget，重读状态并检查所有范围。
4. Core原子递增调用次数，预占授权目标成本与平台预算，创建permit和budget hold，写审计/outbox。
5. Worker领取permit；Core再次检查授权、有效期、环境、数据许可、模型/凭据/成本版本、预算状态及permit状态，生成一次性claim_id/fence。同一服务主体用相同Idempotency-Key重试claim时只返回原claim；不同主体/key拒绝。EgressGuard对permit/claim持久化一次性SEND_STARTED闸门，避免worker重启后重复外呼。
6. EgressGuard只允许已领取permit对应的adapter发出请求；SDK透明重试关闭。
7. 回执使用版本化normalizer归一化用量，保存原始计费证据引用/hash、供应商request_id和usage lines。
8. Core验证证据并结算：释放未用预占；预算cap内settled增加min(actual, hold)，完整actual保存在settlement/hold证据中；超出hold的差额进入overage并冻结。未知成本保持UNKNOWN。
9. AI服务接收结算事件，只更新运行投影；不能自行更改Core账本。

## 7. 锁顺序与线性化

在02C/02D锁序中增加平台对象：provider_registry → route_circuit_states（适用时）→ credentials → provider_model_bindings → model_release_controls（适用时）→ quality_qualifications（适用时）→ cost_versions → **platform_ai_budget_envelopes → platform_ai_authorizations → platform_ai_authorization_targets → platform_ai_call_permits → platform_ai_budget_holds → usage/settlement/ledger/outbox**。

只锁所需对象的有序子集。先非锁定位，再按顺序锁定并重查。授权撤销、预算冻结和permit claim竞争在Core数据库锁内线性化；Redis只作速率限制提示，不是预算权威。禁止跨服务持数据库事务或跨库外键。

## 8. 统一审批执行器

### 8.1 唯一申请与审核
继续使用`owner_change_requests`和`owner_change_reviews`。R2 `approvals`不参与Owner操作。新`owner_change_action_policy_versions`是动作白名单和审核规则快照；`owner_change_request_context`绑定环境、policy id/hash、payload schema version、目标快照hash及紧急标记；`owner_change_review_context`保存MFA与角色证据引用。

### 8.2 状态机
`PENDING → APPROVED / REJECTED / EXPIRED / CANCELLED`；达到审核人数后，审核记录、申请状态、execution job和outbox在同一Core事务提交。执行为`APPROVED → EXECUTING → SUCCEEDED / FAILED / UNKNOWN`。`UNKNOWN`必须查目标域状态/对账，禁止盲目重试。

### 8.3 命令注册表
Java代码内维护固定`action → schema → permission → handler → transaction class`注册表。未知action、未知handler、未知payload字段、版本不匹配一律拒绝。禁止动态SQL、shell、任意HTTP URL、脚本或模型生成命令。审批只批准一个规范化命令，不批准任意执行权限。

### 8.4 执行器
复用Core `outbox/inbox`；新增`owner_change_execution_jobs`和`owner_change_execution_attempts`用于租约、fence、执行结果和重试证据。相同`change_id + payload_hash`幂等。Core本地事务处理器可在同一事务完成业务变更、job结果、audit和outbox；跨服务处理器采用命令事件+接收方inbox，at-least-once，不声称全局exactly-once。

### 8.5 失败规则
- 在副作用开始前失败且证明未执行：可按有限策略重试。
- 接收方保证change_id幂等且可查询状态：可以安全查询并继续同一命令。
- 请求发出后响应丢失、执行结果无法证明：UNKNOWN，不自动重放。
- 目标版本变化、申请过期、角色撤销、policy撤销：拒绝执行并要求重新申请。
- 已执行动作的反向操作是新的补偿命令，必须独立审批，不能直接覆盖历史。

## 9. 双人分权与单人创始人限制

- 生产财务预算增加、模型公开发布、权限提升、退款、YC补偿等必须由申请者之外的独立审核者批准；更高风险动作可由policy要求两名独立审核者。
- 审核者按真实principal_id去重，不能用同一人的第二账号伪造分权。
- 测试环境可使用显式SANDBOX演练策略；测试审批不能批准生产动作。
- 单人创始人尚无第二审核者时，生产高风险动作保持PENDING/禁用，不提供“自己批准自己”的后门。
- 紧急路径只允许限制性止损（例如阻断某模型新调用、冻结某平台预算、撤销凭据、关闭危险功能）；需预授权的紧急权限、MFA新鲜度、原因、incident_ref和事后独立复核。紧急路径不得提高预算、发放YC、退款、提升权限、导出私人数据、发布模型或恢复服务。

## 10. 平台预算审批与生命周期

新建/提高cap需要审批；降低cap不得低于reserved+settled+overage；预算冻结后恢复必须单独审核。每个budget周期/币种独立，窗口不得重叠。预算达到cap即EXHAUSTED或FROZEN，不能自动充值。跨周期在途permit仍在原预算结算。平台预算消费不会显示为学生YC。

## 11. 事件

- `platform_ai.permit.issued.v1`
- `platform_ai.permit.claimed.v1`
- `platform_ai.usage.verified.v1`
- `platform_ai.settlement.completed.v1`
- `platform_ai.budget.frozen.v1`
- `owner.change.approved.v1`
- `owner.change.execution.started.v1`
- `owner.change.execution.completed.v1`
- `owner.change.execution.unknown.v1`

事件只包含ID、版本、金额字符串、币种、purpose、状态和reason code；不包含prompt、用户原文、密钥、完整响应。Outbox至少一次投递，消费者Inbox去重。

## 12. 监控

平台成本：`platform_ai_budget_utilization`、`platform_ai_reserved_minor`、`platform_ai_settled_minor`、`platform_ai_overage_minor`、`platform_ai_unknown_hold_age`、`platform_ai_permit_denied_total`。
审批执行：`owner_change_pending_age`、`owner_change_execution_age`、`owner_change_unknown_total`、`owner_change_handler_failure_total`、`owner_change_duplicate_event_total`。
模型观测采用固定版本OpenTelemetry GenAI语义约定；token计量必须区分供应商billable usage与估算值。Prometheus标签禁止user_id、run_id、payload_hash等高基数/敏感值；未知不写成0。

## 13. 实施顺序

1. 对实际源码、数据库迁移、身份提供方和环境部署做审计；校验旧申请状态和已有审批接口。
2. 建立动作注册表、policy版本与request context；只读O02投影。
3. 实现统一review事务与审批人数/自审/MFA检查。
4. 实现execution job、outbox、worker lease/fence、handler registry、UNKNOWN对账。
5. 建立平台预算、预算审批、版本、成本hold和账本不变量。
6. 建立平台授权Envelope和target白名单。
7. 建立单次permit、claim、usage evidence、settlement。
8. 接入02E LOCAL_FIXTURE；通过Core平台permit后才允许STAGING供应商sandbox。
9. 实施EgressGuard、网络阻断、mTLS/证书轮换、密钥Vault与审计。
10. 真实MySQL并发、故障注入、供应商sandbox、浏览器、跨服务一致性和安全测试。

## 14. 生产阻断条件

O02审批执行器未完成、平台预算未验证、permit未实现、工作负载身份未部署、EgressGuard未验证、商用授权未确认、供应商成本口径未知、usage evidence不可验证、UNKNOWN对账不可用时，所有真实平台AI外呼必须保持BLOCKED；仅LOCAL_FIXTURE可执行。不得借学生YC或02A探测预算绕行。
