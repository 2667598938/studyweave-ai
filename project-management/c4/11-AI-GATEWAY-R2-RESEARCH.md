# StudyWeave AI Gateway R2：企业级渠道与运行治理增补研究

日期：2026-12-04｜状态：研究候选，待签核入库；非实施授权

依据已核实的 C4 提交 `9320c34203eeb70f703e6b64acd128b457ccf66e`，及其 `project-management/c4/10-AI-MODEL-DISCOVERY-ADDENDUM.md`、`04-HANDOFF.md`。本轮未重新核实最新 HEAD 或 WorkBuddy 本地工作树。保留 AI-02、OWNER-11/12/15/18、02B/C/F、D14/D15、S7、考试锁、隐私外发授权与原任务依赖。仅研究，不修改业务代码、远端分支或原任务池。以下字段、接口及默认值为建议合同，不是已批准迁移。所有真实外呼、生产发布及代码复用仍按原授权门禁执行。

## 1. 对标证据与差异

| ID | 参考 | 已核实的公开设计 | 研时处理 |
|---|---|---|---|
| S01 | 678API 模型与价格 | 计费受模型、缓存、工具和分组影响 | 采购费率独立，账户实际报价未验证 |
| S02 | 678API 线路与日志 | 分组区分服务，控制台显示余额/用量 | 渠道分离；不假设余额/日志开放 API |
| S03 | 678API 服务条款 | 不面向中国大陆地区用户 | 大陆学生生产路径不准入；独立核实合同资格 |
| S04 | New API 渠道管理 | 上游同步、映射、分组、自动新增 | 自动发现仅候选，不直接参加路由 |
| S05 | New API 倍率 | 模型和分组计费因子 | 不照搬其内部额度或浮点账本；统一 YC 权威 |
| S06 | LiteLLM model groups | 同一模型组下多个 deployment | 分离逻辑模型和物理线路；固定身份 |
| S07 | LiteLLM 选择与回退 | 候选过滤、冷却、预算及访问校验 | 每次替代重验所有原有硬门；UNKNOWN 禁止盲重发 |
| S08 | OpenRouter 路由 | 模型与供应商两层选择、数据策略 | 不静默替换接收方或模型 |
| S09 | 百炼模型列表 | 模型元数据、价格、上下文 | 元数据带来源和有效期，非质量证明 |
| S10 | OpenAI/Anthropic 缓存 | 独立缓存读写用量及计价 | 按供应商版本归一，防重复计费 |
| S11 | LiteLLM 安全/授权 | 社区和企业特性区别、公开安全公告 | 版本/许可证/漏洞门禁后才考虑复用 |

678API 的公开政策不足以证明下游商用授权、完整处理链或真实模型身份；不将用户购买额度当成本证据。不推断其使用 New API 内核。研究仅基于公开文档，不是源码级审计、独立法律意见或安全认证。

## 2. R2 领域结构：不增加第二权威

以下是既有模型/发布/配置权威下的逻辑实体；先映射现有表及迁移，禁止并行新建目录或账本。

| 逻辑实体 | 建议关键字段 | 权威/约束 |
|---|---|---|
| Provider | provider_id, legal_entity_ref, env, qualification_revision | O11；真实运营实体与品牌分离 |
| EndpointProfile | profile_id, provider_ref, revision, approved_origin, path_policy, region_policy, egress_ref | O11；固定受审目标、禁止任意地址 |
| CredentialBinding | credential_ref, vault_alias_ref, version, scope_ref, status | O11；不透明引用，秘密仅专用执行身份 |
| LogicalModel | model_id, display_name, family, task_tags | AI-02；品牌不等真实版本 |
| Deployment/Channel | deployment_id, model_id, endpoint_profile_revision, upstream_model_id, upstream_revision, credential_scope_ref, upstream_group, capability_evidence_ref | O11；精确 ID，环境隔离，group 可能未知 |
| AdapterRevision | adapter_ref, protocol, request_schema_ref, feature_matrix_ref, usage_normalizer_ref | 原适配层；不可变版本 |
| DiscoverySnapshot | snapshot_id, scope_ref, observed_at, completeness, seq, digest | R1 发现证据；不是发布权威 |
| ChannelHealth | deployment_ref, window, status, sample_count, evidence_time | O21；与发布及资格独立 |
| TariffVersion | deployment_ref, currency, dimensions, scale, effective_interval, evidence_ref | O12；价格未知不得默认为零 |
| BudgetScope | env, subject_ref, project_ref, provider_ref, dimension, period, cap | O12/O18；复用唯一预占与账本 |
| RoutingPolicyVersion | task_class, eligibility_ref, ranking_ref, fallback_ref, version | O12；规则不可扩授权 |
| AttemptEvidence | execution_id, attempt_id, permit_ref, provider_request_id, release_epoch, usage_ref, cost_fact_ref, outcome | 原运行域；不能另建用户账本 |

唯一性候选：deployment_id 固定；同一 upstream_model_id 不跨供应商/端点/分组自动合并；映射变更版本化，历史执行不重新解释。账户级余额池和 Key 级限制分离，多个 Key 共用钱包时不得重复求和。

## 3. 渠道管理与模型映射

一个逻辑模型可有多条实际部署线路，例如示意 GLM 模型→智谱直供、获准聚合供应商 A、获准自托管实例。示意不是现实可用性证明。同名、不同量化版本、不同上下文或不同工具能力不能自动认作等价。渠道详情显示上游真实 ID、凭据分组范围、区域、数据处理链、成本价版本、限流、健康、能力、有效期和发布资格。

新增候选线路、人工覆盖别名、启用与停用、历史回读全部审计。新渠道默认 DRAFT，原有模型已发布也不代表新渠道可用。批量更新仅草稿；逐条校验及影响预览，正式发布遵循原独审与灰度。渠道异常阻新，不删历史。旧凭据排空和恢复沿 OWNER-11，不静默替换在途调用。

## 4. 协议适配合同

候选接口（逻辑能力，不是新 HTTP 权威）：discover_models、fetch_metadata、validate_parameters、prepare_request、invoke_stream、normalize_usage、classify_failure、read_balance_if_supported、reconcile_attempt_if_supported。各能力登记 SUPPORTED / NOT_SUPPORTED / UNKNOWN；有正式测试许可才外呼。默认仅 OpenAI-compatible Chat Completions / models 的最小模拟适配；Responses、Anthropic Messages、Gemini 原生、OCR/embedding/音频按独立资格后续扩展。

参数矩阵：temperature、top_p、max_output_tokens、reasoning、tools、tool_choice、parallel_tool_calls、response_schema、image/audio、stream 等区分支持、条件支持、不支持、未知。不可静默丢弃任务强制参数；无法保真转换即拒绝或重报价。禁止原始任意 JSON/header 覆盖 Authorization、Host、endpoint 或工具权限。流式转换保持 chunk 序号、tool call ID、finish reason、错误和最终 usage，未知用量进入对账。模型只产生工具建议，Core 才可授权并执行业务动作。不能伪造思考内容或声称拥有不可见内部推理。

## 5. 双层路由、限流及回退

路径：任务分类→本地确定性能力检查→模型资格过滤→部署线路资格过滤→同级评分→报价和根预算预占→独立 permit→发送前原权威重验→真实执行。逻辑模型选择与部署选择分开。评分复用 OWNER-12 已有整数权重，不另设生产权重。会话粘性/缓存亲和性仅在合格候选内作偏好，不能扩大许可。用户锁定模型、LOCAL_ONLY、考试锁、外发授权及会员资格优先。

限流维度：请求 RPM、输入 TPM、输出 TPM、并发、成本及时间；按 provider/deployment/key_scope/subject/project/environment 采用原权威原子预占；缓存/推理 token 是否纳入按供应商合同，未知采用保守上限或不调用。限流不是预算，Redis 计数不成为账本；故障不可绕过硬门。队列候选有截止时间及取消，出队重验，不无限积压。状态轴分别管理 release、health、credential、budget、attempt；熔断不得自动改发布资格。

回退：仅原义务已证未执行、不可再执行或已达允许替代的安全终态时才考虑新目标；重新验证全部适用预算、权益、数据接收方、用途、模型能力及报价。未经授权不换供应商；UNKNOWN 查原请求或人工对账，不重复发送。原 permit 不可复用到新 payload 或 deployment。

## 6. 计费、余额与成本预测

维度：uncached_input、cache_read、cache_write_by_ttl、output、reasoning（若未包含在输出）、各类工具/多模态独立单位。每一适配版本定义原始字段的互斥映射，不直接相加 total_token 与子项；已包含推理的 output 不再加 reasoning。所有费用以原合同整数/定点最小单位和公开计价单元结算，采购成本、平台资源、等效 YC、实扣 YC、活动减免和 Owner 工作个人扣 0 分开。上游订阅额度、赠送、实际人民币、充值折扣、钱包、Key 限额均不是同一维度。

合成示例（非供应商报价）：10,000 未缓存输入、20,000 缓存读、5,000 缓存写、2,000 输出；假定每百万分别 4、0.4、5、16 元，成本 0.105 元；若输出已含推理则不另加。不得用于生产定价。

余额视图：按 balance_pool_ref、单位/币种、来源、observed_at、freshness、可用/预占（若上游提供）展示。未开放余额 API 时仅允许 Owner 手动录入带时间及来源的快照，不抓取登录 Cookie、不调用猜测的隐藏接口、不将本地消耗减法冒充实时余额。余额陈旧/未知不满足硬预算；本地独立预算仍强制，不能等外部余额为零才熔断。预测按真实可比用量窗口，区分充值额度与采购成本，数据不足不预测。

## 7. 观测与运维

链路：execution_id→attempt_id→permit→upstream request ID→usage evidence→cost fact→用户账单/平台对账。指标：成功率（实际发送 attempt 为分母，另列预检拒绝）、TTFT p50/p95、端到端延迟、输出速率、缓存命中率（按适用输入）、429 分类、认证失败、UNKNOWN 未决数及年龄、费用差异、版本变化。样本量/窗口/单位/来源明确；无样本是未知非 0。日志默认无原始 prompt、私人笔记、密钥、认证头或未经授权的思考内容；原始证据受控脱敏和有限保留。告警按环境、线路、错误等级聚合，避免泄露秘密。生产配置版本、灰度受众、回滚限制、传播确认沿原配置权威。

## 8. Owner 工作区：操作流程而非大表单

复用 O11 供应商/渠道、O12 路由/成本、O15 评测、O18 额度、O21 事故等现有入口，聚合 AI Studio 视图而不另造写入权威。
- 总览：合格模型数、健康渠道、调用趋势、各币种实际已知成本、未决数、余额来源/时效。
- 接入向导：供应商草稿→受审端点→专用秘密入口绑定→发现快照→差异选择→能力/价格/资格预检→提交审批。
- 渠道详情：模型别名映射、限流、能力矩阵、版本时间轴、资格、健康与脱敏日志；支持多选草稿、比较差异。
- 路由工作室：任务路径、候选排除原因、报价模拟、回退许可、预算占用；仅合成数据演练，未授权真实调用禁用。
- 评测沙箱：固定原创或合法题集、基准版本、每能力独立测试、教学真值、失败例、人工审核；严禁使用真实私人数据作探测。
- 用户模型广场：仅本人合格模型，按任务、能力、成本、运行边界筛选；不展示采购秘密；模型选取不是外发授权。

## 9. 安全与依赖选型

继续自研 Core 控制层；适配层可评估 LiteLLM SDK 或其他成熟实现，但默认不引入其 Proxy 作为第二权限、预算、路由或账本权威。若采用独立代理，必须只能消费绑定完整 payload 的短时单次 permit、禁止代理自行扩大回退和重试、独立 egress、无旁路、统一真实计量；未证实能满足则不用。New API 更适合产品/渠道流程参考。其当前公开仓库有许可证及可见归属要求，需核定具体版本；LiteLLM 的社区/企业功能与授权不同，公开安全公告也证明成熟项目仍需安全审查。上线前固定 commit/tag、锁依赖、SBOM、许可证复核、漏洞扫描、制品校验、最小权限、隔离、回滚、维护责任和自建替代预案。此轮不复制代码、不安装依赖、不运行第三方脚本。参考设计不等于许可复用。

678API 生产面向中国大陆学生的路径不准入：其公开条款限制中国大陆地区；仅在适用区域及独立合法测试许可、合同、处理链、费用、质量、安全证据全部获准时才可使用对应环境。不能以服务器或代理位置绕过服务条款。保留多供应商模板，优先评估符合实际经营和学生地区的直供服务。

## 10. 实施切片与 C4 分工（候选，不改变原任务状态）

| 切片 | 原任务 | 重点 | 主责 |
|---|---|---|---|
| G1 | OWNER-11 | 渠道、端点、发现、凭据、绑定状态 | WorkBuddy；ChatGPT 规则/独审 |
| G2 | AI-02 | 逻辑模型、映射、可见性、模型广场 | ChatGPT；WorkBuddy UI/集成 |
| G3 | OWNER-12 | 适配合同、双层路由、限流、预算、回退 | ChatGPT；WorkBuddy 集成运行 |
| G4 | OWNER-12/18 | 用量归一、采购价、余额证据及对账 | ChatGPT；WorkBuddy 集成运行 |
| G5 | OWNER-15 | 能力、学科质量与模型漂移评测 | ChatGPT；WorkBuddy 运行交叉审计 |
| G6 | OWNER-11/12/21 | 工作区与监控投影，原事故权威 | 原 C4 责任者；共享文件单一写者 |

G1–G4 是已有合同工程细化，不新建任务池；G5/G6 随原依赖推进。模型批量推理和高级缓存优化排在最小路径可靠后。先核对最新远端、本地 HEAD、未提交文件、当前任务领取、DDL/API 权威及现有路径；禁止擅改已冻结合同、工作树或 main。真实业务实现仅按已有获准范围，增补另签核，不影响 AUTH-A0。

## 11. R2 新增验收候选（所有 NOT_RUN）

| ID | 判据 |
|---|---|
| G01 | 同一逻辑模型的两条渠道独立版本、健康与费用 |
| G02 | 同名不同版本/模型不自动合并 |
| G03 | 同供应商多个 Key 共用余额池不重复求和 |
| G04 | 新线路未审核，已发布模型也不可走该线路 |
| G05 | 变更映射不改历史执行模型和账单 |
| G06 | 不支持的强制参数拒绝，非强制调整须显式记录 |
| G07 | 任意 header/URL 覆盖不能改变固定出口及认证 |
| G08 | 流式 tool call ID、chunk 顺序及结束原因可核 |
| G09 | 模型工具建议不能越过 Core 业务许可 |
| G10 | 双层候选过滤遵守权限、考试及地区资格 |
| G11 | LOCAL_ONLY 下包括外部辅助服务均零外呼 |
| G12 | 缓存亲和性不能覆盖资格失效 |
| G13 | 限流并发竞争不超过已声明硬上界 |
| G14 | 排队后撤权或截止时间到达拒绝发送 |
| G15 | 预算不足即使上游余额充足也拒绝 |
| G16 | 替代线路重验所有预算、接收方及能力 |
| G17 | UNKNOWN 维持 hold、不盲重发 |
| G18 | 推理已含在输出时不重复计费 |
| G19 | 缓存读写及不同 TTL 独立归一 |
| G20 | 币种、订阅额度、YC 不直接相加 |
| G21 | 上游余额未知时显示未知而非实时伪值 |
| G22 | 手工余额快照显示时间来源，不能授予调用资格 |
| G23 | Owner 工作个人扣0、采购真实成本保留 |
| G24 | 同一 execution 仅一次用户终态结算 |
| G25 | 监控分母正确，预检拒绝与实际发送分列 |
| G26 | 无样本不展示虚假0延迟/100%成功 |
| G27 | 脱敏日志无秘密、私人正文与认证头 |
| G28 | 发布、熔断、恢复状态不能互相冒充 |
| G29 | 回滚不能恢复已撤销资格或密钥 |
| G30 | 678API 地区/商业资格未满足不得进入生产候选 |
| G31 | 未批准依赖/许可证/漏洞证据阻止复用发布 |
| G32 | 任意外部代理不得旁路 Core permit 或自行扩大回退 |

共32项新增验收候选；须与 R1 MD01–20 和原验收矩阵去重并做逐条映射，尚未正式冻结数量或执行测试。当前无需 WorkBuddy 暂停或重写正在进行的代码。

## 12. 来源登记（公开资料；访问日期 2026-12-04）

- https://doc.678api.com/guide/models.html
- https://doc.678api.com/account/groups.html
- https://doc.678api.com/account/usage.html
- https://doc.678api.com/account/billing.html
- https://doc.678api.com/legal/terms.html
- https://doc.678api.com/legal/privacy.html
- https://docs.newapi.pro/zh/docs/guide/feature-guide/admin/channel
- https://docs.newapi.pro/zh/docs/guide/console/settings/rate-settings
- https://github.com/QuantumNous/new-api/
- https://docs.litellm.ai/docs/router/learn/deployments_and_model_groups
- https://docs.litellm.ai/docs/router/learn/selection
- https://docs.litellm.ai/docs/router/learn/reliability
- https://docs.litellm.ai/docs/proxy/per_model_budgets
- https://docs.litellm.ai/docs/enterprise
- https://github.com/BerriAI/litellm/security/advisories/GHSA-w4c7-34wj-hqm8
- https://openrouter.ai/blog/insights/model-routing/
- https://learn.openrouter.ai/courses/control-routing/provider-selection
- https://openrouter.ai/docs/api/api-reference/models/get-models
- https://help.aliyun.com/zh/model-studio/list-models
- https://developers.openai.com/api/docs/guides/rate-limits
- https://developers.openai.com/api/docs/guides/prompt-caching
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching

后续研究：固定开源版本、源码/许可证/安全证据审查；现有代码与字段级对账；适配器契约样例和合成计量、并发、错误注入判据；统一索引与交接增补另行授权。当前仅本地研究文件，不代表入库、开发、交接确认或发布。
