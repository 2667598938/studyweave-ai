# StudyWeave AI Gateway R3 — 渠道池、协议边界与独立 API 预留

2026-12-04 | 研究候选，未冻结、未入库，不构成实施或上线许可。

远端本轮复核：C4 `9320c34203eeb70f703e6b64acd128b457ccf66e`；main `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`；旧名开发分支 `development/muse-continuous-20261204` `48ed28b9c1d64e65b892addfbd039b532a81e593`。未获得 WorkBuddy 本地工作树或领取记录。继承 R1 MD01–20、R2 G01–32 候选及 AI-02、OWNER-11/12/15/18、02B/C/F、D14/D15、S7、C4 的原权限与实施门禁。R2 未入库，本轮不假称其已批准。以下只深化原有合同，不增加第二任务池或账本。

## 1. 源码证据与适用限制

检查范围为公开 main 源码片段、官方文档及许可文件，非完整安全审计；未锁定上游 commit，未执行代码、安装依赖或真实 API。678API 私有后台源码未知，不能据此推断其内核。

| 来源 | 可核查结构 | 研时设计取舍 |
|---|---|---|
| New API model/channel.go | Channel 含渠道配置、密钥、状态、权重；GetNextEnabledKey 按多 Key 状态选择 | 采用渠道和凭据绑定分离；只保留 Vault 引用，不复制其存储结构。未知凭据状态不得默认启用 |
| New API service/channel_select.go | SelectChannelForRequest 支持约束、固定渠道、亲和性、组模型资格 | 固定渠道和缓存亲和不能绕过 Core 全部硬门 |
| New API controller/channel_upstream_update.go | 模型发现由适配器构造请求及解析模型 ID | 发现接口按协议/版本登记，认证与端点仅由受控执行域注入；完整快照才可检测缺失 |
| New API relay/channel/adapter.go | Adaptor 将请求构造、认证和协议转换组织为接口 | 纯转换与网络发送拆分，禁止适配器隐式外呼 |
| LiteLLM router.py、router_utils/cooldown_handlers.py | 模型组部署选择；区分调用者凭据及请求错误与部署故障 | 分级故障归因，拒绝把单用户错误升级为全站停用 |
| LiteLLM reliability 文档 | 跨模型回退有访问及预算检查；某些配置在全冷却时仍选候选 | 研时所有候选不合格则拒绝，不允许降级绕硬门 |
| OpenRouter provider routing | 模型选择、供应商选择独立；支持限定供应商和数据策略 | 复用独立路由层，不默许跨接收方数据发送 |

## 2. 资源关系与渠道池

逻辑模型（面向学生显示）→ 多个已批准 deployment → 渠道 profile → 凭据 binding → 上游账户/计费池。供应商法律实体、平台接收方、上游转发链、模型厂商品牌、采购账户不互相替代。一个渠道可承载多个模型；一个模型可在多个渠道映射。渠道共享凭据时，映射关系不是秘密副本；凭据轮换推进版本、资格 epoch 并保留历史。R2 的 Deployment/Channel 可在真实表对账后细分为 Channel + ModelDeploymentBinding，不另造发布权威。

候选实体细化（非迁移授权）：channel_id 固定，provider_ref, endpoint_profile_revision, adapter_revision, account_pool_ref, region_scope_ref, release_epoch；deployment_id 固定，channel_ref, model_ref, upstream_exact_id, revision_evidence_ref, capability_evidence_ref, tariff_ref；credential_binding_ref 固定，channel_ref, credential_version, entitlement_scope, limit_scope_ref, status。多 Key 可用于隔离环境、合法租户、用途及轮换，不得为规避供应商账号或项目限额而轮转。未知共享限额关系先按共享池保守治理；不把多个 Key 的余额相加。凭据选择仅在实际资格、已批准发送目标、配额与预算均成立的集合内发生。

## 3. 供应商模板与发现接口

| 模板 | 官方接口依据 | 首期适配边界 |
|---|---|---|
| OpenAI | GET /v1/models；Bearer；Chat Completions | 独立登记 Responses 与 Chat Completions，禁止认为完全等价 |
| DeepSeek | OpenAI 兼容 base https://api.deepseek.com；GET /models | 精确模型 ID 和输入输出/缓存口径按合同版本 |
| Anthropic | GET /v1/models；POST /v1/messages；认证头及 API 版本 | 消息块、分页、版本头、工具结果独立转换 |
| 678API | R1 已登记 OpenAI 兼容 base https://www.678api.com/v1 | 仅候选模板；账号资格、价格、地区限制未实测；不得绕过既有地区与商用许可门 |
| Gemini、智谱、百炼、自部署 | 后续逐一补齐原生/兼容协议与版本 | 不预填未经本轮核实的请求模板；仅受控候选 |

Owner 接入向导：选择模板→登记 endpoint profile 草稿→独立安全评审→专用密钥入口绑定→已批准合成测试→模型发现快照→候选批量导入→能力与价格核验→独立审批→灰度→正式发布。兼容地址必须经过精确 URL 规范化：禁止凭据嵌入 URL、任意 query/header 模板、未注册重定向和出口；Base URL 与相对接口路径拼接不得重复 /v1 或越过已批准路径前缀。秘密不进入 UI 普通字段、业务数据库、prompt 或原始日志。页面仅显示不透明别名和验证状态。

发现分页必须限制页数、大小、游标循环及时间预算；每一页绑定同一 provider/channel/credential scope/adapter revision；不完整则标 PARTIAL 或 FAILED，不做缺失推断；空列表需证明完整性与权限未变，异常空不批量停用。候选模型精确 ID 不按展示名称合并。

## 4. 适配器合同（候选）

纯函数职责：validate_capabilities、compile_payload、normalize_event、normalize_usage、classify_error。网络执行单一职责：批准的 endpoint profile、密钥 lease、payload hash、permit、截止时间与预算。适配器不自行获取其他密钥、不自行重试、不执行工具、不自行发起辅助请求。SDK 默认重试、重定向、遥测及自动回退必须显式控制和验证；不能关闭则不纳入受控执行路径。

CanonicalRequest 至少包括 execution/attempt ID、logical model、deployment revision、messages/typed parts、required capabilities、tools schema、output bound、deadline、permit reference；不得把原始任意参数透传。工具调用参数经完整结构及权限检查后才进入 Core；流式片段不能触发写操作。NormalizedEvent 区分 START、TEXT_DELTA、TOOL_DELTA、TOOL_END、USAGE、FINISH、ERROR；流结束与结算证据独立。未返回 usage 标 UNKNOWN；流式断线可重放本地已存事件，不等于重新请求上游。加密推理/提供商专用会话状态若绑定原部署，不允许盲迁移至其他供应商。非保真参数映射拒绝，不伪造推理或工具能力。

## 5. 故障归因与选路矩阵

| 现象 | 归因候选 | 动作 |
|---|---|---|
| 本地参数校验失败 | 请求 | 不发出，不扣模型采购费，不熔断渠道 |
| 上游 401/403 | 凭据/资格，或请求范围 | 拒绝新请求并查证；不可自动换 Key 掩盖授权失败 |
| 429 | 项目/账户/部署限额或未知 | 对实际限额范围退避；未知发送状态保持 hold |
| 5xx/连接中断 | 部署故障或结果未知 | 只有明确未接受且不可再执行等原合同条件满足才替代 |
| 内容安全拒绝 | 请求/供应商政策 | 不通过换厂商规避安全策略 |
| 全部线路冷却 | 无合格线路 | 明确失败，提供非 AI 学习替代；不得 fail-open |
| 用量或费用未知 | 对账轴 | 不当作零、不自动重发、按原 permit 查询或人工核查 |

Core 先硬过滤，后排序。排序沿 OWNER-12 已有固定归一权重；渠道优先级、权重及亲和性仅建议作为等分候选的可选分流规则，避免与既有稳定同分排序冲突。新随机分流需另行批准、记录策略版本及可复现选择证据；本轮不替换现有算法。跨模型/跨接收方替代需原授权、安全终态、当前预算和质量资格全部重验。不得将熔断恢复当作发布资格恢复。

## 6. 采购池、限流及 Owner 交互

采购账户池、Key 额度、用户权益、平台预算、RPM/TPM/并发分别建模；账户余额不可跨币种相加，不将上游赠额、订阅积分或用户 YC 冒充人民币。共享池按原预算权威原子预占。未知限额采用已批准保守上界或拒绝。每次尝试记录独立成本事实，但学生同一 execution 只能有一次账本终态。按 O11/O12/O15/O18/O21 权威展示渠道拓扑、模型映射、密钥健康、采购价格、限流、资格与事故；采用侧栏工作台、批量差异预览、成本模拟和逐层下钻，不能无权限一键全站上架。

## 7. 未来独立 API 服务（仅预留、不授权实施）

内部学习网关（G01–G05）是本期重点。对外开发者服务 G06–G08 新产品面，暂不纳入现有77项开发任务，另行立项及签核。未来可考虑租户→应用→平台签发 Key→限权 API 范围→统一鉴权与成本/额度权威→内部已批准网关。平台 Key 与上游密钥完全独立；高熵随机、只显示一次、服务端安全验证、可撤销、明确作用域、过期和最后使用时间；禁止将上游 Key 下发客户端。面向第三方的 `/v1/models` 仅返回该主体授权且已发布的模型，`/v1/chat/completions` 等兼容接口不得默认继承研时学习工具、私人资料或 Owner 权限；学生考试锁与身份边界仍依原产品规则，不能经平台其他入口旁路。对外定价、开发者钱包、企业租户、退款、税务、数据处理及转售授权均未决定；禁止新增第二钱包或绕现有商业准入。未来可以给其他自有应用复用网关，但先完成最小内部路径。

## 8. 开源复用取舍

New API 公共仓库为 AGPLv3，README 要求含 UI 的修改版本保留原项目可见链接；若选择复用需审查具体版本及网络服务源码义务，不能简单认定不能商用。LiteLLM LICENSE 区分 MIT 部分与 enterprise 子目录的单独许可；需对拟使用文件及传递依赖逐一核对。LiteLLM 公开安全公告说明网关暴露面有实际风险，不能将文档功能当安全证明。暂选自研业务控制层和最薄适配器为候选，优先研究 SDK 而非直接引入完整 Proxy。引入任何依赖之前锁版本/commit、核验许可、SBOM、漏洞及制品、禁遥测和隐式重试、受控出口、回滚及维护归属；本轮未实际完成这些准入验证。

## 9. 细化验收候选及与 R1/R2 映射

所有均为 NOT_RUN；这些是已有验收的细化用例，不直接相加宣称新增验收数量。待统一索引去重、实现和独立验收。

| ID | 判据 | 对应 |
|---|---|---|
| R3-01 | 一渠道多模型、一模型多渠道，映射变更不覆盖历史 | G01/G05 |
| R3-02 | 共享采购池两个 Key 不重复统计或规避限流 | G03/G13 |
| R3-03 | 未知凭据状态不默认启用 | MD02/MD08 |
| R3-04 | Base URL 路径拼接精确，认证信息不进入 URL | G07/MD09 |
| R3-05 | 分页循环、跨 scope 游标或超限返回不完整快照 | MD05/MD07 |
| R3-06 | 适配器纯转换阶段网络 spy=0 | G32 |
| R3-07 | SDK 不得隐式重试、转移部署或遥测 | G17/G32 |
| R3-08 | 必需参数缺失不静默降级 | G06 |
| R3-09 | 工具流片段不触发业务执行 | G08/G09 |
| R3-10 | 流结束而 usage 缺失进入 UNKNOWN | G17/G24 |
| R3-11 | 绑定部署会话状态不能无许可迁移 | G12/G16 |
| R3-12 | 请求错误不触发全局渠道熔断 | G25/G28 |
| R3-13 | 401 不通过轮转 Key 绕授权 | MD11 |
| R3-14 | 全冷却、全不合格时 fail closed | G10/G28 |
| R3-15 | 安全拒绝不以换厂商方式规避 | G10/G16 |
| R3-16 | 强制限定接收方优先于任何渠道权重 | G10/G16 |
| R3-17 | 对外 API 默认未注册、未发布、无学生/Owner 权限 | G32；未来扩展预留 |
| R3-18 | 未完成许可与依赖审查不允许生产复用 | G31 |

## 10. 来源（访问日期 2026-12-04）

- https://github.com/QuantumNous/new-api/blob/main/model/channel.go
- https://github.com/QuantumNous/new-api/blob/main/service/channel_select.go
- https://github.com/QuantumNous/new-api/blob/main/controller/channel_upstream_update.go
- https://github.com/QuantumNous/new-api/blob/main/relay/channel/adapter.go
- https://github.com/QuantumNous/new-api/blob/main/README.md
- https://github.com/QuantumNous/new-api/blob/main/LICENSE
- https://github.com/BerriAI/litellm/blob/main/litellm/router.py
- https://github.com/BerriAI/litellm/blob/main/litellm/router_utils/cooldown_handlers.py
- https://github.com/BerriAI/litellm/blob/main/LICENSE
- https://github.com/BerriAI/litellm/security/advisories
- https://docs.litellm.ai/docs/router/learn/reliability
- https://docs.litellm.ai/docs/router/learn/deployments_and_model_groups
- https://openrouter.ai/blog/insights/model-routing/
- https://developers.openai.com/api/reference/resources/models/methods/list
- https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
- https://api-docs.deepseek.com/api/list-models/
- https://api-docs.deepseek.com/en/
- https://platform.claude.com/docs/en/api/overview
- https://platform.claude.com/docs/en/api/messages/create

下一步：R4 按锁定版本的官方协议梳理请求/响应/SSE、工具调用和计量归一，制作可执行的合成参考判据，并同真实仓库实现逐项对照。R2、R3 未获单独推送授权，不写 GitHub；保留原有开发主线和所有门禁。
