> S5迁移提示（2026-12-01）：D14–D17已改变旧模型专属计费前提。参见 [S5统一计费合同](../../../engineering-spec/S5/02-unified-billing-contract.md) 与 [配置发布](../../../engineering-spec/S5/03-control-plane-release-contract.md)。下文为历史增量输入；旧SQL/API未完成迁移，禁止直接启用新收费或平台外呼。原安全及账本不变量保留。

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
