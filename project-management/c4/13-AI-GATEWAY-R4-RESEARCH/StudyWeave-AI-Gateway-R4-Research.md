# StudyWeave AI Gateway R4 — 多协议转换、流式运行与精确计量

2026-12-04｜研究候选，未冻结，未获 R4 入库授权。不是生产实现或真实供应商验收。

## 0. 基线与边界

已核实 C4 HEAD `58a3838812474c8fc03c2670e372ea3d7f651404`，main `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`。R2/R3 原件已无损归档；R1 MD01–20、R2 G01–32、R3-01–18 与原任务池继续适用。阅读 `specs/02C/features/USG-01.md`、`STL-01.md`、`specs/02D/features/STR-01.md`、`project-management/preparation/P13-04-LEDGER-METERING-CONTRACT.md`。C4 树路径搜索未发现可证实的完整 AI 网关实现，不据此推断 WorkBuddy 本地情况。保留 OWNER-11/12/15/18、AI-02/03/04、D14/D15、02B/C/D/F、S7、考试锁、隐私及原任务领取门禁。仅研究；不改业务代码、不真实外呼、不接密钥、不装依赖、不改 main、不扩大 144 动作集合。以下新增接口/字段是既有权威的逻辑视图，不自动授权数据库迁移或新 HTTP API。

## 1. 协议配置与版本化

AdapterProfile 由 `(provider, endpoint_profile_revision, dialect, adapter_revision, normalizer_revision, tariff_revision, qualified_deployment)` 固定。相同 OpenAI Compatible URL 不足以证明响应结构、用量口径、缓存政策、隐式服务端工具、数据处理链、真实模型版本相同。版本化 capability matrix 分 SUPPORTED / UNSUPPORTED / UNKNOWN；必需能力不支持或未知就拒绝该候选。已批准 profile 绑定协议版本、认证、固定路径、区域、请求 schema、响应 schema、限制、错误分类、用量定义、发票对账来源、独立测试证据和批准有效期。文档只提供接口候选，不能替代账户和部署实测。SDK/协议版本尚未锁定，正式集成前保存可复现的文档版本/样例 hash 和依赖 lockfile。

| 方言 | 请求语义 | 流式终点及关键差异 | 使用条件 |
|---|---|---|---|
| OpenAI Chat Completions | messages、tools、tool_choice、输出上限；受审 Bearer | choices/index、delta、tool_calls/index、finish_reason；include_usage 请求最终用量块，断线可能缺失 | 最小文本/函数工具优先，按具体部署确认字段及模型参数 |
| OpenAI Responses | input/items、instructions、tools、max_output_tokens | response.output_item.*、内容增量、function_call_arguments.*、response.completed/failed/incomplete；保留 item_id/call_id 与 sequence | 独立适配器，不把 Chat request/response 直接改字段名；默认不启用状态化存储和服务器工具 |
| Anthropic Messages | messages + 独立 system、max_tokens、tools/input_schema、受审 API 版本头 | message_start、content_block_*、message_delta、message_stop；工具 JSON 片段和思考签名；message_delta usage 累计 | 缓存写 TTL、读及非缓存输入独立；默认拒绝自动服务端模型回退，须证实可禁用或严格约束 |
| Gemini GenerateContent | contents/parts、systemInstruction、generationConfig、functionDeclarations | streamGenerateContent 的候选及 parts；finishReason、usageMetadata；独立 thoughtSignature 等原生状态 | 仅登记 GenerateContent；Interactions/Live 属独立方言，另审。默认单候选；禁止静默启用 grounding 或 code execution |
| DeepSeek Chat | OpenAI 类消息及工具；thinking 语义独立 | tool call 片段和 reasoning_content；部分模型工具续接需保留原思考数据 | 按具体模型/协议版本锁定；不把推理文本等同用户可见答案 |
| 678API / 其他聚合商 | 已登记兼容 profile；模型 ID、分组、账户资格独立 | 根据实际渠道实测验证；不能自动继承直供协议计量合同 | UNKNOWN 不收费上线；地区、商业资格、外发和采购费率仍按原硬门 |
| 智谱/百炼/其他 | 已有供应商候选 | 本轮未完成完整原生协议字段验证 | 不预先冻结推测字段；优先按真实文档和合成 fixture 补证 |

## 2. 统一请求合同与参数策略

CanonicalRequest（逻辑字段）：execution_id、attempt_id、subject_scope_ref、task/purpose、logical_model_id、deployment_revision、adapter_revision、typed_messages、required_capabilities、output_limit、tool_registry_version、allowed_tool_ids、response_schema_ref、privacy_grant_ref、quote_ref、budget_hold_ref、deadline、permit_ref。消息 part 类型：TEXT/IMAGE_REF/AUDIO_REF/FILE_REF/TOOL_PROPOSAL/TOOL_RESULT/OPAQUE_PROVIDER_STATE；引用必须先经原域授权与内容安全核验。内部 system/developer 指令权威不能由用户角色覆盖。工具定义只能由 Core 注册表选择；用户原始 JSON 不能注入任意 endpoint、Authorization、Host、system role、provider tool、callback 或网络资源。拒绝重复 JSON 键、类型混淆、过大 schema、非法 Unicode、未审可远程抓取 URL。二进制素材按已批准接收方和数据范围转换。

参数对照需逐版本区分语义：temperature/top_p、output tokens 与思考预算、tool_choice/parallel tools、response_schema、停止词、seed、缓存模式、服务等级、图像/音频、流式及历史续接。必需参数不可静默删去、截断或更换；可选参数的合法缺省、实际生效值、是否忽略及影响须记录，涉及成本、接收方、质量或授权变化则重报。禁止把 max_tokens 当所有模型的总费用硬上限；按模型真实计量规则证明完整输入、推理、输出及附加工具上界。不能证明则不发。先编译并验证 payload，再绑定实际 bytes/hash、固定目标、credential revision 和许可；修改 payload 需重新授权。发送前重验 epoch、考试、数据授权、资格、价格、预算及截止时间。纯转换阶段无网络；SDK 隐式 retry/fallback/telemetry/redirect 须禁用或证明服从唯一发送门。

## 3. 流式状态与双边界

上游协议解析与用户侧 SSE 事件存储分开。SSE 按 UTF-8 增量解码（网络包不等于字符或事件）、支持多行 data、CRLF、注释和 heartbeat；限制帧、累计响应、工具参数、空闲及总时长。非 SSE 或错误 HTTP 不当成模型正文。未知事件按 profile 分可忽略扩展、保留证据、必须理解的终态/计量/工具；后者不认识即隔离，不能误判成功。限制 JSON 深度及大小，拒绝重复键或非法数值。

| 内部事件候选 | 内容与约束 |
|---|---|
| START | attempt/stream identity、真实 provider response id（若可得）、revision |
| TEXT_DELTA | part id、seq、文本；教学发布前执行既有可信内容验证 |
| TOOL_PROPOSAL_DELTA / COMPLETE | candidate/block/call identity、分段参数；只生成候选，不能触发业务动作 |
| OPAQUE_STATE_REF | 原厂签名/加密状态引用；非公开推理，不进入普通日志、用户端或跨供应商转换 |
| USAGE_SNAPSHOT | 上游用量，带累计/增量/最终语义、证据 hash、schema version；不直接扣费 |
| FINISH / ERROR | 真实结束原因、内容状态和传输状态；不承诺费用终结 |

用户侧继续复用 STR-01 的 `run_events`、`GET /ai/runs/{run_id}/events`、snapshot 和 cancel。事务分配单调 seq，持久化后广播；Last-Event-ID 重放仅读取已存授权事件，越过保留期按原快照机制处理；重连不重新发上游请求。慢消费者断流、节流、背压，不丢权威事件。撤权阻后续事件交付；考试相关未核验内容不直接流给用户。上游 FINISH、EOF、用户取消、业务完成、用量已核、账本终态分轴管理。收到内容却无最终 usage：保持 UNKNOWN 对账和相关 hold，禁止用字数估算扣费。收到最终可信 usage 但生成失败：按原公示质量/失败/免扣政策分别处理，真实采购成本不能伪造为0。

## 4. 工具调用保真及授权

工具调用需按 `(attempt_id, provider_call_id, candidate/block/index)` 收集完整参数；重放事件按稳定身份去重，冲突证据隔离。禁止拼接不同候选、不同 attempt 或不同厂商片段。结束后校验 JSON、注册 schema、参数约束、资源 ACL、用途、主体、考试、操作级审批、幂等 operation key 和预算；Core 返回权威业务回执，模型响应仅建议。多个并行工具分别验证，真正执行顺序按领域依赖决定；高危写入先预览并经真实审批。每次模型后续调用形成新的真实 attempt/公开计费单元及许可，继承原根预算，不重复扣业务结果。

Chat tool_call_id、Responses call_id、Anthropic tool_use.id、Gemini function call 及关联原生状态需按方言分别绑定并保持顺序。供应商要求的 opaque 状态仅在原授权和同部署上下文保留，按实际隐私与保留策略审批；不能把推理签名伪造或转交其他接收方。若原会话不可续接，停止并展示可恢复选择；只有安全终态和新许可成立才能新建请求。上游内建搜索、文件检索、代码执行、图像生成等属于额外处理/成本链，默认关闭；非研时本地确定性工具，不能绕原 AI 权限或采购预占。

## 5. 用量归一化：按受审 profile 分解

字段仅是当前公开文档证据。所有计量原始值保留必要摘要/hash，使用非负整数和类型校验；缺失、已证0、不可适用、未知分开。provider_usage 不是模型文本自报；绑定真实 request/attempt/permit、deployment/adapter、价格版本和证据完整性。不同计费维度不得凭猜测补值；精确整数及上限校验。下列仅限已明确包含/独立关系的受审场景，不能用于多模态或另计费工具的任意请求。

| profile | 归一化关系 | 禁止行为 |
|---|---|---|
| Chat text | P=prompt_tokens；C=cached_tokens 是 P 子集；仅确认无写缓存等复杂项时 U=P−C；O=completion_tokens（已含 reasoning 等内部生成） | 不加 O+reasoning；不默认缺字段为0；有写缓存/音频/图像/预测字段时先定义适用映射 |
| Responses text | I=input_tokens；cached input 为子集（按实际 schema）；O=output_tokens 含 reasoning 细项；仅在明确口径及费率时拆分 | 不能将 Chat 字段硬套；响应 status 不等价于结算证据 |
| Anthropic Messages | 总输入=普通 input_tokens+cache_read_input_tokens+cache_creation_input_tokens；cache_creation 按 TTL 拆分须和总写量一致；output_tokens 依合同计价 | 不从普通输入再减缓存；累计 message_delta 不逐帧相加；server-side fallback/附加工具未核证拒绝 |
| DeepSeek Chat text | prompt_tokens=hit+miss；按 hit/miss 价目；completion_tokens 按合同计价，reasoning 作为包含式细项时不重复计 | 不在 prompt total 上叠加 hit/miss，不通过输出 reasoning 文本推算成本 |
| Gemini GenerateContent text | promptTokenCount 含 cachedContentTokenCount；totalTokenCount = prompt+toolUsePromptTokenCount+thoughtsTokenCount+candidatesTokenCount；各计费单位依实际价目；thought 独立时不得遗漏 | 不将 total 再加 thought；工具额外费用、缓存存储时长及多模态价格须独立证据 |
| 聚合商 | 实际部署/分组/协议/采购账户的独立 normalizer 与费率证据 | 禁止按模型品牌自动继承直供价格和 token 映射；未获证据=UNKNOWN |

注意：若 reasoning 与其他输出同价，可直接以 output total 计费；若不同价，只有互斥分解可证后才分别计费。cache_write_tokens 等供应商新字段可能是输入子集或另收附加费；只有有明确采购合同才能建计费行。不得同时按总量与子集重复计费。若缓存写入包含基准输入费并另有附加费，须登记两种不同计价服务并防止重复同项；未知组合不启用。Anthropic 累计快照取可信最终值，增量事件仅对已明确语义者按序列去重求和。Gemini 多候选及服务端工具额外用量不能默认按单候选输出结算。不同 currency 与 image/audio/search/storage 等单位不直接相加。

## 6. 计价与结算精度

继承 P13-04：公开计费单元 `B=ceil(sum(q_i * micro_rate_i)/1000000)`，精确整数/有理数中间量，不分行先取整；按现有最终解释版本 `B=K+P+C_cap+W+Q+F+A`，未知分量不填0；工作主体 W=B 且 A=0，普通必要免费 B=N/A，B未知仍可能有最终免扣 A=0（独立授权及终态栅栏）。采购成本按原币/定点最小单位、适用价格版本、阶梯/单位/时段独立核算，不用学生 YC 折算替代采购事实。上游报价和零售费率分别冻结。所有金额/长整数用十进制字符串传输，防 JavaScript 安全整数溢出；Core 使用精确整数或定点数，DB 上限及差额必须验证。每个实际 attempt 成本保留，学生原 execution 只允许一个终态；重复证据同 hash 返回原结果，异 hash 进对账，禁止改历史或重复扣费。预算超出授权，真实采购成本如实入账且冻结新外呼，学生不超扣；取消不等于未执行，UNKNOWN 不盲释放，依原 hold 与永久免扣政策处理。

合成示例：OpenAI 类输入100、缓存读20、输出50（其中思考15），归一化计费行80/20/50，而不是100+20+50+15；Gemini 输入100含缓存20、候选输出35、thought15，归一80/20/35/15。两者实际用量可同为150但价格及质量不同。Anthropic 普通输入70、缓存读20、写5min 4、写1h 6、输出50，合计150。所有样例非厂商实际报价。两个精确计量行各0.4 YC，同一计费单元合计后向上取整为1，不能分别取整为2。

## 7. 对账状态及运维工作区

复用 USG-01 `billing_usage_evidence`、`billing_usage_lines`、`POST /internal/billing/usage-evidence`、O12 evidence inspector，以及 STL-01/新版 P13-04 原统一 handler，不创建第二账本/重复收费入口。AI 保存必要证据与 hash，Core 校验并决定结算。界面分列实际输入/输出/缓存/思考、采购原币、零售 YC、预占/实扣/释放/免扣、证据来源、映射版本及未决状态；未知明确显示“待对账”，不得按默认0呈现。Owner 可查询获准脱敏证据与映射差异，不能修改历史、代用户授权或读密钥/私人正文。原始证据保留、访问、脱敏、导出按已有隐私规范。上游账户余额仅在公开受审接口/人工证据存在时显示来源和时效。对 678API 按其分组采购证据核实输入、输出、缓存、工具、订阅池及赠额口径，禁止直接用公开参考价或用户购买300元额度当真实采购费率。

## 8. 验收候选映射（软件验收全部 NOT_RUN）

| ID | 具体判据 | 原合同映射 |
|---|---|---|
| R4-01 | Chat、Responses 方言及参数单独选择，跨方言误传拒绝 | G06/R3-08 |
| R4-02 | Anthropic system/tool/schema 保真，未知强制参数拒绝 | G06 |
| R4-03 | Gemini functionCall 与原生状态不丢失、不跨部署 | R3-11 |
| R4-04 | DeepSeek 工具续接保留获准原生状态 | R3-11 |
| R4-05 | URL、header、system、工具注册注入拒绝 | G07/G09 |
| R4-06 | SDK隐式外呼、重试、回退 spy=0 | R3-06/07 |
| R4-07 | payload变化使旧 permit 失效 | G16/G32 |
| R4-08 | UTF-8 中文/emoji 跨网络分片无乱码，多行SSE合法 | STR-01/G08 |
| R4-09 | 事件长度限制、重复JSON键、未知关键终态拒绝 | G08 |
| R4-10 | 同seq重放去重，缺口/冲突进入恢复或隔离 | STR-01-T01/02 |
| R4-11 | 多工具分片不串ID，不在结束前执行 | R3-09/G09 |
| R4-12 | 工具完整仍须Core权限和业务回执 | G09 |
| R4-13 | 断线仅重放已存事件，不重复模型调用 | STR-01-T02/G17 |
| R4-14 | FINISH/取消/EOF不自动终结账本，缺usage保持UNKNOWN | USG-01-T03/STL-01-T03 |
| R4-15 | Chat及Responses包含式推理不双计 | G18/USG-01-T01 |
| R4-16 | Anthropic缓存读写/TTL互斥，累计usage不求和 | G19/USG-01-T01 |
| R4-17 | DeepSeek hit+miss与prompt total校验 | USG-01-T04 |
| R4-18 | Gemini独立thought与tool计量，缓存子集不双计 | G18/G19 |
| R4-19 | 未验证聚合商费率或归一化拒绝发布 | MD13/G30 |
| R4-20 | 缺字段、负值、非整数、溢出及矛盾维度隔离 | USG-01-T04/P13-04 |
| R4-21 | 同公开计费单元精确求和后只取整一次 | P13-04 |
| R4-22 | 同hash回执重复不扣，冲突回执进入对账 | USG-01-T05/06/STL-01-T05 |
| R4-23 | Owner个人扣0且真实平台成本不为0；永久免扣迟到不再扣 | G23/P13-04 |
| R4-24 | 真实费用未知、取消竞态、上限与供应商账单差异守恒 | STL-01/P13-04 |

24项为候选细化判据，须与原验收注册表去重，不直接累加。实际应用验收0项通过，不代表实现失败。附 `reference_checks.py` 为独立离线研究算例（无真实网络、无依赖、无业务代码改动），`reference-results.json` 为实际执行的22项算例结果：22/22 PASS。覆盖5个受限文本计量 profile、矛盾/缺失输入、累计与精确取整；未覆盖生产完整 SSE 解析、权限/并发/真实签名/真实供应商账单、生产数据迁移、全部模型变体。其严格要求 fixture 显式提供可验证计量字段，不能作为实际供应商所有可选字段缺失时的通用行为。生产需按受审版本定义允许省略的字段、附加计费和溢出策略，再使用真实独立验收。不能把参考算例通过升格为软件验收通过。

## 9. C4责任与下一轮

保持 OWNER-11 WorkBuddy 主责、AI-02/OWNER-12/15/18 ChatGPT 主责（既有领取与文件所有权约束）；WorkBuddy 原获准任务继续，未提交文件未知。具体适配实现先映射原权威 schema/接口和真实代码，不写入未经领取的共享目录。本轮建议最小内部文本适配按受审供应商选择，后续 Responses、Anthropic、Gemini 原生与多模态按独立能力门推进；不新增公开 API 商业服务任务。R5：学科评测、模型退化、路由算法及合成决策参考；R6：AI Studio；R7：真实工程逐项对账。R4及附件未获推送授权，不写 GitHub。

## 10. 来源（访问 2026-12-04；在线文档未锁定版本）

- https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
- https://developers.openai.com/api/reference/resources/chat/subresources/completions/streaming-events
- https://developers.openai.com/api/reference/resources/responses/streaming-events
- https://developers.openai.com/api/docs/guides/token-counting
- https://developers.openai.com/api/docs/guides/prompt-caching
- https://platform.claude.com/docs/en/build-with-claude/streaming
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- https://aistudio.google.com/api-reference/generate-content
- https://aistudio.google.com/docs/thought-signatures
- https://api-docs.deepseek.com/api/create-chat-completion/
- https://api-docs.deepseek.com/guides/thinking_mode/
- https://api-docs.deepseek.com/guides/tool_calls/
- https://doc.678api.com/guide/models.html

独立研究交付，不是完整供应商协议一致性认证或生产安全验收。真实源码、SDK锁定、部署资格和成本合同仍待核实。
