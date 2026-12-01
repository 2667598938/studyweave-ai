# Yanshi R3 02F · 平台AI预算、内部调用授权与统一审批执行器

# Yanshi R3 · 02F 快速开始

## 本批范围
平台AI预算、平台内部工作授权、单次模型调用permit、真实用量证据与结算、Owner统一审批策略/审核/执行器、紧急限制性操作及运营总览。

## 先读顺序
1. `contracts/INTEGRATION.md`：权威数据、锁顺序、permit、审批状态机和生产阻断条件。
2. `features/PAI-B01.md` → `PAI-B02.md`：平台预算与成本账务。
3. `features/PAI-A01.md` → `PAI-A03.md`：授权、permit、证据结算。
4. `features/APR-01.md` → `APR-04.md`：统一审批执行器。
5. `contracts/core_additive.sql`、`openapi.yaml`、`events.schema.json`。
6. `tests/acceptance.csv` 与参考测试。

## 强制开发原则
- 先审计真实源码和生产迁移；本SQL只能在一次性MySQL数据库验证。
- 不得新建学生第二账本、学生第二permit或第二Owner审批申请表。
- 02A探测预算与02F通用平台预算分开；学生YC与平台原币成本分开。
- 生产平台AI外呼在工作负载身份、EgressGuard、平台预算、平台授权、permit和usage结算全链路通过前保持BLOCKED。
- O02高风险审批无独立审核者时不得由创始人自审；不创建虚假第二账号。
- `UNKNOWN`不等于失败、不等于0、不等于可释放；先对账。
- 任何“通过”都必须附真实命令、环境、版本、日志、测试结果和代码SHA。

## 参考测试
```bash
cd tests
python -B test_reference_platform_ai.py
```
仅验证纯逻辑参考模型，不验证MySQL、Redis、mTLS、供应商网络、生产审批或实际账务。


# 02F 研究依据与设计边界

## 已核对的项目来源
本批逐文件核对了以下现有工程材料，而不是仅凭上一轮摘要推断：

- `Yanshi_R2_Core_Schema.sql`：`quota_grants`、`task_budgets`、`quota_reservations`、`quota_allocations`、`quota_ledger`、`approvals`、`audit_logs`、`outbox`、`inbox`、`idempotency_records`。
- `Yanshi_R3_Batch01/02_接口与数据库/owner_additive.sql`：`owner_change_requests`、`owner_change_reviews`、`owner_role_grants`。
- `Yanshi_R3_Batch01/R3_Batch01_Combined.md`：所有者审批状态机、双人分权、执行器、UNKNOWN对账、紧急限制性操作和单人创始人约束。
- `Yanshi_R3_02A/contracts/core_additive.sql`：`platform_probe_budgets`、`provider_probe_runs`；该预算仅服务供应商探测。
- `Yanshi_R3_02C/contracts/core_additive.sql` 与 `INTEGRATION.md`：`cost_versions`、`billing_cost_budgets`、`billing_cost_holds`、学生YC账本与平台成本的分离原则。
- `Yanshi_R3_02D/contracts/INTEGRATION.md`：Core为外呼授权权威，Python AI为运行时，Redis不是权威账本，Agent子调用必须走统一出口。
- `Yanshi_R3_02E/contracts/core_additive.sql` 与 `INTEGRATION.md`：质量资格、模型配置版本、发布门和平台专用评测外呼许可缺口。

## 外部技术依据

1. AWS Prescriptive Guidance, *Transactional outbox pattern*：同一数据库事务写入业务状态和outbox，发布可重复，消费者必须幂等；分布式多库场景使用Saga/补偿或对账，不宣称跨服务exactly-once。
   - https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html
2. IETF RFC 8705, *OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens*：可将访问令牌绑定到客户端证书，减少被窃取Bearer Token被其他工作负载重放的风险。
   - https://www.rfc-editor.org/rfc/rfc8705.html
3. OWASP API Security Top 10：重点关注BOLA、Broken Authentication、Broken Function Level Authorization、Unrestricted Resource Consumption、SSRF和Unsafe Consumption of APIs。
   - https://devguide.owasp.org/en/07-training-education/07-api-top-ten/
4. OpenTelemetry GenAI semantic conventions：提供模型操作、Token用量、Agent/工具调用等可观测字段。GenAI属性中部分值仍处于Development或已迁移状态；prompt/messages字段可能包含敏感个人信息，因此本项目只采用必要的低基数属性，不默认采集原始prompt/output。
   - https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md
   - https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-token-metrics.md
   - https://opentelemetry.io/docs/specs/semconv/how-to-write-conventions/
5. IETF RFC 8705：OAuth mTLS客户端认证与证书绑定访问令牌。
   - https://www.rfc-editor.org/rfc/rfc8705.html
6. OWASP API Security Top 10 (2023)：API4资源消耗、API5功能级授权、API7 SSRF、API10不安全API消费等风险。
   - https://owasp.org/projects/api-security-project
   - https://api-security.owasp.org/editions/2023/en/0x11-t10/

## 设计推导与明确限制

- 平台AI预算不是学生YC：两者计价单位、付款主体、审批人、退款/补偿路径均不同。
- 02A `platform_probe_budgets` 继续只负责供应商探测；02F新增通用平台AI预算，避免把探测预算偷偷扩展为无限用途。
- 平台预算使用02C `cost_versions` 的供应商采购价版本，不使用学生侧 `model_price_versions` / YC倍率。
- 02F新增平台内部调用授权和单次调用许可；不复用学生 `model_dispatch_permits`，不写学生 `quota_grants` / `quota_ledger`。
- `owner_change_requests` / `owner_change_reviews` 是所有者变更审批唯一申请与审核来源；R2 `approvals` 仍只用于用户/Agent操作确认。
- 统一审批执行器只执行代码中白名单注册的命令处理器，不执行任意SQL、shell、URL或管理员提交的脚本。
- 内部真实模型外呼必须同时具备：有效平台授权、预算预占、单次permit、工作负载身份、数据范围允许、供应商授权与凭据有效、EgressGuard放行。
- 当前没有真实业务代码、部署身份、生产数据库、供应商账单或运行时证据。本批SQL/API/测试为候选工程设计与参考逻辑，不是生产实现。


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


# 功能级详细规格

# PAI-B01 · 平台AI预算账户与成本组合

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
创建按环境、项目、用途、供应商、币种和周期隔离的预算账户。

所有者/O12/O21；Finance Operator申请，Finance Reviewer审核，平台预算服务执行。页面为预算组合总览、币种分组、周期过滤、预算详情抽屉；cap/reserved/settled/overage/unknown分开显示。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
所有者/O12/O21；Finance Operator申请，Finance Reviewer审核，平台预算服务执行。页面为预算组合总览、币种分组、周期过滤、预算详情抽屉；cap/reserved/settled/overage/unknown分开显示。

## 5. 前端组件与状态契约
Vue3组件 PlatformBudgetPortfolio、BudgetEnvelopeTable、BudgetDetailDrawer；props为environment、purpose、provider、currency、asOf；emit requestCreate/requestAmend/freeze；无数据、0、UNKNOWN、STALE必须有不同状态。

## 6. 后端服务边界
Java Core PlatformBudgetService；Python只读投影。按provider+project+purpose+currency+window唯一；禁止跨币种直接相加；窗口半开[begin,end)，禁止重叠；新建必须绑定已批准change_id。

## 7. 数据库与数据所有权
platform_ai_budget_envelopes、platform_ai_budget_revisions；复用provider_registry、cost_versions、owner_change_requests。Core为唯一写权威。

## 8. API契约
POST /owner/platform-ai/budgets/requests；GET /owner/platform-ai/budgets；GET /owner/platform-ai/budgets/{id}。创建接口只返回change_id，不返回“已生效”。

## 9. 业务规则与不变量
预算维度服务端固定；cap为DECIMAL字符串；reserved+settled不得超cap；overage>0时FROZEN；预算周期和币种不可在amend中改变。

## 10. AI融合与模型执行边界
所有者AI可读取脱敏聚合预算，不可自行创建、提高或恢复预算。

## 11. 计费与资源控制
沿用02C cost_versions；采购价缺失、币种不明、供应商授权不支持purpose时拒绝预算启用。

## 12. 安全、权限与隐私
仅Finance Operator申请；Finance Reviewer独立审批；环境由Core运行配置决定，不信任body。

## 13. 异常处理与恢复
窗口重叠409；budget不存在404；cap格式不合法422；审批服务不可用503并保持申请草稿/未受理状态。

## 14. 测试与验收场景
T01同一维度窗口重复创建拒绝；T02不同币种分开；T03预算缺采购价不开放；T04无审批不能OPEN；T05无数据不显示0。

## 15. 面试追问与技术含金量
- 技术点：['Java BigDecimal/DECIMAL', 'MySQL唯一键与事务锁', '币种与预算维度建模', '管理后台财务可视化', '如何避免多租户/多环境预算串用？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
PAI-B01-T01..T05全部NOT_RUN；真实MySQL并发与财务口径核验后才能升级。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-B01：平台AI预算账户与成本组合。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：创建按环境、项目、用途、供应商、币种和周期隔离的预算账户。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# PAI-B02 · 平台预算修订、预占、结算与冻结

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
建立平台成本账户的cap变更、预占、结算、UNKNOWN和冻结恢复机制。

预算负责人申请cap、说明原因、提供成本依据；详情展示预算版本、有效期、冻结原因、待对账hold。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
预算负责人申请cap、说明原因、提供成本依据；详情展示预算版本、有效期、冻结原因、待对账hold。

## 5. 前端组件与状态契约
BudgetRevisionEditor、BudgetHoldTimeline、FreezeReasonPanel；按钮按权限显隐但服务端二次鉴权；cap变更前展示reserved/settled/overage影响。

## 6. 后端服务边界
PlatformBudgetLedgerService在Core事务中锁budget行；platform permit创建时同步hold；结算按cost_version重算；冻结恢复是单独owner change，不得由settlement自动解冻。

## 7. 数据库与数据所有权
platform_ai_budget_envelopes、platform_ai_budget_revisions、platform_ai_budget_holds、platform_ai_settlements；不写billing_cost_budgets（学生侧预算）或quota_ledger。

## 8. API契约
POST /owner/platform-ai/budgets/{id}/amendment-requests；POST /owner/platform-ai/budgets/{id}/freeze-requests；POST /owner/platform-ai/budgets/{id}/restore-requests；内部settle接口仅平台计费服务可调用。

## 9. 业务规则与不变量
reserve时检查cap-reserved-settled；UNKNOWN继续reserved；actual>hold记录真实actual、overage并冻结；降低cap不得小于reserved+settled+overage；新周期不吸收旧周期在途hold。

## 10. AI融合与模型执行边界
评测Runner、内容Worker、OwnerAssistant只通过Core预算服务获取可用额度，不可自行维护本地余额。

## 11. 计费与资源控制
成本使用02C cost_versions与normalizer版本；不使用学生YC倍率；金额以原币存储，跨币种换算另走汇率版本。

## 12. 安全、权限与隐私
预算变更须owner_change审批；紧急freeze可走限制性应急路径；restore必须独立审批。

## 13. 异常处理与恢复
结算证据未知保持UNKNOWN；供应商回执重复同hash幂等；不同hash进入reconciliation；冻结后禁止新permit但允许已有调用结算。

## 14. 测试与验收场景
T01并发hold不超cap；T02未知不释放；T03超额真实记账并冻结；T04预算恢复需新审批；T05重复settle不双记。

## 15. 面试追问与技术含金量
- 技术点：['Java事务与锁顺序', 'BigDecimal与币种最小单位', '财务账本不变量', 'Saga与UNKNOWN对账', '如何处理调用已经发出但响应丢失？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
纯逻辑参考测试可验证不变量；MySQL锁、供应商账单和崩溃注入均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-B02：平台预算修订、预占、结算与冻结。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：建立平台成本账户的cap变更、预占、结算、UNKNOWN和冻结恢复机制。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# PAI-A01 · 平台AI工作授权Envelope

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
为一次平台内部AI项目授予有边界的目的、数据、模型、次数和期限。

O12/O15/O14等模块的项目负责人申请：purpose、environment、dataset hash、data class、model target、调用次数、总成本、有效期。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O12/O15/O14等模块的项目负责人申请：purpose、environment、dataset hash、data class、model target、调用次数、总成本、有效期。

## 5. 前端组件与状态契约
PlatformAuthorizationWizard分步骤：项目/目的→数据来源和等级→模型目标→预算向量→风险预览→提交审批；禁止自由填写任意scope。

## 6. 后端服务边界
Core AuthorizationService负责授权状态、目的白名单、target列表与预算绑定；AI域只保存authorization_id引用和工作项状态。

## 7. 数据库与数据所有权
platform_ai_authorizations、platform_ai_authorization_targets；跨AI库run_id只存opaque work_ref，不建跨库FK。

## 8. API契约
POST /owner/platform-ai/authorizations/requests；GET /owner/platform-ai/authorizations/{id}；POST /owner/platform-ai/authorizations/{id}/revocation-requests。

## 9. 业务规则与不变量
授权绑定project_key、purpose、environment、data_scope、dataset_hash、policy_hash、expires_at、max_calls；每个target绑定provider/model/bundle hash/cost version/budget/currency/call cap/cost cap。授权不可原地扩大；扩大需新申请。

## 10. AI融合与模型执行边界
评测/索引/内容生成服务按服务身份调用；模型不得通过Prompt要求扩大授权；AI服务不能自报actor。

## 11. 计费与资源控制
允许SYNTHETIC、LICENSED_PUBLIC、INTERNAL_REDACTED；PRIVATE_USER_CONTENT默认拒绝；SECRET_OR_CREDENTIAL永不允许进入模型payload。

## 12. 安全、权限与隐私
AI Operator申请，独立Reviewer审批；scope由服务端policy映射；许可撤回需实时Core阻断。

## 13. 异常处理与恢复
dataset撤回、许可过期、bundle hash变化、policy失效、预算冻结均阻断新permit；已领取调用进入在途结算。

## 14. 测试与验收场景
T01目的越权拒绝；T02私密用户内容默认拒绝；T03跨环境拒绝；T04超次数拒绝；T05授权过期实时拒绝；T06模型target不匹配拒绝。

## 15. 面试追问与技术含金量
- 技术点：['OAuth service identity', 'ABAC/RBAC组合授权', '数据分类与最小化', '不可变授权快照', '为什么不能只靠服务账号角色？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
当前无真实身份注册表、数据许可服务和Core执行器；所有真实授权均BLOCKED。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-A01：平台AI工作授权Envelope。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：为一次平台内部AI项目授予有边界的目的、数据、模型、次数和期限。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# PAI-A02 · 平台单次调用Permit签发与领取

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
将工作授权变成一次性、可核验、可结算的模型外呼许可。

平台Worker不面向普通用户；后台仅查看脱敏permit状态、拒绝原因和预算占用。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
平台Worker不面向普通用户；后台仅查看脱敏permit状态、拒绝原因和预算占用。

## 5. 前端组件与状态契约
PlatformCallTimeline显示ISSUED/CLAIMED/UNKNOWN/SETTLED；permit token只在服务间传递，浏览器不可见。

## 6. 后端服务边界
Core PermitService原子锁authorization、target、budget、provider authorization、credential和cost version；签发permit+hold；claim时再次校验；同主体同Idempotency-Key重放返回原claim，EgressGuard另设一次性send gate，避免claim响应丢失后重复外呼。

## 7. 数据库与数据所有权
platform_ai_call_permits、platform_ai_budget_holds；不复用model_dispatch_permits或billing_cost_holds。

## 8. API契约
POST /internal/platform-ai/permits；POST /internal/platform-ai/permits/{id}/claim；GET /internal/platform-ai/permits/{id}；POST /internal/platform-ai/permits/{id}/release。

## 9. 业务规则与不变量
permit绑定request_id、payload_hash、data_ref_hash、provider/model/credential版本、bundle/config hash、max_usage、max_cost、currency、expiry；每个permit只有一个claim；同一服务主体使用相同Idempotency-Key重试claim时返回同一claim_id（幂等恢复），不同主体或不同key冲突。EgressGuard对permit/claim持久化一次性SEND_STARTED闸门；任何worker重启不得再次外呼。claimed后绝不透明重试。

## 10. AI融合与模型执行边界
DispatchFacade/EgressGuard是唯一外呼出口；SDK自动重试关闭；服务端以mTLS+短时证书绑定Token识别调用者。

## 11. 计费与资源控制
permit签发前平台预算和授权target成本双重预占；无学生YC、无学生consent、无student model_dispatch_permit。

## 12. 安全、权限与隐私
服务主体只允许授权purpose与environment；permit audience限制到Core；token证书指纹绑定；网络策略拒绝其他服务直连供应商。

## 13. 异常处理与恢复
claim响应丢失或供应商响应未知→UNKNOWN；只有可信no-send proof才能release；旧permit过期不能claim；同request_id不同hash 409。

## 14. 测试与验收场景
T01同permit重复claim只成功一次；T02跨环境身份拒绝；T03学生permit不能调用平台API；T04LOCAL_ONLY拒绝平台私有数据外呼；T05claim后超时不重发；T06无hold不签发。

## 15. 面试追问与技术含金量
- 技术点：['RFC8705 mTLS绑定Token', '一次性能力令牌', '并发CAS与Fencing Token', '网络Egress allowlist', '如何处理permit被窃取/重放？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
目前仅候选协议与参考逻辑；mTLS部署、Egress阻断、真实Core并发未验证。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-A02：平台单次调用Permit签发与领取。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：将工作授权变成一次性、可核验、可结算的模型外呼许可。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# PAI-A03 · 平台用量证据与成本结算

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
把供应商真实计量证据转成可追溯平台采购成本。

财务与AI运营查看按provider/currency/purpose分组的实际成本、UNKNOWN、差异和证据来源。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
财务与AI运营查看按provider/currency/purpose分组的实际成本、UNKNOWN、差异和证据来源。

## 5. 前端组件与状态契约
UsageEvidenceDrawer展示billable tokens、cache read/write、reasoning包含关系、provider request id、normalizer版本和证据hash；不展示prompt。

## 6. 后端服务边界
Core PlatformSettlementService校验签发/领取链、usage normalizer、cost_version与预算hold；AI服务上传引用和hash，不得自报最终账本数。

## 7. 数据库与数据所有权
platform_ai_usage_evidence、platform_ai_usage_lines、platform_ai_settlements；hold和budget状态由Core写入。

## 8. API契约
POST /internal/platform-ai/permits/{id}/usage-evidence；POST /internal/platform-ai/permits/{id}/settlement；GET /owner/platform-ai/settlements/{id}。

## 9. 业务规则与不变量
unknown dimension、usage缺失、reasoning与output重叠不明、供应商无终态均UNKNOWN；结算证据hash冲突进入对账；实际成本不得按hold截断。

## 10. AI融合与模型执行边界
OpenTelemetry记录用量与延迟；账务结算以供应商可计费usage/账单为准，不用监控histogram推导账单。

## 11. 计费与资源控制
采购成本使用cost_versions；不经过YC计算；零费用也必须有可验证的零费用证据。

## 12. 安全、权限与隐私
仅计费服务与财务审核者访问证据；对象存储短签名；敏感请求内容不进事件和日志。

## 13. 异常处理与恢复
重复同hash幂等；不同hash建case；UNKNOWN保持reserved；settled后发现错账用单独调整/补偿流程，禁止改历史。

## 14. 测试与验收场景
T01相同回执重放；T02冲突回执；T03无usage不结算0；T04真实成本超cap冻结；T05reasoning包含输出不双算；T06账单与本地差异进入case。

## 15. 面试追问与技术含金量
- 技术点：['Usage normalization', '账务证据链', 'OpenTelemetry vs billing source of truth', '幂等结算', '为什么指标监控不能代替供应商账单？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
没有供应商真实sandbox/账单，所有业务结算场景NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-A03：平台用量证据与成本结算。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：把供应商真实计量证据转成可追溯平台采购成本。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# APR-01 · 审批动作策略与请求上下文快照

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
为每类后台变更定义允许角色、风险、审核人数、MFA新鲜度、TTL及处理器。

O02策略管理页只读显示action、风险、所需reviewer数、角色、MFA要求、handler、schema版本和policy hash。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O02策略管理页只读显示action、风险、所需reviewer数、角色、MFA要求、handler、schema版本和policy hash。

## 5. 前端组件与状态契约
ApprovalPolicyTable、PolicyDiffDrawer、RequestContextBadge；政策版本只读，编辑必须提交新版本审批。

## 6. 后端服务边界
Core ActionPolicyRegistry加载签名/批准的不可变policy；请求创建时写context快照；执行时重验policy状态和hash。

## 7. 数据库与数据所有权
owner_change_action_policy_versions、owner_change_request_context；复用owner_change_requests。

## 8. API契约
GET /owner/o02/action-policies；POST /owner/o02/action-policies/requests；POST /owner/changes/{id}/cancel。

## 9. 业务规则与不变量
policy包含action_key、schema_key/hash、handler_key、risk、required_reviewers、allowed roles、mfa_max_age、request_ttl、emergency_mode；未知action不受理。初始bootstrap policy由受控迁移/签名配置建立，后续变更由旧policy审批。

## 10. AI融合与模型执行边界
AI可解释规则但不能生成或激活policy；模型建议只能创建草稿。

## 11. 计费与资源控制
策略发布本地0学生YC；如需外部AI分析，必须走平台permit。

## 12. 安全、权限与隐私
权限检查由Core基于principal和有效role grant；请求body不能指定reviewer、actor或environment。

## 13. 异常处理与恢复
policy过期、target snapshot变化、schema hash不匹配、handler不存在均拒绝；不做宽松兼容。

## 14. 测试与验收场景
T01未知action拒绝；T02policy hash变更拒绝；T03环境错配拒绝；T04schema多余字段拒绝；T05bootstrap策略不能由无审批用户覆盖。

## 15. 面试追问与技术含金量
- 技术点：['RBAC/ABAC', '策略即代码与版本化', 'Hash canonicalization', '安全配置变更', '如何避免审批规则自身被绕过？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
候选policy结构待与现有角色服务和真实认证会话对接。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-01：审批动作策略与请求上下文快照。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：为每类后台变更定义允许角色、风险、审核人数、MFA新鲜度、TTL及处理器。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# APR-02 · 独立审核、法定人数与MFA证明

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
基于现有owner_change_reviews实现可验证的独立审核和多审规则。

O02审批详情显示申请人、target版本、payload差异、风险、影响范围、已审人数、缺少角色和MFA时间；审核者必须先阅读差异再批准。单人创始人可使用TEST环境的合成审批模拟器演练法定人数和失败分支，但模拟数据不能伪装成第二个真实reviewer，也不写真实审批表。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O02审批详情显示申请人、target版本、payload差异、风险、影响范围、已审人数、缺少角色和MFA时间；审核者必须先阅读差异再批准。单人创始人可使用TEST环境的合成审批模拟器演练法定人数和失败分支，但模拟数据不能伪装成第二个真实reviewer，也不写真实审批表。

## 5. 前端组件与状态契约
ApprovalInbox、ApprovalDiff、ReviewerMfaGate、DecisionDialog；不提供批量一键批准高风险动作。

## 6. 后端服务边界
Core ReviewService事务写owner_change_reviews+review context；锁request行，校验申请人不等于审核人、角色grant有效、MFA在policy窗口内、payload hash和version相符。达到quorum时同事务更新APPROVED并创建execution job/outbox。

## 7. 数据库与数据所有权
复用owner_change_reviews；新增owner_change_review_context。禁止创建第二张review表。

## 8. API契约
POST /owner/changes/{change_id}/review（扩展现有契约）；GET /owner/changes/{change_id}/reviews；POST /owner/o02/approval-simulations（仅TEST合成演练）。

## 9. 业务规则与不变量
同一reviewer只能一条有效decision；同key同payload重放；不同payload冲突；reviewer按principal_id去重，不按账号别名计数。

## 10. AI融合与模型执行边界
AI助手可总结脱敏差异，但不能代替人类reviewer，也不能生成MFA证据。

## 11. 计费与资源控制
审批不触发模型调用，不产生学生YC。

## 12. 安全、权限与隐私
高风险生产动作至少一名独立reviewer；更高风险policy可要求两名；单人创始人缺少第二人时不能自审。

## 13. 异常处理与恢复
MFA过期、角色撤销、环境错配、payload hash变化、目标版本变化均409/403；网络不确定时GET状态，不重复批准。

## 14. 测试与验收场景
T01自审拒绝；T02同人不同账号仍拒绝（principal绑定）；T03MFA过期；T04并发审批quorum不超计；T05重复review幂等；T06无第二审核者保持PENDING；T07单人TEST模拟不写owner_change_reviews、不创建execution job、不触发真实handler。

## 15. 面试追问与技术含金量
- 技术点：['MySQL SELECT FOR UPDATE', '身份主键与人类身份去重', 'MFA step-up', '事务内Outbox', '如何防止并发审核造成超额审批？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
没有真实身份/MFA服务，审批验收均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-02：独立审核、法定人数与MFA证明。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：基于现有owner_change_reviews实现可验证的独立审核和多审规则。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# APR-03 · 统一审批执行器与命令处理器注册表

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
将APPROVED申请可靠地转成受控域命令，追踪执行结果。

O02展示READY/RUNNING/SUCCEEDED/FAILED/UNKNOWN、执行fence、最近attempt、目标域回执；无“立即任意执行”按钮。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O02展示READY/RUNNING/SUCCEEDED/FAILED/UNKNOWN、执行fence、最近attempt、目标域回执；无“立即任意执行”按钮。

## 5. 前端组件与状态契约
ExecutionTimeline、AttemptDrawer、ReconciliationPanel；retry按钮仅在执行器判定NO_SIDE_EFFECT且策略允许时出现。

## 6. 后端服务边界
Java Core ApprovalExecutor Worker；ActionHandlerRegistry白名单；LocalTxHandler与RemoteIdempotentHandler分型；复用outbox/inbox。

## 7. 数据库与数据所有权
owner_change_execution_jobs、owner_change_execution_attempts；复用owner_change_requests、owner_change_reviews、outbox、inbox、audit_logs。

## 8. API契约
GET /owner/changes/{id}/execution；GET /owner/changes/{id}/attempts；POST /internal/owner-change-executor/commands/{id}/ack仅服务间。

## 9. 业务规则与不变量
change_id+payload_hash是域命令幂等键；每次worker lease有fence；目标版本在执行时重查；UNKNOWN禁止自动重试；跨库使用事件和接收方inbox，不宣称全局exactly-once。

## 10. AI融合与模型执行边界
AI只可草拟申请与解释执行轨迹；绝不能调用执行器任意工具或拼装命令。

## 11. 计费与资源控制
执行平台AI预算的命令本身不得通过平台AI调用；执行器是确定性Java逻辑。

## 12. 安全、权限与隐私
worker使用独立service identity；action handler绑定最小权限；payload经过schema校验，禁止shell、任意SQL、任意URL和脚本。

## 13. 异常处理与恢复
本地事务失败回滚；远端响应丢失转UNKNOWN；接收方通过change_id查询；目标版本变化FAILED并要求重新申请。

## 14. 测试与验收场景
T01审批成功生成唯一job；T02重复outbox不重复副作用；T03worker崩溃fence旧worker写拒绝；T04远端超时UNKNOWN；T05UNKNOWN不盲重试；T06handler未知拒绝；T07同change_id不同payload冲突。

## 15. 面试追问与技术含金量
- 技术点：['Transactional Outbox', 'Inbox去重', 'Fencing Token', 'Saga与补偿事务', '为什么分布式系统不应承诺exactly-once？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
未连接真实域服务；job worker、outbox投递、故障注入均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-03：统一审批执行器与命令处理器注册表。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：将APPROVED申请可靠地转成受控域命令，追踪执行结果。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# APR-04 · 紧急限制性审批与事后复核

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
提供受约束的止损路径，不将紧急权限变成生产绕过通道。

紧急操作必须选择incident、目标、限制性动作、影响范围、理由和MFA；页面明确“只减权，不恢复”。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
紧急操作必须选择incident、目标、限制性动作、影响范围、理由和MFA；页面明确“只减权，不恢复”。

## 5. 前端组件与状态契约
EmergencyStopDialog、ImpactPreview、PostReviewBadge；红色只用于真正紧急阻断；必须二次确认目标和环境。

## 6. 后端服务边界
Core EmergencyChangeService仅允许policy emergency_mode=RESTRICTIVE_ONLY的固定handler；创建owner_change_request/context并标emergency；同一executor执行；24h候选事后review到期告警。

## 7. 数据库与数据所有权
复用owner_change_requests/reviews/context/execution_jobs；新增字段在request_context记录emergency_incident_ref、post_review_due_at、post_review_state。

## 8. API契约
POST /owner/changes/emergency-restrictions；GET /owner/changes/{id}/post-review。

## 9. 业务规则与不变量
允许：模型/供应商阻断、凭据撤销、预算冻结、危险功能关闭、阻止新写入。禁止：提高预算、退款、发YC、改账、提权、导出私人数据、模型上架、恢复服务。

## 10. AI融合与模型执行边界
AI可以提供风险摘要但不能触发紧急动作；不能由模型判定“紧急”。

## 11. 计费与资源控制
冻结预算不抹掉在途真实成本；permit已CLAIMED继续结算。

## 12. 安全、权限与隐私
必须有紧急角色、目标scope、fresh MFA、incident ref和短有效期；紧急操作不扩大任何数据权限。

## 13. 异常处理与恢复
目标不支持restrictive action则拒绝；紧急权限过期拒绝；事后review缺失持续告警但不自动恢复服务。

## 14. 测试与验收场景
T01非白名单action拒绝；T02无MFA拒绝；T03错误环境拒绝；T04冻结后新permit拒绝；T05已领取permit仍结算；T06缺事后review告警；T07紧急路径不能恢复模型。

## 15. 面试追问与技术含金量
- 技术点：['Break-glass design', '最小权限与止损', 'MFA freshness', '安全审计', '如何区分紧急减权和危险提权？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
真实break-glass角色、告警与事后review流程未部署；生产应保持关闭。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-04：紧急限制性审批与事后复核。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：提供受约束的止损路径，不将紧急权限变成生产绕过通道。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# PAI-O01 · 平台AI成本、授权与异常运营中心

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
为O12/O15/O14/O21提供统一的只读运营视图和异常处理入口。

按环境、purpose、provider、币种查看预算cap/reserved/settled/overage、授权有效期、permit状态、UNKNOWN、审批执行状态。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
按环境、purpose、provider、币种查看预算cap/reserved/settled/overage、授权有效期、permit状态、UNKNOWN、审批执行状态。

## 5. 前端组件与状态契约
PlatformAiOpsDashboard、PurposeCostTable、PermitSearch、UnknownHoldQueue、ApprovalExecutionQueue；所有值带as_of、freshness、currency和source。

## 6. 后端服务边界
Core提供预算/permit/审批投影；AI域提供脱敏运行摘要；跨服务只读API，不直连AI数据库。

## 7. 数据库与数据所有权
不新增权威账本表；查询复用02F预算/permit/approval表和现有run/trace投影。

## 8. API契约
GET /owner/platform-ai/overview；GET /owner/platform-ai/permits；GET /owner/platform-ai/reconciliation；GET /owner/changes/{id}/execution。

## 9. 业务规则与不变量
不同币种分开展示；UNKNOWN不能计0；缺数据显示UNKNOWN/STALE；监控指标不代替账务结算。

## 10. AI融合与模型执行边界
Owner Assistant只可查询白名单指标和脱敏聚合，不可直接读取私人提示词、用户笔记或调用执行器。

## 11. 计费与资源控制
按purpose显示真实供应商成本；02A probe成本单列，不重复纳入02F。

## 12. 安全、权限与隐私
Finance/SRE/AI Operator按scope授权；导出需独立审批；高基数ID不做Prometheus标签。

## 13. 异常处理与恢复
上游不可用保留上次值并标时点；Core不可用时禁写；UNKNOWN超时升级人工，不自动释放。

## 14. 测试与验收场景
T01多币种不混加；T02无数据非0；T03probe成本不重复；T04无权限不能查详细permit；T05私有payload不出现在日志。

## 15. 面试追问与技术含金量
- 技术点：['OpenTelemetry GenAI metrics', '低基数指标设计', '财务读模型与数据新鲜度', 'RBAC/ABAC', '如何让可观测性不泄露prompt？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
只有静态页面和模拟数据可演示；真实指标接入、权限联调和运营SLO均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-O01：平台AI成本、授权与异常运营中心。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：为O12/O15/O14/O21提供统一的只读运营视图和异常处理入口。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```


---

# API补充说明

# 02F API与实施补充说明

- 本OpenAPI为候选增量；与现有R2、Batch01、02A–02E接口合并前必须核对真实Controller/DTO/网关路由。`POST /owner/changes/{id}/review`是扩展现有审核入口，不得另开第二个审核写入入口。
- Owner申请接口返回202和change_id，不表示预算、授权或执行已生效。客户端网络超时后先GET申请/执行状态，不能盲目重新提交。
- 所有写操作必须具备Idempotency-Key；相同key+相同规范化body返回原结果，相同key+不同body返回409。变更既有对象时使用If-Match/target_version。
- 内部API须双向TLS、短时service token、audience、scope、environment、project绑定；API schema中未包含actor_id/user_id字段。服务端从工作负载身份映射project/purpose。
- `max_usage`必须由服务端根据可信adapter/tokenizer/供应商上限校验；客户端提交的max_usage仅是请求，不是证据。不能形成硬上界时拒绝签发permit。
- `max_cost_minor`由Core使用已批准cost_version重算，不接受调用方报价作为权威；币种必须与budget及cost_version一致。
- `usage-evidence`的`evidence_ref`是受控对象存储引用，Core需验证对象归属、hash、版本、大小和ACL；调用方不得提交最终VERIFIED状态，只有Core验证器能置VERIFIED。mTLS只证明服务身份，不证明账单真实。
- claim接口同一服务主体、同一Idempotency-Key重复请求返回原claim_id；不同主体/key返回409。EgressGuard另行持久化单次发送状态，claim幂等不等于允许重复外呼。
- 平台调用target必须处于平台授权scope，并绑定`provider_authorization_use_scopes`中明确批准的purpose/data_scope/operation/region组合；仅有供应商合同总状态APPROVED不足以自动推断所有用途均被许可。该表是02F对02A商业授权结构的增量桥接，不覆盖02A旧表。候选模型可在用户产品尚未ACTIVE时被内部评测，但必须具备供应商商业许可、有效凭据、成本版本和平台permit。不能借02B学生发布资格绕过供应商合同。
- `settlement`端点仅接受evidence_id与terminal_hash，不接受actual_cost_minor字段；金额由Core重算。
- 紧急限制性API不支持预算增加、退款、发YC、角色提升、模型上架或恢复。
- 审批策略初始版本由离线受控bootstrap安装；策略更新本身需要旧版本策略审批，防止无策略自授权。
- O02 execution查询只返回脱敏结果和error_code，不回显payload敏感字段、供应商密钥、学生prompt或完整模型输出。


---

# 02F-R1 · 实施审查补充与强制阻断清单

适用：R3 02F（平台AI预算及审批执行器）。本文件优先于02F原稿中冲突的候选描述；不宣称SQL或API已完成迁移。原稿与本补充一并交付，开发前须消除下列阻断并重跑契约测试。

## 1. 十项功能的独立执行流程

| 功能 | 起点与正常路径 | 失败与恢复 | 提交点 / 验收证据 |
|---|---|---|---|
| PAI-B01 创建预算 | 选择环境、用途、项目、供应商、币种和半开周期；读取采购价格；预览；提交申请；独立审核；执行器创建预算 | 周期重叠、价格缺失、申请版本变化拒绝；重新预览，不覆盖其他账户 | Core同事务创建预算、初始修订、审计、Outbox；重复change_id只返回原结果 |
| PAI-B02 调整预算 | 打开预算详情→查看在途hold和超额→填写新cap及理由→审批→锁预算行重算占用→提交修订 | 并发结算导致预览失效则冲突；超额未核对不得恢复；未知费用保持占用 | 提交后预算版本递增；不可变修订记录；同一旧周期请求仍按旧预算结算 |
| PAI-A01 工作授权 | 创建评测或内容生产工作→选择许可数据清单与purpose→选择模型和成本版本→设次数、时间及费用上限→审批→生成授权目标 | 数据范围扩大、许可撤回、成本版本失效、目标预算冻结均拒绝新调用；扩大范围新建授权 | 授权与目标列表同事务创建，授权无权限直接发起网络请求 |
| PAI-A02 签发调用许可 | 受认证worker提交work_ref、payload hash及用量上界→Core核验并双重预占→签发→领取→唯一出口发送门 | 重复申请重放原permit；领取后超时UNKNOWN；旧许可、已撤销授权不得开启新发送；不透明重试关闭 | 核验成本、次数、预占、permit及审计同事务；发送门CAS，记录payload hash、发送标记 |
| PAI-A03 费用证据 | 接收适配器回执→登记受控对象引用及证据hash→验证计量语义→按固定采购价计算→Core结算 | 证据缺失或冲突时UNKNOWN；禁止用估算替代账单；后续取得证据后对账 | 每permit单一终态结算；复核全额成本与hold差异，用户YC流水前后不变 |
| APR-01 策略版本 | 选择注册的action→展示当前策略、角色和handler→提交新版本草稿→按旧策略审核→发布 | 未注册handler、降低硬性分权规则、未知字段、无旧版批准均拒绝 | 生效指针与新策略记录、审计同事务；初始bootstrap走离线受控配置 |
| APR-02 独立审核 | 审核人从待办选申请→读取不可变差异与版本→MFA→同意/拒绝→锁申请重算有效审核数 | 自审、重复身份、已撤权、目标变更、过期拒绝；MFA过期需重新认证 | 审核与达到quorum时的执行job/outbox同事务；审核成功不表示业务变更已经发生 |
| APR-03 执行命令 | worker领取READY job及fence→验证当前策略/目标→执行固定handler→保存结果→更新展示 | 无副作用失败可有界重试；外部副作用不确定转UNKNOWN；先查询接收方状态；旧fence拒绝写回 | 本地业务与结果同事务；跨服务接收端按change_id去重并持久化回执 |
| APR-04 紧急止损 | 选择生产目标、限制性动作与事件编号→预览→MFA→Core写权威阻断及审计→后台异步排空与复核 | 普通队列拥塞不能延迟阻断；Core不可用则外呼fail-closed；恢复只能走新审批 | 阻断线性化后禁止新增准入；在途保留费用；记录紧急权限与事后复核时限 |
| PAI-O01 所有者成本总览 | 选择环境/周期/币种→获取Core快照→下钻预算/授权/permit→进入对账或审批 | 数据源延迟显示STALE，缺失显示UNKNOWN；跨币种不直接相加；无权限列脱敏或隐藏 | 只读请求无账本副作用、无外呼；汇总与逐笔数据可核对，标注as_of |

## 2. 三个数据状态机必须分离

### 2.1 审批决策与执行任务
沿用Batch01 `owner_change_requests.state` 的兼容状态，`owner_change_execution_jobs.state`为执行权威。请求状态只能由Core事务或执行结果投影更新，浏览器不能修改。

| 审批申请状态 | 执行任务状态 | 展示与允许操作 |
|---|---|---|
| PENDING | 无 | 审核/取消，禁止执行 |
| REJECTED / EXPIRED / CANCELLED | 无 | 只读，可新建申请 |
| APPROVED | READY | 已批准，等待执行；不得显示已生效 |
| EXECUTING | RUNNING | 执行中；不得再次执行 |
| SUCCEEDED | SUCCEEDED | 已完成，查看权威结果 |
| FAILED | FAILED | 失败；只有证明无副作用、且策略允许才可受控重试 |
| UNKNOWN | UNKNOWN / RECONCILIATION_REQUIRED | 对账，禁止盲重试 |

兼容修订：`ChangeAccepted.state`候选枚举缺少REJECTED、EXPIRED、CANCELLED。写入申请的202只返回受理状态（一般PENDING）；查询应另定义完整`ChangeView`，包含`approval_state`与`execution_state`，不可用一个通用ResourceView隐藏区别。执行超时不能自动把批准视为完成。普通审批的紧急路径例外必须由固定策略明确定义，不伪造reviewer或审核记录。

### 2.2 Permit与发送状态
`ISSUED/CLAIMED/UNKNOWN/SETTLED/RELEASED/REVOKED/EXPIRED`为permit生命周期；`NOT_STARTED/SEND_STARTED/RESPONSE_RECEIVED/UNKNOWN/PROVIDER_CONFIRMED_NOT_ACCEPTED`为独立发送证据。SEND_STARTED不是permit状态。读取、领取、发送三个权限分开。重复领取返回已有claim不构成再次发送授权。

发送门与预算冻结、授权撤销竞争必须经过权威门校验；当发送门持久化成功后崩溃，即便网络可能尚未发出，也按可能发送处理。Core和外部供应商不具备同一事务，因此不保证物理网络发送的exactly-once。除可信供应商证据或未领取且不可再领取的证明外，不释放预占。

### 2.3 费用状态与数字类型
`UNKNOWN`不等于0。原`PlatformSettlementView`要求actual_cost_minor为字符串，与UNKNOWN状态冲突。候选修订：`state=UNKNOWN`时actual_cost_minor=null，overage_minor=null，必须返回reserved_cost_minor和reason_code；终态SETTLED/RELEASED才要求真实非负金额十进制字符串。RELEASED必须有未发送证明。OpenAPI应以oneOf或if/then明确不同状态的字段约束。不得在前端用`Number(null)`、`||0`把未知显示为0。

金额沿用02C采购成本口径：币种ISO最小单位的DECIMAL(24,8)，如CNY的1.00000000代表1分，不代表1元；API传十进制字符串，Java BigDecimal，Python Decimal或有理数，向上取整至10^-8最小单位的规则与02C一致。前端展示元时须除以100；非CNY使用批准的币种指数，不假定所有币种都是两位小数。演示手册的CNY金额只用于展示逻辑，不可作为SQL口径。禁止直接跨币种相加。供应商真实发票与按计量规则计算的暂估成本分开对账，不宣称暂估金额就是最终发票。

## 3. 生产阻断：超额恢复必须保留历史

现有DDL规定`overage_minor>0`时必须FROZEN，因此仅提高cap再切为OPEN会违反CHECK；直接清零overage会丢失真实成本。02F初稿未给出可执行的恢复交易。先禁止该恢复动作进入生产，后续通过经独立审批的预算修订与超额重分类补齐。

候选方案：对已核验且尚未吸收的overage建立不可变的重分类记录（引用settlement、原budget/target、change_id及金额；每次记录唯一幂等键）。在同一Core事务按锁序校验：`new_cap >= reserved + settled + overage`；将预算层本次确认的overage等额转入cap内settled，保留原settlement全额及历史overage，降低当前未吸收overage。授权target的超额仍独立冻结，禁止仅恢复预算就继续使用原target；如原目标上限不足，新建经审批的授权目标，而非静默扩大。对账证据缺失不得重分类。所有当前累计数必须可由逐笔证据与重分类重算。无需将settlement或历史审计删除。

暂不提供最终DDL迁移：必须确认02C预算账本与02F修订表是否能够复用，以及真实财务对账要求。以上是待实施的明确阻断，不是已完成的会计系统。

## 4. 生产阻断：紧急限制性动作不得等待普通执行队列

02B已经确定紧急阻断不得等待普通审核，02F初稿却将其交给通用executor。对所有能直接在Core权威数据上实现的限制性动作（停止新增模型准入、冻结平台预算、撤销内部授权），采用专用同步事务：认证、紧急权限、MFA、目标版本、incident和固定action白名单校验→写入权威禁止标志、紧急申请及审计→提交；异步job只做缓存失效、通知、排空、复核协调。用户收到成功仅表示权威限制已提交，不能说已撤回在途供应商请求。凭据供应商侧撤销等外部动作独立跟踪，不能假定本地阻断等于远端撤销。恢复走独立正常审批。若部署未支持权威阻断事务则相关生产外呼禁止启用。

## 5. 其他契约阻断和实施要求

- 预算窗口唯一索引只约束相同window_start，不能防止不同起点的区间重叠。并发创建必须对环境+项目+purpose+provider+currency的稳定scope行加锁，再检查 `existing.start < requested.end AND existing.end > requested.start`；需选定真实锁表/唯一键迁移，并用两个独立数据库连接测试。不能依靠前端检查。
- 用量证据目前`UNIQUE(permit_id,provider_request_id)`可能拒绝同一供应商请求后续修正证据。先区分原始回执、冲突证据、经批准调整；冲突应进入不可变证据记录，不能因唯一键失败而丢弃。单一终态结算保留，已结算后的供应商账单调整应走单独补偿/对账，不改历史。正式表结构待账务迁移审定。
- `platform_ai_authorization_targets`目前外键绑定`eval_bundle_versions`；若内容生成、索引、Owner助手无法拥有等价的评测bundle，必须建立通用执行配置注册及迁移策略或限制适用purpose，不得为绕过外键创建虚假评测版本。
- `provider_authorization_use_scopes`的`change_id`唯一约束意味着一个审批只创建一条scope；UI不得暗示一次批量提交多个scope会自动全部通过，除非另行设计原子批命令与子项记录。
- 审批执行的接收方必须验证服务身份、固定动作、payload_hash及目标版本；幂等凭证需与本地副作用同事务。远端无法查询且响应丢失时维持UNKNOWN，禁止使用普通重试按钮。
- 原稿第4.1节Purpose × Data Scope说明重复，不表示两份独立策略；以同一规范化矩阵作为唯一数据源。原稿中通用主流程由本文件第1节的十条独立流程细化。

## 6. 新增阻断验收用例（尚未执行）

| 编号 | 测试 | 必须结果 |
|---|---|---|
| F-R01 | 两个事务同时创建不同起点但重叠的预算周期 | 最多一个成功，另一个409 |
| F-R02 | UNKNOWN结算API及UI | 金额null，仍显示hold，不能显示零成本 |
| F-R03 | CNY 123.45最小单位展示 | 依据展示舍入政策呈现约1.23元，保留原值；不能显示123.45元 |
| F-R04 | 超额10，调整cap后未重分类就恢复 | 拒绝，历史超额与hold不丢失 |
| F-R05 | 已核验超额重分类重复命令 | 仅一次重分类，原结算记录不修改 |
| F-R06 | 预算恢复但授权target仍冻结 | 新permit拒绝 |
| F-R07 | 审批队列积压且发起紧急模型阻断 | Core权威阻断独立提交，新准入拒绝 |
| F-R08 | 权威服务不可用且缓存仍显示模型可用 | 拒绝新增外呼 |
| F-R09 | 发送门成功后进程崩溃 | UNKNOWN保留费用，重启不重发 |
| F-R10 | 已结算供应商请求收到冲突账单 | 冲突证据持久化，进入对账，不覆盖原记录 |
| F-R11 | 审批被拒绝、过期、取消 | API与UI可区分，均无执行job |
| F-R12 | 内容生成配置无合法bundle | 阻断授权，不生成虚假评测记录 |
| F-R13 | 紧急限制已生效但供应商撤销尚未知 | UI分别显示本地阻断、远端状态未知 |
| F-R14 | 学生发起普通请求却传平台permit | 服务身份及scope拒绝，双方账本不变 |

## 7. 实施交接

先阅读02F原始契约，再阅读本补充；所有冲突以本补充的阻断和兼容方案为准。开发AI必须先提交真实迁移方案与API差异，再运行一次性MySQL、OpenAPI实例验证、跨服务集成和安全测试。未完成上述14个新验收用例，不得将02F标为L4，不得开启生产平台AI外呼。现阶段仅L1设计；没有修改GitHub或真实业务数据库。
