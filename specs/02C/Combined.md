# Yanshi R3 02C：模型计价、预算、用量与成本
本批独立增量，继承 R2、R3 Batch01、02A、02B；保留原包。先阅读 contracts/INTEGRATION.md、API_NOTES.md，再读10项独立功能规格、OpenAPI、DDL及验收表。禁止实际生产上架、真实支付、直接执行生产SQL、用学生额度承担平台质检。所有费率及案例是演示，不是供应商真实价格或会员售价。采购报价须另行核验。完整会员/增购、微信支付、退款、独立审批、发票会计、平台后台调用许可、生产路由与教学质量仍依赖后续专项。

## 给开发AI的启动任务
1. 逐项读取实际基线文件与现有源码，核对R2账本、02A供应商和02B发布/许可，建立迁移与冲突报告。不要创建第二套余额。2. 按本批SQL在临时MySQL验证，补齐已有数据迁移与权限；未确认旧数据不得猜测。3. 实现纯金额计算和真实供应商fixture归一化，复现参考测试。4. 完成quote、consent、双预占、许可集成、终态结算及未知对账。5. 构建后台费率/预算/对账及用户透明账单，真实渲染多尺寸。6. 逐个执行acceptance.csv及实际并发、故障恢复、安全测试。7. 保存代码SHA、命令、日志、截图、结果，记录未通过项。只在授权范围内实施，不自动发布生产、不推送仓库。


---

# 02C 权威契约及事务实施设计（候选）

## 基线裁决与发布门
本批依据实际 R1 Combined、R2 Core/AI SQL 与 OpenAPI、02A/02B INTEGRATION 和 DDL；继承原有用户账本，不允许另建余额。旧 `model_price_versions.rate_json` 为兼容只读快照；新增 tariff_rate_lines 为权威费率，写草稿同事务生成快照，批准后不可编辑。02B `model_release_revisions.price_version_id` 固定指针；生效价格切换须原子创建新发布修订和epoch，已CLAIMED历史结算不受影响，旧ISSUED失效。DRAFT模型的价格为APPROVED，不可签发生产许可；首次CANARY同事务激活。采购成本变动也要创建新的采购与YC组合版本（YC可以不变），不可直接改历史。价格激活仅允许当前有效采购价、独立审批、已通过02B/D/E及其他发布门的生产模型。旧 `/admin/model-prices`、`/admin/model-prices/{price_id}/publish` 只允许代理新服务。旧 `/internal/quota/{reserve,settle,release}` 禁止作为第二写路径；02B许可签发/领取须检查 reservation_context、成本hold、授权、价格有效期、用户/模型/环境及payload。已有额度/价格的数据迁移先核实实际源码、查孤立引用，旧有未知费率不得补0；迁移仅隔离测试，生产变更另审。此为增量设计，并非迁移已运行。

## 计量和单位
- YC是内部不可转让的服务使用额度，不是供应商token或人民币。整数YC；接口用十进制字符串传输YC与用量，避免JS 2^53精度丢失。单项rate以microYC/计量单位存整数，1 YC=10^6 microYC。qty为非负整数，单项<=10^12，rate<=10^12，合计BigInteger；单次YC<=10^15-1且不得超过账本类型上限。禁止二进制浮点权威计算。
- 计量维度：INPUT_UNCACHED, INPUT_CACHE_READ, INPUT_CACHE_WRITE, OUTPUT_VISIBLE, OUTPUT_REASONING（五项单位TOKEN）；IMAGE（IMAGE）、AUDIO_SECOND（SECOND）、SEARCH（REQUEST）、REQUEST（REQUEST）。仅允许明确且互斥的适用维度；未配置的维度出现则拒绝。每个已配置维度需要明确0或非零；未知不等于0。供应商实际不单独计费reasoning时整个输出映射OUTPUT_VISIBLE（标签在UI解释为可计费输出而非用户可见文本）；明确单独计费时按口径拆分。
- 采购价使用ISO币种最小单位（CNY分），rate_minor_per_block为DECIMAL(24,8)字符串，block_units正整数。计算 sum(qty*rate_minor_per_block/block_units) 采用有理数，预占和已知用量成本均向上取整至10^-8最小单位，保守成本估计；实际发票金额独立保留。未知单位、长上下文阶梯、多供应商区域费用、含税/不含税转换不明、音频分段取整规则不明时必须拒绝准入，或先拆为确定有界SKU并独立批准。实际供应商定价及资格未核验，本包不设置真实价格。
- 报价：构造服务端规范payload (model, messages hash, tools hash, attachments hash, generation limits, adapter revision)；使用可信tokenizer加协议开销上界、max_output、限制推理和工具调用数。仅供应商能够强制限制的项可作为硬上界；无硬上界拒绝报价。用户确认YC上限，不承诺最终花费。报价生成不调用外部模型。reserve时重新校验payload_hash及所有权；参数有变重新报价。
- `YC=ceil(sum(qty_i*micro_rate_i)/1000000)`。对单次请求合计只取整一次。供应商成本独立；若用户最大12000、实际9000则释放3000；若实际15000，实扣12000、差额3000YC由平台承担并记录实际采购成本。禁止用差额YC乘用户售价当真实损失。

## 固定锁顺序及分布式边界
所有相关写事务按02B顺序扩展：provider_registry → credentials按ID → provider_model_bindings → model_release_controls → model_price_versions → cost_versions → billing_cost_budgets → billing_wallet_locks(user) → task_budgets → quota_grants按ID → quota_reservations → quota_allocations按ID → model_dispatch_permits → billing_cost_holds → evidence/settlement/ledger/outbox。只获取所需锁的有序子集；为定位先非锁读再锁后重查。价格激活不持锁调用供应商。所有发放、过期、退款、人工补偿也必须先获取wallet锁；禁止绕过。同用户wallet行需在建档或迁移时预创建，缺失失败关闭。多币种每周期一个budget记录；所有学生外呼按provider+currency+window唯一匹配且不得重叠，创建需锁provider。跨周期使用原budget结算。平台探测沿用02A专用预算；后台核验/主动任务不借学生permit，独立平台许可尚待设计前置，生产禁用。不存在一个Redis Lua可跨MySQL原子提交；Redis仅作限流/拒绝提示，Core为权威。

## 事务 A：报价与授权
QuoteService生成绑定 user、task_key、model、tariff、payload_hash、max_qty、max_yc、max_cost_minor、currency、expires_at的不可变quote，客户端不能更改。一次授权创建一个task_budgets及billing_consents（scope=ONCE，绑定quote）；任务授权scope=TASK，由初始quote明确模型/价格、purpose、step_limit、max_yc和过期；每个子quote绑定同一task_key且用途与价格相同。子quote创建不构成授权；扣费前仍复核consent与步数。跨模型或更贵/更便宜价格变动一律新授权，后续02D可按用户显式批准的集合扩展，当前只允许单模型单价。停止任务将consent及budget置CLOSED_FOR_NEW；在途仍按旧授权结算。重复确认同请求hash重放原结果，不能重复创建budget。

## 事务 B：预占
1. 解析受认证AI调用者，quote/consent读定位，按固定顺序锁定并重读；检查模型/授权/发布/预算/价格/采购价有效期、quote未过期、任务未取消、次数未超限（成功预占即占一步，释放不恢复步数），会话模式非LOCAL_ONLY。相同request_id+hash已有记录时返回原reservation；hash不同409；quote一旦用于一次预占不可再用。若无平台成本budget即拒绝。
2. 从用户有效grants选择（expires_at>DB UTC或null）按到期优先，null最后、ID作tie breaker；加锁按id而非到期顺序，锁后重新检查。计算allocations的ordinal（固定分配顺序）。如余额、任务预算或平台采购预算任一不足，整体回滚，无新ledger。`issued=available+reserved+consumed+expired+revoked`。
3. 写quota_reservations HELD；逐grant available-=n、reserved+=n，写allocations及ledger RESERVE；task allocated+=max_yc；cost_budget reserved+=max_cost；写cost_hold HELD和context。outbox同事务提交。若后续签发/领取未成功，只有证明未领取或不存在许可、且阻止后续签发（锁下CAS reservation状态）才释放。02B issue/claim必须验证HELD，所有锁与状态协调。禁止先外呼再预占。

## 事务 C：用量证据与结算
AI发送绑定request_id、permit_id、claim_id、adapter版本、normalizer版本、原始计费字段证据hash和不可变引用、供应商请求号、归一化items的回执。Core验证来源，使用版本化归一器复算或受信验证服务结果，签名覆盖原始字段/结果，不接受LLM自报。mTLS只能证明服务身份，不证明供应商账单真实；供应商签名/账单/查询有则核对，否则标记运营证据来源。重复相同hash返回原记录；不同终态证据进入对账，不覆盖。缺final、未知维度、包含关系矛盾→UNKNOWN；不可结算为0。
在统一事务按锁序重读。只允许HELD/UNKNOWN→SETTLED或RELEASED，已终态只重放相同hash；同request唯一final记录，冲突建案。SETTLED要求CLAIMED/UNKNOWN且可信最终用量。先计算uncapped_yc、actual=min(max,uncapped)，按allocation ordinal依次消费；每行 reserved-=allocated, consumed+=used, remainder若grant已过期则expired+=r，否则available+=r；ledger逐grant唯一operation_key、delta守恒。reservation actual_yc=actual；budget allocated-=max,settled+=actual。成本hold记录actual_cost，正常budget reserved-=hold,settled+=actual_cost；若actual_cost>hold，settled+=hold,overage+=差额，FROZEN，真实成本不截断。写settlement_record、对账case、outbox；提交后更新02B permit FINAL（建议同事务）。成本为0也必须有已知证据。只有证明无发送（许可从未领取并已撤销/过期，或独立核验证明确未发送）才RELEASED，全部释放并按grant到期规则处理。领取响应丢失不构成未发送证据。

## UNKNOWN、取消、过期与账务修正
- 用户取消立即禁止新步骤；已领取请求尝试取消但保留额度，收到可信usage后结算。任务状态与费用状态分别显示。预占到期只对未领取且不可再领取的许可安全释放；UNKNOWN超过候选24h告警、7d升级人工（非自动退款）。支持服务端查询，不依靠客户端本地状态。对账采用已有reconciliation_cases和新增关联；财务提案、独立审核、同一结算服务；已终态发现错账走另行批准的补偿grant/会计调整，禁止改历史。平台主动补偿未知请求需独立流水，原预占不自动消失。
- grant过期任务锁wallet及grant，将available转expired；reserved不动。到期后的结算余量入expired（不恢复可用）。后续会员/增购/退款专项必须遵守同一锁与守恒；购买额度不因会员到期无故清零。退款及撤销的完整规则、微信支付、商品和真实收入确认不属于本批，禁止宣称已完成。
- 成本预算超限冻结不影响已有真实费用结算；经独立财务批准增加cap并核销overage后才能请求恢复。预算cap和采购价不同于会员售价。当前未提供多币种全平台总额风控、跨币种会计汇率、税务、发票、真实支付；总控界面分币种显示并标明数据时点和完整度。02A探测成本汇总不得重复加已归属发票的成本。

## 事件、权限、监控
`billing.reserved.v1`、`billing.settled.v1`、`billing.reconcile.required.v1`、`billing.price.changed.v1`、`billing.cost.frozen.v1`。完整字段定义见events.schema.json。事件只含ID、版本、金额字符串、币种及reason code，不含提示词或凭据。Outbox at-least-once、Inbox去重、版本CAS；不能宣称跨服务exactly-once。Core内部接口mTLS+service scope；用户身份由会话解析，后台按财务/AI运营/审核权限分权，敏感读取环境隔离、no-store；价格审批MFA、非申请者，执行hash及版本检查。所有者AI只读或起草草稿，不直接写钱。监测unknown_age、reservation_age、budget_utilization、overage、ledger invariant violations、price_version_mismatch、duplicate_receipt、zero_token_calls、normalized_usage_missing。记录request_id/trace_id；不记录敏感内容。未知统计不默认为0。

## 实施顺序与质量门
先创建DDL并在一次性MySQL验证、补迁移；再实现PriceMath/Normalizer、报价与授权、双预占、02B issue/claim集成、证据与结算、异常对账、后台UI与用户账单。Junit+Testcontainers事务测试、并发、崩溃注入、Pytest供应商fixture、Playwright金额及状态测试、真实供应商sandbox小额测试均须独立证据。任何测试没跑不得标记通过。参考Python仅测纯逻辑，不验证数据库锁。正式收费依赖O02审批、02D路由、02E质量、实际商用资格及合规、后续会员/支付/退款模块。


---

# API 补充契约
- 所有ID由服务端产生，客户端只提交已获得的引用。准备payload接口（prepared_payload_id）由后续AI Runtime/P09负责：服务端受控组装、规范化hash、token上界和模型限制，禁止客户端上传权威用量；不存在该服务则报价禁用。QuoteView的quote_hash为规范化服务端quote的摘要，confirm必须匹配；本批补字段于OpenAPI。一次确认的max_yc必须等于quote.max_yc；TASK不得低于首个quote且必须受账号/平台限制。quote过期和授权过期分别校验；ONCE仅初始quote可用。
- /internal/billing/reserve 只接受认证AI Runtime，基于quote解析用户，不接受自报user_id；cost_hold_id等于reservation_id。02B issue/claim在同事务重查成本hold及reservation状态；不得重复签发。release必须由服务端证明no_send且先锁定许可防止后续领取。证据上传路径仅为引用，存储服务权限另由安全/对象存储专项；无可核验数据则UNKNOWN。
- 统一 409 IDEMPOTENCY_CONFLICT / VERSION_CONFLICT / STALE_QUOTE / TERMINAL_CONFLICT；422 PRICE_UNAVAILABLE / USAGE_UNVERIFIED / QUOTA_INSUFFICIENT / COST_BUDGET_EXHAUSTED / CONSENT_REQUIRED / LIMIT_UNBOUNDED；403 DENIED / ENV_MISMATCH / LOCAL_ONLY；503 DEPENDENCY_UNAVAILABLE。所有写入持久化idempotency主体、路径、规范payload hash；对不确定写入查询而非盲重试。价格、采购价、模型和审批的跨对象版本绑定见INTEGRATION。公开价格只返回ACTIVE，不含采购价。用户账单不显示其他用户、平台原币采购成本或供应商机密。
- 采购价草稿的独立审核执行仍依赖O02；价格激活审批可同时绑定DRAFT采购价的独立审批证据，但未批准不可执行。采购价审批及成本预算变更申请接口已补充；审批执行与独立恢复冻结、平台后台核验permit、供应商账单导入及完整财务会计专项仍待补充；这些入口未实现前必须禁用。列表游标绑定主体、环境、筛选条件及排序；时间区间半开[begin,end)。所有金额字符串须经服务端BigDecimal校验精度、数量<=10^12、费率<=10^12微YC；JSON Schema只是外层约束，重复维度、金额/币种合法性、状态迁移等须领域校验。UI显示时间及数据完整度。引用的R2接口迁移必须废除绕行写入口。

- 采购价审批申请expected_version指cost revision；批准需核对证据有效期和模型/适配器版本。预算变更申请只可修改cap，不改变窗口或币种；执行时锁budget并核对version，new cap >= reserved+settled+overage，核销overage入settled、记录billing_cost_budget_revisions及审计；维持FROZEN，恢复另审。新建budget也写revision 1。


---

# PRC-01 · 供应商采购价格与计量口径

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O11/O12；P09/P26；owner.price.cost.read/request

## 产品目标与功能边界
财务与AI运营人员登记合同报价和计费维度；禁止将用户YC倍率当作采购价格。仅支持有可证明上界的线性费率；阶梯、批量、长上下文附加费未被拆成明确可路由SKU前禁止上线。

## 视觉设计与布局
/owner/o12/cost-prices；左侧供应商/模型筛选，中央版本表列币种、计量类型、每计价块费用、生效与失效时间、来源、审批状态；右侧对照原报价。空态为登记说明，不显示虚假0成本。

## 交互流程与UX
选择模型→录入不可变费率草稿→附授权报价证据→校验单位与重复项→提交独立财务审核。审核前可放弃草稿；生效后仅创建新版本。

## 前端组件与状态契约
CostRateEditor: props modelId, priorVersion, allowedDimensions; emits validate, saveDraft, requestReview。RateDiffTable 对齐维度、计价块、币种；小屏按维度折叠。金额字符串输入，禁止 JS Number 运算。

## 后端领域服务
CostPriceService.createDraft 校验上游模型修订、币种、有效期和非重叠区间；CostNormalizerRegistry 版本与报价绑定；审批执行器验证证据摘要和 expected_version。

## 数据库实体与数据所有权
cost_versions, cost_rate_lines; model_catalog, provider_model_bindings, owner_change_requests。采购价历史不可改；model_id+revision 唯一，审批后只改变状态。

## API接口契约
POST /owner/o12/cost-versions；GET /owner/o12/cost-versions/{id}；公共审批见02A/O02。

## 业务规则与算法
所有维度必须有对应供应商计价口径及明确单位；采购价可以是0但必须有证据，不允许未知=0。货币原币计价，不实时取汇率作为历史价格。

## AI融合与执行边界
后台只读AI可解释差异和识别缺项；不生成未经核实价格、不自动批准。

## 计费与成本
平台承担采购费；草稿、纯计算、对照与审查不扣学生YC。真实价格由运营录入；示例费率不具备商用证据。

## 安全权限
财务读、AI运营提案、独立财务审核；无合同查看权只读摘要；证据对象访问单独授权。

## 异常与恢复
相同revision并发创建冲突；过期报价拒绝准入；币种或维度未知拒绝发布；合同删除保留审计摘要并触发复核。

## 验收测试
同一模型两人同时登记、错误计价块、重复维度、未知计价单位、过期成本报价、历史不可变。

## 具体接口映射
- `POST /owner/o12/cost-versions` — `c02_createCostVersion`
- `GET /owner/o12/cost-versions/{id}` — `c02_getCostVersion`
- `POST /owner/o12/cost-versions/{id}/approval-requests` — `c02_requestCostApproval`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|PRC-01-T01|同revision并发登记|相同model/revision两事务并发|唯一约束或CAS使一份成功，一份409|
|PRC-01-T02|非法单位|block=0、负rate、未知unit各一组|422，无草稿或审核记录|
|PRC-01-T03|重复维度|两行INPUT_UNCACHED|422，不能按最后一行覆盖|
|PRC-01-T04|过期报价|valid_until<=DB UTC|禁止新准入，既有调用保留|
|PRC-01-T05|历史不可变|尝试更新已APPROVED行|403/409，历史快照hash一致|
|PRC-01-T06|授权证据缺失|没有可核验evidence_ref|不得批准|

本批新增的审批申请端点见API映射；实际审批执行仍依赖O02。


---

# PRC-02 · 学生YC倍率与公开价格表

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O12/O16/O18；P25/P26；owner.price.tariff.request

## 产品目标与功能边界
让用户比较模型费用，倍率不能混同原始Token或人民币。定义一套固定计价版本；会员权益可限制模型选择，不允许暗中改变倍率。

## 视觉设计与布局
/owner/o12/yc-prices；输入、输出、缓存读写、独立推理、图像、音频、请求、搜索等费率分行展示；右侧可编辑用量样例、预计YC、采购成本参考；学生模型卡显示同一价格版本。

## 交互流程与UX
从已登记的采购价版本选择模型→输入每单位微YC→校验计量维度和采购价映射→运行成本压力场景→保存草稿→提交审核。

## 前端组件与状态契约
TariffRateEditor props costVersionId, dimensions, currentTariff; emits updateRate, simulate, save。ModelPriceSheet 公共只读组件显示每1000 token等换算、有效时间、计费口径、非Token计量项。

## 后端领域服务
TariffService.createDraft 在 model_price_versions 写草稿和版本化 rate_json；通过 tariff_bindings 关联唯一采购价与归一化版本。RateMath 使用 BigInteger/BigDecimal 或有理数。

## 数据库实体与数据所有权
model_price_versions 沿用；tariff_bindings, tariff_rate_lines 新增；草稿保存时 rate_json 为同一事务的兼容快照，不可与行记录形成第二权威。

## API接口契约
POST /owner/o12/tariff-versions；GET /billing/models/{model_id}/tariff；草稿仅后台可见。

## 业务规则与算法
YC倍率用整数 microYC/单位，1 YC=1000000 microYC；合计后向上取整一次；零用量可为0，固定REQUEST费用按供应商实际可计量规则。禁止对包含关系重复计费。

## AI融合与执行边界
AI导师可以展示当前价格、解释用量；计费计算必须用本地确定性函数，不使用模型估算作为权威。

## 计费与成本
示例：非缓存输入3000×2 YC、输出1500×4 YC=12000 YC；若还有缓存或推理维度按互斥量追加。

## 安全权限
价格草稿与发布分权；用户不能自行上传倍率；客户端报价不可作为扣费依据。

## 异常与恢复
缺失采购价维度、负倍率、整数溢出、费率已过期、价格表读取失败时禁用外呼而非默认免费。

## 验收测试
示例12000 YC、微YC合计一次取整、0费率、无重复缓存、显示价格与后台一致、价格草稿不对用户可见。

## 具体接口映射
- `POST /owner/o12/tariff-versions` — `c02_createTariff`
- `GET /billing/models/{model_id}/tariff` — `c02_publicTariff`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|PRC-02-T01|标准计算|3000×2+1500×4|12000 YC|
|PRC-02-T02|一次取整|两项各0.4 YC|1 YC而非2|
|PRC-02-T03|重复缓存|归一化输入与缓存交叠|拒绝证据或按已批准互斥口径拆分|
|PRC-02-T04|价目公开|DRAFT与ACTIVE同时存在|学生仅获ACTIVE|
|PRC-02-T05|溢出|qty和rate超过约束|拒绝，不发生金额截断|
|PRC-02-T06|采购价缺项|用户价维度多于采购价|不能批准|


---

# PRC-03 · 价格审批、定时生效与版本回退

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O02/O12/O19；P09/P26；owner.price.publish.request/review

## 产品目标与功能边界
确保价格改变只影响未来授权请求，避免旧价许可与新价扣费不一致。审批和实际应用分开；紧急停止模型沿用02B。

## 视觉设计与布局
/owner/o12/price-releases；版本时间线、成本差异、已存在预占数、受影响发布版本、风险说明、审批轨迹；固定展示UTC与本地时间。

## 交互流程与UX
选择价格草稿→校验成本有效期与压力测试→设置最早生效时间→独立审批→执行器锁定模型发布控制→CAS更新价格及发布修订→通知。

## 前端组件与状态契约
PriceReleaseDrawer props tariffId, expectedReleaseVersion, evidence; emits submit。时间线显示 DRAFT/APPROVED/ACTIVE/RETIRED；未达前置条件按钮不可用并列出原因。

## 后端领域服务
PriceActivationService 复用02B锁顺序，验证审批payload_hash、release_version、采购价版本、授权及时间；写 model_release_revisions 新行并 increment epoch/release_version，旧价仅退休，不删除。

## 数据库实体与数据所有权
tariff_bindings, model_price_versions, model_release_controls/revisions, owner_change_requests, outbox；同一模型只允许一个ACTIVE价格（生成列唯一）。

## API接口契约
POST /owner/o12/tariff-versions/{id}/activation-requests；GET /owner/o12/tariff-versions/{id}。通用审批/执行依赖O02。

## 业务规则与算法
DRAFT模型只能批准待用价格，首次02B发布时原子激活；CANARY/ACTIVE模型价格更新必须同事务绑定新发布版本；CLAIMED调用保留旧价。未领取许可因epoch变更失效并释放。

## AI融合与执行边界
管理AI可生成变更摘要；不得直接执行价格发布和审批。

## 计费与成本
不得追溯已领取调用；未领取旧报价须重新确认，不自动套新价。

## 安全权限
价格变更需要财务独立审核及step-up MFA；OWNER不能自审；无独立审核者仅隔离测试。

## 异常与恢复
两条预约发布同时间竞争只允许一个获胜；审批证据失效标STALE；调度失败告警并保持旧价（若旧采购价过期则阻断新外呼）。

## 验收测试
报价变更后旧quote拒绝；领取后结算仍按旧版本；同一模型唯一ACTIVE；调度重复幂等；恢复旧价需新修订。

## 具体接口映射
- `POST /owner/o12/tariff-versions/{id}/activation-requests` — `c02_requestActivation`
- `GET /owner/o12/tariff-versions/{id}` — `c02_getTariff`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|PRC-03-T01|未领取旧价|报价v1，切换v2后领取|拒绝旧许可，安全释放|
|PRC-03-T02|已领取旧价|v1领取后切v2|历史v1计算结算|
|PRC-03-T03|并发切换|两个激活请求同版本|只有一个事务成功|
|PRC-03-T04|任务失效|价格审批后模型配置发生变化|STALE需重新审批|
|PRC-03-T05|恢复旧价|要求直接更改旧记录|新修订或拒绝，历史不变|
|PRC-03-T06|草稿预批准|DRAFT模型批准价|无生产调用权|


---

# BUD-01 · 用户报价、费用上限与任务预算授权

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
U18/U19/U20/U23；P09/P12/P26；billing.quote/create-consent

## 产品目标与功能边界
用户知道一次对话/任务最多消耗多少YC，不对复杂任务无限扣费。AUTO本地路由成功不需要报价；LOCAL_ONLY不创建外呼报价。

## 视觉设计与布局
AI输入框显示执行模式、选中模型、费用上限（不是承诺实际费用）；报价抽屉列输入上界、输出上界、工具步数、已授权预算、有效期。超预算提供缩短上下文或改为本地。

## 交互流程与UX
本地路由→需要外呼时构建规范化payload摘要→按模型能力给出保守上界→报价→用户确认一次或任务预算→服务端保存授权；模型或价格变化重新确认。

## 前端组件与状态契约
QuoteDrawer props quote, remaining, mode; emits authorize, cancel, shorten。BudgetMeter 显示已用+预占+剩余，禁止将预占显示成实际消费。

## 后端领域服务
QuoteService 依据可信tokenizer/供应商保守上界，固定模型、payload_hash、上限、价格、有效期；ConsentService 校验当前用户、授权范围和证据，建立task_budgets。

## 数据库实体与数据所有权
billing_quotes, billing_consents, task_budgets；任务预算授权不可变，停止后不准新增预占；现存结算继续。

## API接口契约
POST /billing/quotes；POST /billing/quotes/{id}/confirm；GET /billing/tasks/{budget_id}；POST /billing/tasks/{budget_id}/cancel。

## 业务规则与算法
报价本身不外呼、不预占；无可靠上界的模型不接受报价；一次性授权绑定一个quote，任务授权绑定允许模型/价格版本、用途、最大YC、最大步数和有效期。每次外呼仍有子报价。

## AI融合与执行边界
HYBRID先本地；指定模型也不意味着每个命令外呼；任何辅助模型必须明确付款方并遵守用户隐私/模式。

## 计费与成本
用户确认的上限不是实际扣费；用户无需在既有授权范围内反复弹窗；平台主动质检不进入学生额度。

## 安全权限
主体由会话确定，服务端验证任务归属；quote不存原始提示词；不可伪造payload_hash或预算上限。

## 异常与恢复
报价过期、价格变化、预算取消、会话切换时拒绝；缺可信tokenizer或输出硬上限时提示不支持。

## 验收测试
本地0 YC且0外呼；未确认无预占；篡改quote拒绝；过期重新报价；任务预算取消不清除在途。

## 具体接口映射
- `POST /billing/quotes` — `c02_createQuote`
- `POST /billing/quotes/{id}/confirm` — `c02_confirmQuote`
- `GET /billing/tasks/{budget_id}` — `c02_getBudget`
- `POST /billing/tasks/{budget_id}/cancel` — `c02_cancelBudget`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|BUD-01-T01|本地执行|问今日时长，规则命中|无外呼无quote无YC账本变化|
|BUD-01-T02|未确认|外部教学询问后取消报价|没有预占或供应商调用|
|BUD-01-T03|报价篡改|修改max_yc或payload hash|拒绝|
|BUD-01-T04|过期报价|expires_at<=UTC|要求重新报价|
|BUD-01-T05|任务取消|有一笔在途，取消任务|不新增预占，在途结算仍进行|
|BUD-01-T06|上界未知|无可靠max_output或reasoning cap|拒绝收费外呼|


---

# BUD-02 · 额度与采购成本双重预占

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O18/O12；P25/P26；internal.billing.reserve

## 产品目标与功能边界
防止多个浏览器、多Agent及并发模型请求透支同一个学生余额或平台采购预算。现有R2账本是唯一用户额度权威。

## 视觉设计与布局
学生侧显示预占、可用、实际消费；所有者侧显示按供应商/币种成本预算和排队情况。额度不足显示需要量与当前可用量，不自动充值。

## 交互流程与UX
校验子报价及授权→锁平台预算与用户钱包锁→按到期优先挑选grant→校验任务余额→事务写reservation/allocations/ledger/cost_hold→提交后签发02B许可。

## 前端组件与状态契约
BalanceBreakdown props grants, asOf; emits refresh。ReserveStatus 只展示结果，前端不决定grant分配。

## 后端领域服务
ReservationService 与 CostHoldService 在同一Core事务；幂等request_id+hash；固定锁顺序；余额与采购上限原子校验，失败全部回滚。

## 数据库实体与数据所有权
quota_grants/reservations/allocations/ledger/task_budgets 沿用；billing_wallet_locks, billing_cost_budgets, billing_cost_holds, billing_reservation_context 新增；每请求唯一hold。

## API接口契约
POST /internal/billing/reserve；既有 /internal/quota/reserve 禁止绕过双预占，迁移后仅代理同一服务。

## 业务规则与算法
grant按 expires_at非空优先、到期升序、id升序；锁按id升序，分配顺序另算；所有发放/过期/退款也先锁wallet。任务allocated+settled<=max。平台预算reserved+settled<=cap，异常费用单列。

## AI融合与执行边界
Agent每一步使用独立request_id与同一父任务授权；重复消息只复用已存在reservation，不新增发送许可。

## 计费与成本
学生与平台原币采购预算均成功才允许外呼；平台内部探测沿用02A专用预算，不借学生账本。

## 安全权限
内部mTLS服务主体；user从quote/consent解析；拒绝负数、超大整数、重复请求hash不一致；Redis仅预筛非权威。

## 异常与恢复
预占成功但签发失败，仅确认未领取时释放；死锁可有限重试整个未提交事务；Core故障禁止新增。

## 验收测试
100并发争抢额度、两个grant分摊、到期边界、同id重复、平台预算不足回滚、Redis不可用仍守恒。

## 具体接口映射
- `POST /internal/billing/reserve` — `c02_reserve`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|BUD-02-T01|并发防超扣|100个并发请求争100YC，单笔10|最多10个成功，守恒且平台预算一致|
|BUD-02-T02|多批次分摊|先到期300、无期限500，预占450|分配300+150，按固定ordinal|
|BUD-02-T03|双预占原子|用户余额充足、采购budget不足|全事务回滚|
|BUD-02-T04|同id重试|同request_id同hash提交两次|唯一reservation，账本一次|
|BUD-02-T05|幂等冲突|同request_id不同hash|409，不改原记录|
|BUD-02-T06|缓存失效|Redis不可用|Core权威校验，不超额|
|BUD-02-T07|到期边界|UTC等于expires_at|不可用于新预占|


---

# USG-01 · 供应商用量归一化与证据

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O12/O15；P09/P26/P29；internal.billing.usage

## 产品目标与功能边界
防止推理、缓存、输入输出字段包含关系导致双重计费；区分可信账单和模型自报。

## 视觉设计与布局
/owner/o12/usage-evidence；左侧脱敏原始字段摘要，右侧归一化行、计价单位、映射版本、异常原因；学生只看本次用量，不看供应商合同或其他人。

## 交互流程与UX
AI适配器接收最终usage→验证响应绑定request/provider_request_id→按签约映射归一化→保存证据hash→发送Core验证回执；不完整则UNKNOWN。

## 前端组件与状态契约
UsageBreakdown props normalizedItems, evidenceState, tariff; emits explain。EvidenceInspector 仅管理授权可用；0与缺失采用不同文案。

## 后端领域服务
UsageNormalizerRegistry 按provider+adapter+normalizer_version选择；Core UsageEvidenceVerifier 校验身份、payload、claim、价格版本、计量完整性与可计费上界。

## 数据库实体与数据所有权
AI model_calls.raw_usage 沿用；Core billing_usage_evidence、billing_usage_lines；只保留计费必要字段与hash，原始证据加密受限存储引用。

## API接口契约
POST /internal/billing/usage-evidence；GET /owner/o12/usage-evidence/{id}。

## 业务规则与算法
若input_total已含cache read/write则扣除后得uncached；若output_total包含reasoning则扣除reasoning后得visible；没有独立计价推理时不拆。不同供应商必须明确映射，禁止通用猜测。

## AI融合与执行边界
不得让LLM从文本回复猜测token；流式临时计数仅用于UI估算，最终usage未知则不结算。

## 计费与成本
用户YC按批准零售费率；采购按原币成本价；两套计算独立。额外搜索/图片计价以明确证据为准。

## 安全权限
内部证据不可由用户提交；证据hash冲突进入隔离；日志不记录用户提示词、音频原文或密钥。

## 异常与恢复
缺final usage、负数、字段重叠矛盾、版本不匹配、未知维度、流中断都进入UNKNOWN或证据冲突。

## 验收测试
含缓存/推理的总量拆分、独立推理、负数拒绝、缺字段拒绝、重复证据、冲突证据。

## 具体接口映射
- `POST /internal/billing/usage-evidence` — `c02_recordUsage`
- `GET /owner/o12/usage-evidence/{id}` — `c02_getEvidence`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|USG-01-T01|包含式归一化|input100 cache20+10 output50 reasoning15|70/20/10/35/15|
|USG-01-T02|独立推理|fixture明确reasoning额外计费|不从已独立output扣除|
|USG-01-T03|缺final|stream断开且无最终usage|UNKNOWN保留预占|
|USG-01-T04|矛盾字段|cache总数大于input|拒绝验证|
|USG-01-T05|重放证据|同request同hash重复|返回原证据ID|
|USG-01-T06|冲突证据|不同final hash|对账，不改终态|


---

# STL-01 · 实际结算、取消与过期释放

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
U23/O18；P25/P26；internal.billing.settle

## 产品目标与功能边界
按真实用量扣费，多余预占归还；已过期额度不得复活。取消不等于免费或供应商退款。

## 视觉设计与布局
消费详情显示原始用量、倍率版本、预占、实扣、释放、释放时已过期、平台承担差额及对账状态；单条记录随状态刷新。

## 交互流程与UX
收到可信终态证据→锁reservation和allocations→按原价重算→按原分配顺序消费→释放剩余（已过期转expired）→采购成本结算→Outbox/用户账单。

## 前端组件与状态契约
BillingDetail props reservation, usage, allocationLines; emits refresh, reportIssue。状态 PENDING/UNKNOWN/SETTLED/RELEASED；取消按钮说明在途仍可能产生费用。

## 后端领域服务
SettlementService 仅执行一次最终账本变化，预算 allocated减少全额、settled增加实际；CostHoldService记录原币已知支出，超过上限冻结预算并登记差额。

## 数据库实体与数据所有权
quota_ledger, quota_allocations, quota_grants, quota_reservations, task_budgets, billing_cost_holds, billing_settlement_records；唯一reservation终态记录。

## API接口契约
POST /internal/billing/settle；POST /internal/billing/release；GET /billing/requests/{request_id}。

## 业务规则与算法
用户实扣=min(经核验YC,max_yc)，超出差额平台承担且可审计；未发送只有权威证明才释放；UNKNOWN保留预占；部分回答按可信usage及公示规则结算，平台质量纠错另走补偿。

## AI融合与执行边界
AI只上报执行状态和用量证据，不直接写用户账本；用户取消传递Agent停止信号，不盲目清除费用。

## 计费与成本
同一次请求聚合所有计量项后取整；不同实际外呼分别计费；价格快照不可变。

## 安全权限
对账证据绑定permit/claim；无发送许可的本地执行无扣费记录；禁止人工直接改ledger历史。

## 异常与恢复
重复settle同hash返回原结果；不同hash进入冲突；DB提交后回执丢失可查询；grant到期释放入expired；费用超限不超扣。

## 验收测试
12000YC报价实际9000释放3000、过期释放、UNKNOWN保留、终态重复、供应商超限、取消与结算竞态。

## 具体接口映射
- `POST /internal/billing/settle` — `c02_settle`
- `POST /internal/billing/release` — `c02_release`
- `GET /billing/requests/{request_id}` — `c02_getBill`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|STL-01-T01|正常结算|预占12000实耗9000|扣9000释放3000|
|STL-01-T02|到期释放|预占80，grant到期，实耗30|余50计expired，不复活|
|STL-01-T03|未知费用|领取后连接中断|保留全部hold|
|STL-01-T04|超额|预占100实际150|扣100，waived50，真实采购成本记全|
|STL-01-T05|重复结算|提交后响应丢失，重复同hash|同结果、无重复流水|
|STL-01-T06|取消竞态|取消和终态同时执行|仅一次终态，既有费用核实后结算|
|STL-01-T07|未发释放|已领取却无未发送证明|拒绝release|


---

# REC-01 · 未知费用与账单异常对账

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O17/O18/O02；P25/P26；owner.billing.reconcile.request

## 产品目标与功能边界
解决断流、超时、供应商账单延迟、回执丢失等未知费用；不因为任务显示失败就自动退款。

## 视觉设计与布局
/owner/o18/reconciliation；按未知年龄、供应商、币种、用户影响筛选；详情显示许可、证据、预占、供应商账单匹配与处理建议；敏感字段脱敏。

## 交互流程与UX
自动发现UNKNOWN/冲突→创建幂等case→拉取受权供应商账单或人工证据→匹配request→提出结算/无发送释放/平台承担建议→独立复核→执行原结算服务。

## 前端组件与状态契约
ReconQueue props filters, cursor; emits openCase。ReconDecisionForm props caseVersion, evidenceRefs, allowedActions; emits submitReview，不提供任意修改余额入口。

## 后端领域服务
ReconciliationService 以请求+异常类型唯一建案；EvidenceMatcher 严格匹配供应商请求号、模型、时间、币种、账户；无法逐条匹配的汇总账单只标差异。

## 数据库实体与数据所有权
reconciliation_cases 沿用；billing_recon_links 新增关联及版本/证据；终态修正使用补偿流水及独立退款业务，不覆盖旧账。

## API接口契约
GET /owner/o18/billing-cases；POST /owner/o18/billing-cases/{id}/resolution-requests；复核依赖O02。

## 业务规则与算法
UNKNOWN超过SLA仅告警升级，不自动释放；若平台决定主动补偿，保留原预占的财务责任，另发平台补偿grant且防止重复补偿；核验完成后原账按规则结算。

## AI融合与执行边界
AI可摘要脱敏差异、提出待核验建议；禁止将AI猜测作为核销证据。

## 计费与成本
采购真实账单与估算分开，差异不得直接转嫁学生。

## 安全权限
财务提案、独立审核、审计；只允许既定操作类型；不展示用户聊天内容。

## 异常与恢复
供应商无细粒度账单时记录不可归因差异，继续对账；证据不一致阻断执行；重复审批不重复扣费。

## 验收测试
超时不释放、重复建案、汇总账单不可强行分摊、证据冲突、终态重复、独立补偿。

## 具体接口映射
- `GET /owner/o18/billing-cases` — `c02_listBillingCases`
- `POST /owner/o18/billing-cases/{id}/resolution-requests` — `c02_requestResolution`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|REC-01-T01|超时|UNKNOWN已超过24h|告警但不自动退款|
|REC-01-T02|重复建案|同请求异常类型多次发现|唯一case|
|REC-01-T03|汇总账单|无法定位请求号|不按比例伪造个人账单|
|REC-01-T04|证据变化|审批后证据hash变化|STALE，不能执行|
|REC-01-T05|独立补偿|已终态用户反馈错账|新补偿流水，不改原ledger|
|REC-01-T06|越权审核|请求者本人审批|拒绝|


---

# FIN-01 · 平台成本预算、限额与成本监控

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O12/O17/O01；P26/P28/P29；owner.cost.budget.request

## 产品目标与功能边界
平台所有者限制每个供应商采购支出，区分学生付费请求、平台探测、内部质检、本地推理。用户有余额不代表平台有采购预算。

## 视觉设计与布局
/owner/o12/budgets；供应商/原币/周期筛选，显示cap、reserved、settled、已知超额、UNKNOWN、账单差异；不得将不同币种直接相加。

## 交互流程与UX
选择预算周期→录入原币cap→独立审批→启用预算→每次外呼双重预占→临界预警→不足拒绝→对账→关闭周期（在途保留）。

## 前端组件与状态契约
CostBudgetTable props rows, asOf; emits requestChange。BudgetGauge 同时显示预占和已结算；超额红色+文本，未结算不冒充0。

## 后端领域服务
PlatformCostBudgetService 校验每供应商币种周期唯一、窗口无重叠；锁行；额度变更不得低于现有已承诺；超额冻结且不允许新增。

## 数据库实体与数据所有权
billing_cost_budgets/holds, cost_versions；02A platform_probe_budgets 独立专用，汇总投影防重复计费；后续平台质检许可独立于学生permit。

## API接口契约
POST /owner/o12/cost-budgets；GET /owner/o12/cost-budgets；GET /owner/o12/cost-summary。

## 业务规则与算法
正常 cap>=reserved+settled；超额用 overage_minor 记录真实差额，状态FROZEN；独立审批增加cap后迁移差额至settled并恢复需另审。02C仅学生外呼预算；平台内部质检生产门未实现时禁止外呼。

## AI融合与执行边界
所有者助手可读取脱敏成本、生成预警草稿；复杂分析由平台承担且另需平台许可。

## 计费与成本
成本币种与原始token独立；计算成本不等于实际付款；发票/账单差异保留。

## 安全权限
财务权限、限额变更审批、禁止通过拆多个预算绕过单供应商周期上限；全平台总额多币种治理在后续专项。

## 异常与恢复
跨周期在途仍结算原budget；新周期不能挪用旧预占；预算不足禁外呼；成本超限冻结；不自动追加预算。

## 验收测试
跨期、重复预算、预算不足、超额冻结、币种过滤、学生YC与平台探测隔离。

## 具体接口映射
- `POST /owner/o12/cost-budgets` — `c02_requestCostBudget`
- `GET /owner/o12/cost-budgets` — `c02_listCostBudgets`
- `GET /owner/o12/cost-summary` — `c02_getCostSummary`
- `POST /owner/o12/cost-budgets/{id}/amendment-requests` — `c02_requestBudgetAmendment`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|FIN-01-T01|采购预算耗尽|学生有额度，平台cap不足|拒绝新增外呼|
|FIN-01-T02|跨期|上周期hold本周期结算|原周期结算|
|FIN-01-T03|重复周期|同供应商币种交叠窗口|拒绝创建|
|FIN-01-T04|超额冻结|hold40实际60|真实60=settled增40+overage20，冻结|
|FIN-01-T05|变更cap|新cap低于承诺|拒绝|
|FIN-01-T06|币种统计|CNY、USD混合|分别汇总，禁止相加|
|FIN-01-T07|探测隔离|02A合成探测|不动学生账本|

本批新增的审批申请端点见API映射；实际审批执行仍依赖O02。


---

# FIN-02 · 会员额度和盈利压力测试

**状态：L1 候选详细设计；不是已实现软件。**

## 归属与权限
O01/O16/O24；P25/P26/P28；owner.cost.simulate

## 产品目标与功能边界
在正式定价前计算会员全额用完时的采购成本压力，避免以平均低使用率掩盖亏损。不是正式定价、不是财务预测。

## 视觉设计与布局
/owner/o16/economics；上方净收入参数（税费/手续费/退款/非模型成本），下方模型用量组合和原币汇率假设，输出保守成本、剩余贡献、可发YC上界与敏感性矩阵。

## 交互流程与UX
选择套餐草稿、价格版本与场景→输入保守汇率/成本→计算单位YC成本上界→全额使用与固定开销压力→保存审批证据摘要。

## 前端组件与状态契约
EconomicsSimulator props scenario, priceVersions; emits recalculate, export。各参数注明来源、日期、假设；无成本上界显示不可计算。

## 后端领域服务
EconomicsService 纯确定性计算；使用采购/零售的同维度费率，若收费项YC=0而成本>0，要求单独数量上限及预算，否则无有限上界。

## 数据库实体与数据所有权
product_versions（未来商品设计）、cost_versions、model_price_versions；模拟结果用 billing_economics_runs 存输入摘要/结果/版本，非真实账目。

## API接口契约
POST /owner/o16/economics/simulations；GET /owner/o16/economics/simulations/{id}。

## 业务规则与算法
以所有允许付费维度最大 cost_CNY/YC 作为保守上界；整次向上取整只会降低单位YC成本。净可分配模型预算=净收入-非模型成本-平台免费调用预算-目标贡献；若负则无可发额度。

## AI融合与执行边界
AI可解释敏感性，不预测转化率、不自动定价。

## 计费与成本
区分收入、成本、毛利/贡献；未提供税费汇率和有效采购证据时只允许标注示例。会员与增购的实际发放/微信支付留后续商业批。

## 安全权限
限制财务查看权限；模拟不能修改真实套餐、价格或账本；场景数据不得冒充经营数据。

## 异常与恢复
0YC有正成本且无数量限额、汇率缺失、价格过期、无收入成本信息→不可计算；负贡献明确显示。

## 验收测试
全额使用、最贵模型组合、汇率上升、零费率成本、无有效报价、负贡献不推荐发放。

## 具体接口映射
- `POST /owner/o16/economics/simulations` — `c02_simulateEconomics`
- `GET /owner/o16/economics/simulations/{id}` — `c02_getEconomics`

## 实施与交付
依据 contracts/INTEGRATION.md 固定锁序、计量语义及状态；使用本功能对应的 OpenAPI schema、SQL及下列验收记录。开发时提交实际组件文件、领域服务、迁移、自动化测试、渲染截图和运行日志；没有运行证据不得提升L级。

## 验收用例明细（待真实执行）

| ID | 场景 | 输入/条件 | 期望结果 |
|---|---|---|---|
|FIN-02-T01|全额使用|可分配60分，最贵成本0.01分/YC|上限6000YC|
|FIN-02-T02|汇率压力|外币汇率增加20%|重新计算保守上限，不使用历史平均|
|FIN-02-T03|免费正成本|某维度YC=0采购成本>0无单独上界|UNBOUNDED|
|FIN-02-T04|负贡献|套餐额度超过净预算|明确负贡献，不自动推荐|
|FIN-02-T05|报价缺失|任一开放模型无成本证据|MISSING_EVIDENCE|
|FIN-02-T06|模拟隔离|提交假设场景|不修改商品/价格/账本|


---

# 02C 交付质量报告

- 10份独立功能文档；25项API操作、35个共享JSON Schema；16张增量候选表，1项旧表新增列；63项真实业务验收用例（全部待执行）。
- 已执行 Python unittest 29项纯逻辑测试，全部通过，原始结果见tests/reference_results.txt。范围为计算、包含式用量fixture、顺序分配、过期、超额、未知、压力测试。不是数据库并发或供应商证明。
- JSON Schema元校验（35项及事件联合schema）、API operationId与引用检查、SQL表名和FK目标/创建顺序静态检查通过。没有执行MySQL，未完整验证OpenAPI语义及跨表约束。
- 真实模型价格、供应商资格、真实用量字段、财务税费与收入确认未核验；示例是假设。外部准备payload服务、O02审批执行器、平台非学生调用许可、独立恢复、完整供应商账单导入、会员支付退款仍是阻塞依赖。
- HTML为工程手册及本地计算模拟器，不是正式后台；仅静态和JS语法检查，未验证浏览器实际呈现。未改GitHub。
- 基线文件SHA256记录在BASELINE_SHA256.txt；本包不复制或修改旧包。

- Node JavaScript语法检查及3项模拟器DOM stub检查通过；未在真实浏览器执行。
