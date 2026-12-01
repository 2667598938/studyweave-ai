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
