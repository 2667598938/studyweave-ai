# R3 · 02A 供应商、凭据、模型草稿

这是 **增量小批次**，不替换 R2 或 R3 Batch01；保留所有历史范围。8项功能分别写明产品目的、边界、UI/UX、组件、后端、接口、实体、事务、AI/费用、安全、失败恢复及三个验收场景。当前均为 L1 候选，尚未编码。先阅读 contracts/INTEGRATION.md，再按 SUP-01 → SUP-02 → KEY-01 → KEY-02 → KEY-03 → KEY-04 及 MOD-01 → MOD-02 实施；模型登记可与密钥绑定并行，模型探测依赖有效凭据和平台预算。正式流量不开放。

原始基线：R2 Complete Engineering Kit、R3 Batch01 Owner Console、119动作审计。具体来源映射见 traceability.csv。后续 02B 聚焦模型上架、灰度、停用/恢复、授权到期及紧急密钥处置；其他后台与用户端功能保持待细化。不要将本批映射到 O11-F01 等原条目解释为整条已经完成。

## 给开发AI的指令
先审计真实仓库，核实基线、表与服务是否存在。逐个读 features 下八份功能规格及共享契约，建立独立开发分支。首先实现 mock 环境，按 tests/acceptance.csv 验收；不得直接部署SQL、绑定真实密钥、发真实探测或上架模型。缺失审批、端点准入、证据对象、Vault、平台预算依赖时应明确阻塞，不得绕过；先使用明确标记的测试替身。提交真实截图、接口测试、数据库断言、费用断言及脱敏审计。未通过模块验收不进入下一功能。当前包仅是工程设计，不是已实现软件。


---

# 共享执行契约与现有基线冲突处置

## 范围与裁决
- 来源：R3 Batch01 O11-F01/F02/F03/F05/F06、R2 `model_catalog`, `model_price_versions`, `model_calls`, `task_budgets`, `outbox`, `idempotency_records` 以及 R3 `owner_provider_configs`, `owner_change_requests`, `owner_change_reviews`。本批 02A 是增量候选，不宣称完成 O11：O11-F04 灰度、F05 供应商/模型停用与恢复、F06 持续到期监控与政策撤销等仍待下一批。模型能力探测不是上架。
- `provider_registry`、`provider_credentials`、`provider_authorizations`、`provider_model_bindings` 为拟议新权威模型。原 `owner_provider_configs` 仅作为迁移输入/只读兼容投影，不允许两套并行写。先核对实际源码与数据，使用不含密钥的映射表记录旧provider/revision到新ID；重复、无法核实授权、未知凭据状态留在隔离草稿。旧数据不删除。迁移与回滚需另审。`model_catalog` 保持权威模型目录，`model_price_versions` 保持权威用户价格版本；不另建第二个目录。
- 现有 `/admin/models/{model_id}` 不得绕过权威生命周期或直接改供应商绑定。旧 `/owner/o11` 为摘要只读；`/owner/changes/disable-provider` 不在本批实施，不允许原接口假装已停用。现有审核 `POST /owner/changes/{change_id}/review` 保持 ReviewBody(decision,payload_hash,version,reason)，追加按动作权限校验、MFA/环境绑定、幂等键；审批与实际执行分离。需要补充通用审批查询、取消、执行状态API（O02后续批），本批依赖已存在的受控内部审核执行链，否则所有变更停留草稿。
- 端点配置ID、Vault别名ID、证据对象ID引用各自服务；R2无完整专用端点/密钥服务契约，本批明确接口依赖，尚未提供这些服务的DDL与生产实现。平台预算审批由O02/O12后续工作提供；不得用学生预算代替。没有前置依赖，真实探测按钮关闭，只能使用隔离mock。
- 02A 不允许新登记供应商或模型产生生产流量。`provider_registry.state` 仅DRAFT/SUSPENDED；`model_catalog.state` 仅本批DRAFT；后续批准上线时另行迁移状态约束。下游模型目录和实际调度均过滤。本文中的轮换准入逻辑为后续生产接入的强制接口约束，当前可在隔离测试验证。

## 权限映射与数据边界
| 权限 | 角色候选 | 约束 |
|---|---|---|
| owner.o11.read | OWNER、AI_OPERATOR、AUDITOR | 仅本环境；普通学生及教师不允许 |
| owner.provider.create / owner.model.create | AI_OPERATOR | 仅草稿，登记不等于上线 |
| owner.provider.authorization.request | AI_OPERATOR | 审批人应有商业授权审查能力，非申请者 |
| owner.credential.request / rotate.request / revoke.request | AI_OPERATOR 或 SRE | step-up MFA；审批需独立SECURITY_REVIEWER |
| owner.credential.read | 安全授权运维与审计 | 无密钥及Vault地址 |
| owner.credential.probe / owner.model.probe | AI_OPERATOR | 平台预算已批准，执行主体无用户数据权限 |
| owner.change.review | 具对应action scope的独立审核者 | OWNER也不得自审 |

所有状态更改生成 audit_logs 及 request_id；审计不写合同全文、密钥、Authorization header、原始响应和供应商错误正文。证据查看独立权限检查。禁止前端缓存敏感内容；HTTP Cache-Control: no-store。管理员AI助手只允许脱敏查询，不赋予申请/审批/撤销工具权限。

## API通用约定
- 路径均在 `/api/v1` 下；响应字段以本批 OpenAPI 为准。部署环境由受认证主机与服务主体绑定，不信任URL/query/header的自报环境。ULID 26字符大写；UTC；货币字段使用ISO币种；上限以整数最小货币单位传输（例如分），实耗以十进制字符串传输，保留8位小数。不得把输入/输出Token直接相加当费用。
- 403 DENIED / ENV_MISMATCH；404 NOT_FOUND（无对象发现权时不泄漏存在性）；409 VERSION_CONFLICT / DUPLICATE_KEY / IDEMPOTENCY_CONFLICT / CREDENTIAL_IN_USE；422 ENDPOINT_UNAPPROVED / INVALID_AUTH_WINDOW / EVIDENCE_INVALID / PROBE_REQUIRED / BUDGET_INSUFFICIENT；429 RATE_LIMITED；503 DEPENDENCY_UNAVAILABLE。重试仅GET或确定未执行且幂等的写入。
- `expected_version` 绑定路由资源：provider变更及模型登记绑定 provider_registry.version；credential探测、撤销绑定provider_credentials.version；模型探测绑定 provider_model_bindings.version。执行时同时记录并校验相关父级版本、授权证据、适配器版本，防止仅校验一个局部version导致TOCTOU。
- 列表游标签名绑定查询条件、主体和环境，按 `(created_at,id)` 倒序；不能跨筛选复用。所有查询响应标明as_of；未知供应商成本不可默认为0。当前OpenAPI仅提供本批5个读操作，授权详情/审批详情及执行追踪未全部细化，先由既有受控审批系统提供或禁用相应操作。

## 后端工程结构与事务次序
`yanshi-core/modules/provideradmin/{api,application,domain,infra}`: `ProviderRegistrationService`, `ProviderAuthorizationService`, `CredentialBindingService`, `CredentialProbeService`, `CredentialRotationService`, `CredentialRevocationService`, `ModelRegistrationService`, `ModelCapabilityProbeService`。Controller只解析请求；领域服务校验不变量；Repository使用显式事务。禁止直接将JSON映射为任意列更新。

`yanshi-ai/app/gateway/{providers,registry,credential_resolver,probe_worker,usage}`：provider适配器以版本化固定配置实例化；secret resolver只能读已授权别名；ProbeExecutor不持有用户聊天、用户数据库或账本写权限。所有外呼经同一受控出口；日志与异常按白名单字段归一化。

锁顺序：provider_registry → provider_credentials（按id排序）→ provider_model_bindings（按id）→ platform_probe_budgets → provider_probe_runs → outbox。若操作先读取probe_id，先非锁读取用于定位，再按照锁顺序重新读取校验。批准凭据轮换时先将旧凭据ACTIVE→DRAINING，再新凭据CANDIDATE→ACTIVE，再更新registry指针（同事务，不向外暴露中间状态）。唯一索引防止双ACTIVE；指针和状态同事务维护，孤立状态由一致性审计发现并阻断外呼。

## 凭据与探测状态流
```mermaid
stateDiagram-v2
  [*] --> CANDIDATE: bind approved
  CANDIDATE --> CANDIDATE: probe PASS or FAIL
  CANDIDATE --> ACTIVE: rotate approved + current PASS
  ACTIVE --> DRAINING: replace atomically
  DRAINING --> REVOKE_PENDING: zero in-flight and known settlement + approval
  REVOKE_PENDING --> REVOKED: vault disabled and upstream revocation evidence
```
探测PASS不改变凭据生命周期；审批失败保留原状态；供应商外部撤销不可通过回退数据库恢复。未完成的未知调用需对账。正常撤销禁止未验证的active退役数量；紧急泄漏例外需后续独立安全流程。

## 探测任务与平台预算协议（候选）
1. Core核对授权证据允许测试、价格快照、环境及预算币种；检查已批准的最大费用。事务锁定预算，`reserved += max_cost`，插入probe与Outbox；同一Idempotency-Key仅保留一次任务。无可靠单价上界则拒绝外呼。每项探测在剩余预算内执行，限制输入、输出、并发和步骤数。
2. 事件 `provider.probe.requested.v1` payload 只含 `probe_id, provider_id, provider_version, credential_id, credential_version, model_id|null, model_version|null, capabilities[], adapter_version, endpoint_profile_id, suite_hash, price_snapshot_hash, platform_budget_id, max_cost_minor, currency`。不含secret或用户内容。Core内部领取接口必须绑定 worker主体、fence 与 lease；Python使用独立平台调用记录，以(probe_id,capability)唯一。事件重复投递不等于重新外呼。
3. AI外呼前持久化DISPATCHING。若网络异常、崩溃或供应商无幂等/查询支持导致结果不明，则UNKNOWN，禁止自动重试。下一次恢复不能凭过期lease再次发送。每项结果通过受认证内部回执送Core：`probe_id, fence, capability, result, provider_request_id|null, usage_ref|null, error_code|null, evidence_ref|null, price_snapshot_hash`。回执重复同内容幂等；hash不同进入冲突审计。Core根据经核验的供应商用量与快照重算实际成本，不能仅相信AI报出的金额。ProbeView只暴露脱敏证据。
4. 全部结束且成本已知：`reserved -= max_cost`，`settled += actual_cost`（actual不超过预占）；同事务写settlement_state=SETTLED。明确未外呼才允许RELEASED。UNKNOWN保留预占。若供应商实际费用超出上限，记录真实actual、冻结预算与探测，保留预占，进入OVERAGE_REVIEW，等待独立财务补充预算并核销；不能把费用截断或转给学生。所有平台探测前后学生YC余额及流水必须不变。
5. Probe状态与费用状态独立；PASS只能表示能力通过，可能仍有待对账费用。汇总规则：任一UNKNOWN则UNKNOWN；无UNKNOWN但任一FAIL/NOT_SUPPORTED则FAIL；全部PASS才PASS。证据只对绑定版本有效。候选有效期24h，可经配置缩短，生产上线时需独立评测。
6. `provider.config.changed.v1` payload: `provider_id, version, change_id, active_credential_id|null, active_authorization_id|null, state`。AI Inbox按event_key去重，CAS只接受单调版本。后续正式外呼必须由Core每次签发绑定当前版本、模型、凭据、请求ID和费用预占的准入许可，原子标记发起；旧版本及已过期许可不得重新发起。已经签发且可能已发起的请求视为在途，轮换后不保证能取消。准入许可服务及正式上架门仍待02B，02A仅验证合成请求。

## 前端页面与视觉资产
路由 `/owner/o11/providers`（列表）、`/owner/o11/providers/:providerId`（详情，tabs=overview|authorization|credentials|models|probes）。详情以真实配置、状态差异和证据为核心，不使用装饰图表。图标统一用项目线性图标。详情抽屉提供深链接，返回恢复列表筛选。发布、灰度、停用和恢复入口未实现前不显示为可执行。不得使用用户端学习动画素材填充管理后台。所有状态文字加图标，不依赖颜色。设计稿尚待高保真实际验收。


---

# SUP-01 · 登记供应商

**需求来源**：R3 Batch01 O11-F01；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
所有者或AI运营登记一个平台签约供应商。只生成不可调度的草稿；不开放任意代理地址，不创建学生可见模型。

## 2 页面与交互（布局、反馈、状态）
供应商列表顶部「登记供应商」进入右侧宽480px抽屉。表单从上至下：供应商标识、显示名称、适配器类型、已审核端点配置ID。下方只显示环境和当前准入状态；主按钮「保存草稿」，不写「启用」。列表列为名称、适配器、商业授权、凭据状态、模型数量、更新时间。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
ProviderCreateDrawer：props {environment, endpointOptions}；emit submitted(providerId), close；ProviderList 使用 queryKey [env,provider,cursor,filter]。标识校验通过才提交，保存时锁定提交按钮，409保留输入并提示已有供应商；关闭脏表单需确认。

## 4 后端服务与事务
Core Controller→校验主体环境、adapter及endpoint profile→事务插入 registry 与审计、幂等记录。endpoint profile 只能引用运维审核后的固定 HTTPS host、端口及路径前缀；运行端禁跟随重定向，DNS及出口规则拒绝内网、metadata及未知域。供应商标识一旦创建不可修改；变更显示名称或适配器绑定另立后续功能。
服务入口：`ProviderRegistrationService`；权限：`owner.provider.create`。

## 5 接口与数据实体
`POST /owner/providers`，请求schema `CreateProvider`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_registry`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
provider_key 在同一部署库唯一；adapter_key 与受版本控制的适配器注册表匹配；endpoint_profile_id 不接收任意 URL。创建返回 DRAFT，未填商业授权和凭据不算健康。

## 7 AI、算法与费用
供应商注册为本地管理操作，不调用云端模型，不扣学生YC；无AI工具执行权限。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| SUP-01-T01 | 有效的三项标识和已登记端点 | 201，registry 仅一行，商业授权未核验；无网关请求 |
| SUP-01-T02 | 同标识不同幂等键并发创建 | 恰好一个201，另一个409，不产生第二条供应商 |
| SUP-01-T03 | 未登记端点或跨环境引用 | 422/403，数据库无新增记录，出口调用为0 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# SUP-02 · 登记商业授权与数据政策

**需求来源**：R3 Batch01 O11-F06；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
登记并独立复核商业转售/面向终端用户服务的允许范围、地区、有效期和数据传输条件。未知、过期或未审核的授权不能开放真实模型。

## 2 页面与交互（布局、反馈、状态）
供应商详情「商业授权」标签显示当前有效证据、授权范围、允许服务地区和数据处理摘要；编辑草稿使用两列字段，证据从审核过的私有对象存储选择，底部显示变更差异与申请按钮。明确提示「提交审核不等于获得许可」。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
AuthorizationEditor：props {providerId,version,currentAuthorization}；emit requestCreated(changeId)；日期用UTC ISO格式传输，界面按用户时区显示；禁止客户端预设商业许可为是，UNKNOWN显式选择；审核详情复用O02差异面板。

## 4 后端服务与事务
Core先核验证据对象归属及文件扫描状态；保存不可变授权候选，创建 owner_change_requests；申请与候选hash同事务。另一授权审查人复核文件内容、服务地区、数据处理限制，批准后CAS发布授权指针及Outbox。过期由网关执行准入时重新判断，不依赖定时任务。撤销/到期阻止新请求；在途保留真实用量，政策更新需重做能力及准入评估。
服务入口：`ProviderAuthorizationService`；权限：`owner.provider.authorization.request`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/authorization-requests`，请求schema `AuthorizationRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_authorizations`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
authorization_scope=UNKNOWN/DIRECT_ONLY/END_USER_SERVICE；仅END_USER_SERVICE且review_state=APPROVED、valid_from<=now<valid_until、region匹配才满足学生调用商业条件。证据可读仅授权审查角色；禁止跨环境复制。

## 7 AI、算法与费用
证据人工审核；AI可生成不具审批权的摘要但不在本批实现，审核与本地查询不扣学生YC。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| SUP-02-T01 | 授权范围明确且独立审核 | 202申请，审核后发布版本；未发布前学生准入仍拒绝 |
| SUP-02-T02 | 授权已过期或地区不匹配 | 新调用拒绝，即使Redis缓存仍显示旧授权 |
| SUP-02-T03 | 申请者自审、证据替换或版本冲突 | 403/409，原授权不变，审计无合同正文 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# KEY-01 · 绑定新凭据引用

**需求来源**：R3 Batch01 O11-F03；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
将平台专用密钥管理服务内已经安全导入的凭据绑定为候选版本。浏览器、业务库、聊天、Agent及日志均不得接触明文密钥。

## 2 页面与交互（布局、反馈、状态）
凭据标签以版本列表展示候选、已验证、使用中、退役等状态，只展示短内部ID、创建时间、最近验证时间。点击「绑定凭据」选择已登记的Vault引用别名，不显示实际secret路径或Key；提示先通过受控密钥管理工具导入。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
CredentialBindDrawer props {providerId,version,availableAliases}；emit requested(changeId)；禁止密码输入、复制Key、localStorage缓存。列表组件 CredentialStatusTable 仅渲染服务端掩码标识；无权用户没有选择器，服务端仍拒绝。

## 4 后端服务与事务
平台运维先在独立密钥管理工具按环境导入，生成不透明vault_alias_id；Core检查受信绑定服务的环境和provider归属元数据，申请经独立审批后写候选凭据行。保存失败不自动删除Vault对象，由孤儿扫描任务标记人工清理。Core无GetSecret权限。Python仅专用执行身份按有效别名短时读取，凭据不进入事件。
服务入口：`CredentialBindingService`；权限：`owner.credential.request`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/credential-requests`，请求schema `CredentialRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_credentials`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
候选 credential_state=CANDIDATE，不等于可调用。唯一(provider_id,revision)及vault_alias_id；一个引用不可在环境之间复用。旧凭据保持不变。

## 7 AI、算法与费用
本地管理操作0学生YC；密钥不提供给LLM，也不允许管理AI调用绑定接口。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-01-T01 | 绑定属于本环境的引用 | 申请通过后生成候选，无明文、无模型调用 |
| KEY-01-T02 | 引用属于其他供应商或环境 | 403，未产生凭据候选 |
| KEY-01-T03 | Vault元数据服务超时 | 503/UNKNOWN，按申请ID查询，禁止假定引用有效 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# KEY-02 · 验证候选凭据

**需求来源**：R3 Batch01 O11-F02;O11-F03；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
在已审批的运维预算内测试候选凭据是否能够访问指定供应商；不证明商业授权或模型教学质量。

## 2 页面与交互（布局、反馈、状态）
列表行「验证凭据」打开轻量确认弹窗：端点标识、测试类型、平台费用上限、有效期；提交后显示队列状态、耗时和脱敏错误分类。失败可查看处理建议，但不自动无限重试。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
CredentialProbeDialog props {credentialId,version,platformBudgetId}；emit jobCreated(probeId)；ProbeTimeline 轮询GET probe，关闭抽屉可恢复；401供应商错误映射 AUTH_FAILED，不直接显示原始HTTP正文。

## 4 后端服务与事务
Core校验凭据候选、当前授权允许测试、端点准入、平台预算授权；创建探测任务及Outbox，Python worker以lease+fence领取，使用固定无用户数据的合成请求和最小输出上限。无供应商请求状态证据的超时标UNKNOWN，等待对账，不盲重发。验证通过仅对该凭据、adapter及endpoint版本有效。
服务入口：`CredentialProbeService`；权限：`owner.credential.probe`。

## 5 接口与数据实体
`POST /owner/credentials/{credential_id}/probes`，请求schema `CredentialProbeRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_probe_runs`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
结果状态 QUEUED/RUNNING/PASS/FAIL/UNKNOWN；记录 adapter_version、endpoint_profile_id、provider_request_id（可空）、error_code、usage_ref、finished_at，PASS必须来自真实受控探测证据；不记录原始密钥或响应。

## 7 AI、算法与费用
探测可能产生真实API费用，使用平台批准预算；不得扣学生YC，不允许LOCAL_ONLY用户路径触发探测。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-02-T01 | 有效候选且预算足够，mock返回成功 | 只产生一个探测任务，状态PASS，学生YC变化0 |
| KEY-02-T02 | 供应商返回401 | FAIL/AUTH_FAILED，不重试，不开放凭据 |
| KEY-02-T03 | 超时但供应商可能已处理 | UNKNOWN，保留平台预占、无重复请求，待对账 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# KEY-03 · 激活新凭据与轮换旧凭据

**需求来源**：R3 Batch01 O11-F03；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
在不中断在途调用的前提下更换凭据。新请求使用新的已验证凭据，旧凭据只允许历史在途调用结算；本批不开放新供应商生产流量。

## 2 页面与交互（布局、反馈、状态）
轮换向导显示旧版本→新版本、最近探测证据、受影响模型数量、在途调用数量（未知时显示未知）、目标配置版本。第二步预览差异，填写原因，提交独立审批；执行期间显示DRAINING及各节点确认。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
RotationWizard props {providerId,version,eligibleCandidates}；emit requestCreated(changeId)；PreviewPanel 保存服务端返回的目标version/hash，不信任客户端计算；提交409提示重新预览，申请后链接O02。

## 4 后端服务与事务
Core执行器锁定registry行并复验审批hash、版本、授权、探测证据与时效；同事务切换active_credential_id、新凭据ACTIVE、旧凭据DRAINING并写Outbox。Python收到版本事件后刷新；每次外呼前必须按权威版本获取短时准入许可，旧配置缓存不能授权新调用。已开始调用保留call→credential映射与价格快照。若分发失败显示DEGRADED，禁新调用直到重同步；禁止自动回退到已撤销凭据。
服务入口：`CredentialRotationService`；权限：`owner.credential.rotate.request`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/rotation-requests`，请求schema `RotationRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_registry;provider_credentials`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
同provider至多一个active pointer；候选必须PASS且探测绑定当前端点/adapter版本。使用 Core CAS 和事务行锁，不使用Redis作为权威；新旧凭据和审批同一操作关联，分发确认不等于在途请求归零。

## 7 AI、算法与费用
不使用LLM决策；可选的灰度合成验证消耗平台预算，已产生用户调用按原价格结算。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-03-T01 | 经审核激活已验证候选 | active指针唯一；旧凭据DRAINING；新许可仅绑定新版本 |
| KEY-03-T02 | 同一版本两次轮换申请并发执行 | 一条成功，另一条409/stale；无双active |
| KEY-03-T03 | 事件重复/延迟或节点离线 | 幂等应用单调版本；旧节点拒绝新请求；原在途可结算 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# KEY-04 · 撤销退役凭据

**需求来源**：R3 Batch01 O11-F03;O11-F05；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
正常退役后撤销凭据在研时内的使用资格，并独立核对供应商侧密钥是否实际失效；不是删除历史账单。紧急泄漏处置走后续专门停用功能。

## 2 页面与交互（布局、反馈、状态）
退役凭据行显示「申请撤销」；详情显示在途数、UNKNOWN数、Vault引用状态和供应商撤销证据。当前active凭据按钮禁用并解释须先轮换；有在途或未知调用时阻止正常撤销。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
CredentialRevokeDialog props {credentialId,version,inflightCount,unknownCount}；emit requestCreated(changeId)；数量缺失显示未知而非0；再次确认原因。撤销进度同时显示平台禁用与供应商侧撤销两种状态。

## 4 后端服务与事务
Core锁定registry及credential，拒绝active、未知或未清算调用；审批后标REVOKE_PENDING并禁止任何新许可，发事件要求受控Vault执行者撤销绑定。供应商侧通过已审核的独立操作完成撤销，若无接口则人工上传非密钥证据。两边都确认后REVOKED；未知时保持REVOKE_PENDING，不自动假定成功。审计与call绑定永远不因撤销删除。
服务入口：`CredentialRevocationService`；权限：`owner.credential.revoke.request`。

## 5 接口与数据实体
`POST /owner/credentials/{credential_id}/revoke-requests`，请求schema `RevokeRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_credentials`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
REVOKED只能从REVOKE_PENDING进入且vault_disabled_at和upstream_revoked_at均有证据；已撤销引用不得再次绑定。真正的外部撤销可能不可逆，不可用状态回退冒充恢复。

## 7 AI、算法与费用
无模型调用；供应商凭据操作属于平台安全成本。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| KEY-04-T01 | 无在途且双人审核、两侧均确认 | REVOKED且所有历史用量可查询 |
| KEY-04-T02 | 仍为active或存在未知结算 | 409，不触发外部撤销 |
| KEY-04-T03 | 上游撤销结果未知 | 停用仍生效，保持待核查，不显示已撤销 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# MOD-01 · 登记模型草稿

**需求来源**：R3 Batch01 O11-F01；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
在供应商下建立可追溯的模型草稿，区别平台公开展示名和供应商实际模型标识。此操作不会出现在学生模型市场。

## 2 页面与交互（布局、反馈、状态）
供应商详情「模型」标签点击「新增模型」，表单含平台模型键、公开名称、供应商精确模型ID、版本标签、声明上下文窗口。右侧提示能力尚未实测、价格未审核。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
ModelCreateDrawer props {providerId,version}；emit created(modelId)；模型键格式、窗口正整数验证；重复标识展示已存在对象，不默默覆盖。模型列表显示声明能力与已验证能力两列。

## 4 后端服务与事务
Core事务复用R2 model_catalog：写DRAFT与空已验证capabilities；provider_model_bindings记录provider_id、upstream_model_id、display_name、upstream_revision、declared_context_window。供应商provider_key限40字符以兼容既有catalog.provider；全局model_key唯一。旧/admin/models直接更新路由须阻止绕过审批和发布门。
服务入口：`ModelRegistrationService`；权限：`owner.model.create`。

## 5 接口与数据实体
`POST /owner/providers/{provider_id}/models`，请求schema `CreateModel`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `model_catalog;provider_model_bindings`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
一个model_id绑定一个供应商；同(provider_id,upstream_model_id,upstream_revision)唯一；模型标识不可变，升级新建版本而非覆盖历史请求。DRAFT不得成为学生可选模型。

## 7 AI、算法与费用
登记模型不发外部请求，0学生YC；AI管理助手可提出草稿但无执行权限。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| MOD-01-T01 | 新模型有效 | 201，catalog与binding同事务提交且状态DRAFT |
| MOD-01-T02 | catalog重复或binding重复 | 409，事务回滚无孤儿行 |
| MOD-01-T03 | 调用学生 /models | 不返回DRAFT；直接指定该ID同样拒绝 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# MOD-02 · 模型能力探测

**需求来源**：R3 Batch01 O11-F02；R2 P09/P12/P25/P26/P32相关约束。以下详细设计为本轮新增候选实施决策，不代表已实现。

## 1 产品目标与边界
逐项验证模型是否支持基础文本、流式输出、结构化输出、工具调用和图片理解。未测能力保持UNKNOWN；此操作不代替准确率评测、价格验证或商业上架。

## 2 页面与交互（布局、反馈、状态）
模型详情能力矩阵行显示声明值、实测PASS/FAIL/UNKNOWN、探测时间、测试集版本、费用。选中要测试的能力，预览最大平台预算，启动后按项显示结果；没有全部通过标识，除非所有选中项实测通过。
视觉继承R3 OwnerShell：主内容最大可用宽度、自适应表格、蓝色主操作、危险动作红色且配文字，14px正文/12px辅助、48px表格行；窄屏抽屉全屏，表格允许横向滚动，明确焦点返回。加载、空、失败、权限不足、版本冲突均展示实际状态。

## 3 前端组件与状态
ModelProbePanel props {modelId,version,capabilities,platformBudgetId}；emit started(probeId)；CapabilityMatrix 仅展示记录的证据。流式中断、JSON不合法、错误工具参数分别显示失败；对不支持的输入类型允许NOT_SUPPORTED。

## 4 后端服务与事务
Core验证供应商授权覆盖测试、候选或active凭据PASS、预算上限、模型草稿绑定；Python逐项用固定合成测试：text检查最小输出；stream检查事件顺序和完成标记；json解析schema；tool返回结构化调用但不执行业务工具；vision使用授权测试图。每项独立计量，超预算立即停止后续探测。记录测试集hash、adapter版本、实际模型标识和凭据版本。
服务入口：`ModelCapabilityProbeService`；权限：`owner.model.probe`。

## 5 接口与数据实体
`POST /owner/models/{model_id}/probes`，请求schema `ModelProbeRequest`（见 contracts/openapi.yaml）。数据所有权 Core；涉及 `provider_probe_runs`；AI运行记录见跨服务契约。字段及索引见SQL，不另建重复权威账本。

## 6 业务规则与状态约束
能力证据必须与当前模型版本、adapter、endpoint、测试集一致；结果分PASS/FAIL/UNKNOWN/NOT_SUPPORTED，不能把供应商宣传内容标为PASS。模型状态仍DRAFT，发布门下一批实施。

## 7 AI、算法与费用
真实探测仅使用平台预算，学生YC不变；工具探测无业务副作用。

## 8 权限、故障与恢复

## 共用契约（此功能强制引用）
- 读权限与对象环境校验先于数据访问；所有写入口从认证主体推导操作者，禁止请求体指定actor。生产部署与测试部署使用不同数据库、Vault身份及供应商账户；同一实例不混用环境。
- POST携带 Idempotency-Key（16–128字符）；变更请求使用 expected_version。相同key+相同规范化请求哈希返回原结果；异体返回409。已审批的payload、target、环境、版本、期限与hash绑定，申请者不得自审。
- 申请型返回202及change_id，非执行成功；执行型探测返回202及probe_id。读接口明确显示UNKNOWN/STALE，不把缺失值当0。
- 设计采用 R2/R3既有 approval/outbox/idempotency/audit；内部服务鉴权、任务租约、fencing、限流和安全日志不得省略。模型不得执行这些管理工具。


## 9 可执行验收场景
| 测试ID | Given/When | Then |
|---|---|---|
| MOD-02-T01 | 五种能力在mock供应商均正常 | 每项有独立证据；模型仍DRAFT |
| MOD-02-T02 | 工具参数不符合schema或流式缺结束 | 对应项FAIL/UNKNOWN，不产生真实工具执行 |
| MOD-02-T03 | 预算不足或模型版本已变化 | 拒绝新探测或中止剩余项；旧记录保留但不当当前证据 |

验收证据：实际HTTP响应、测试数据库断言、脱敏审计、mock provider调用次数及账本差异。当前L1候选，所有上述业务测试均未执行。


---

# 本批交付质量检查

- 8份独立功能规格、13项API操作（8写+5读）、7张Core新增候选表、2张AI新增候选表、24条业务验收场景（全部NOT_RUN）。
- 已完成：YAML解析；19个Schema元校验、引用解析、operationId唯一性；29个真实运行的JSON Schema输入检查（合法样例、额外secret字段、必填缺失和边界）；SQL表名冲突及外键目标存在静态检查；功能→API→验收关联核对。
- 未完成：完整OpenAPI规范验证、MySQL实际执行及外键索引/事务/并发验证、真实业务代码、Vault/供应商探测、平台预算及审批的真实集成、前端高保真和浏览器交互验收。24条业务验收场景未执行。接口使用的部分依赖服务契约尚待O02/O12及运维专题补齐；真实部署必须阻塞在这些依赖上。没有修改GitHub仓库。
- HTML是可搜索的彩色文档手册，不是后台业务原型；检查JavaScript语法及导航ID，未运行浏览器。原始R2/R3包只读取并计算哈希，没有覆盖。本包作为小批增量使用，不重复内嵌原包。
