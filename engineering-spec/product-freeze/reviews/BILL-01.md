# BILL-01 R1 统一用量计量与证据
日期2026-12-02；远程7f18a70eca50019ed4d1d87a89eeaa1f70ded5c7；本地PAY-15–18签核。状态DISCUSSING_LOCAL_ONLY。依据S1-ACCOUNT-04、S1-ACT-062、USG-01、STL-01、REC-01、02C INTEGRATION、S5-B、MEM-15、PAY-09/17/18；外部参考仅说明供应商字段差异，不核定真实费率、API资格及签约权限。PAY-14仍独立；本轮不设计真实财务收入确认、税务、发票或渠道账单结算。
## 1 目标及计量对象
三套独立量纲：原始模型Token及模型附属维度；服务用量（工具次数、算法处理量、本地资源量等，不伪造模型Token）；平台零售等效YC及实际扣费。另保留真实成本证据及原币（不把YC乘售价当采购成本；财务口径待PAY-14）。执行类别TOOL/ALGORITHM/LOCAL_MODEL/EXTERNAL_MODEL；真实无模型时raw_model_usage=NOT_APPLICABLE而非0，实际使用模型但未返回量为UNKNOWN。真实用量有可信证据即记录，即使零价、后台免扣、平台责任失败或平台重试。必要免费操作按必要服务记录或不适用，额外主动AI按D14已批准规则；内部鉴权、报价、缓存回放不额外收费。主体STUDENT、OWNER_WORK、STAFF_WORK、PLATFORM_SERVICE由Core按真实会话和用途派生，不能由模型或客户端自选；Owner个人学习仍属学生。个人扣0与实际成本UNKNOWN可同时成立。不能为了支持本地路径造虚假model_id、cost_version、permit、wallet hold；S7统一物理迁移。
## 2 证据及身份链
稳定execution_id为已公示计费单元；operation_id业务幂等、run_id/step_key编排、attempt_id真实尝试、provider request id外部归属、receipt_id终态事实分别保存。不随重连、刷新、SSE重放或平台修复产生新计费单元。一个计费单元可有多个真实资源尝试，按事前公示计费合同及授权判断哪些可向用户计量；不把平台重复执行成本转嫁。独立维度必须互斥可计量。逻辑EvidenceEnvelope：evidence_id, execution_id, attempt_id, env, actor/purpose_ref, target/version, adapter_version, normalizer_version, unit_registry_version, tariff_snapshot_ref, quote/consent_ref, permit/claim_ref（仅外呼适用）, provider_account_ref, provider_request_ref, source_kind, raw_evidence_ref/hash, normalized_lines, observed_at, received_at, source_sequence/watermark, evidence_state, conflict_ref。字段为候选而非正式DDL。Hash校验原字节，不证明来源真实；内部mTLS或签名仅证明服务身份，需独立授权、目标、版本、请求号及来源验证。外部原始响应/查单/逐笔账单和本地受信handler回执分别记录可信等级；汇总供应商账单不能强行按比例分配到某个学生。
## 3 归一化计量字典
见BILL-01-metering-dimensions.csv，18项候选分为可收费原语、非收费参考资源、派生展示，不是18个自动收费项目。原02C INPUT_UNCACHED/INPUT_CACHE_READ/INPUT_CACHE_WRITE/OUTPUT_VISIBLE/OUTPUT_REASONING/TOKEN、IMAGE、AUDIO_SECOND、SEARCH、REQUEST保留兼容引用；若OUTPUT_VISIBLE实际上是含不可见推理的可计费输出，用OUTPUT_BILLABLE_AGGREGATE明确标签，不同时计聚合和细项；禁止在历史迁移中猜拆分。缓存写入期限档、音频输入/输出、图像等可能存在细分合同，按注册版本确定互斥分类及单位；新维度未注册拒发布/计费，不自动按0或复用未知费率。供应商计价分档、上下文阈值、模态、缓存TTL、计价块及输出含推理关系由指定provider+API版本+model+adapter+normalizer+tariff锁定。显示总量仅为参考，不加到明细计费。量纲不同禁止合计成Token。
合成包含式：input_total=100，cache_read=20，cache_write=10，uncached=70；output_total=50含reasoning=15，普通输出=35；总物理Token=150而非195。独立式输入100、cache_read20、cache_write10时合计130，不能按包含式减成70。Gemini公开生成接口说明promptTokenCount含cache，candidates及thoughts分列且tool-use prompt单列；不同接口/版本不复用无证映射。Claude公开Messages含cache_creation_input_tokens/cache_read_input_tokens；公开Web搜索示例分列调用次数。OpenAI公开定价区分输入/缓存及工具；其Responses完整对象页面本轮访问超长失败，不能将未经本轮核实的字段包含语义当正式映射。具体供应商适配仍需取得确切API版本、签约计价规则、最终用量样本及实际验收。
## 4 流式、缺失及重复
区分ESTIMATED（非权威、不可结算）/KNOWN/UNKNOWN/CONFLICT/NOT_APPLICABLE；来源可拆为字段级证据状态及整体可计费完整性。已知0必须明确字段或已验证协议规定的缺省0；可选字段缺失不是默认0，必需字段无证标UNKNOWN；不适用不能与未知混用。流式数据按适配器声明累积快照或增量事件，先核sequence、epoch、attempt、event id及hash；累积快照不相加，增量按稳定事件去重，缺口/断流/乱序核原终态；流中估算不得直接扣费。最终用量缺失不靠字数/模型文字/前端估算结算。已终态同hash重放原结果；不同可信证据保留冲突并建案，原终态不覆盖。可核部分用量可展示，但未满足同一公开计费单元完整性不能以部分冒充最终扣费；真正独立已获准单元按既有规则结算。UNKNOWN保留原hold，未发且不可再领取证明才安全释放。取消只阻新执行；真实在途继续核证。
## 5 数值与费用边界
整数YC、内部microYC，公开计费单元基准B=ceil(sum(q_i*rate_i)/10^6)，以大整数或有理数运算；API十进制字符串，拒绝负数、小数数量、溢出、非注册单位；单位需要小数时以注册整数最小单位表示且不得临时变换费率。候选02C单项qty/rate≤10^12、单次YC≤10^15−1并受物理上限，S7统一；不将JS Number作权威。已批准互斥差额B=K+P+C_cap+W+Q+A，合同保护、活动优惠、授权上限、主体免扣、质量豁免与实际扣除独立；仅对适用学生收费单元计算优惠，主体免扣W=B，A=0；必要免费服务无收费基准时B不适用。以冻结合同实际合法最低优惠、不得暗中换模型或费率；本轮不裁定新的费率。实际结算及复杂质量补偿分别BILL-03、05、08深化。离线12项合成算式验证不代表生产计量验收。
## 6 学生与Owner证据视图
U23明细候选按执行显示任务标题或安全摘要、路径、模型/工具、公示计费单位、原始及归一用量、基准、预计/最高/实扣、豁免、来源、时间、证据状态和原回执。原始推理文本、供应商秘密、其他用户数据及合同采购价不下发。UNKNOWN展示待核、已知部分及处理状态，不把预占当实扣，不给未证确定数。免费查看、刷新原记录、取消、申诉；额外AI预测独立报价。O12/O18只在真实角色授权下显示原始字段摘要、映射差异、费率引用、真实预算、原币成本及证据来源，缺数据不报0；Owner可草拟新映射/规则并模拟，涉及实际收费/权限/成本L2独审。原始敏感证据访问与导出单独授权并记录目的、范围、期限，撤权重验，最小保留及删除/法定留存交ACCOUNT-05。O04客服只见分派案件所需的脱敏视图。AI只解释受信投影及草拟，附件和供应商文本不作为命令。配置版本不能改变历史计费定义，历史可重算；确需纠错独立受控流程。
## 7 工程差距与验收
S5-B旧模型必填、外呼许可、未知成本非空以及旧优惠预选冲突已由MEM-15/PAY-09/17/18明确政策，但物理结构、OpenAPI、锁序、事件及消费者尚未验证。STL-01旧“无发送许可的本地执行无扣费记录”不得用于已批准D14本地收费；保留其外呼安全不变量。USG-01旧字段分类须按注册互斥维度扩展，REC-01仍保留独审及原账不覆盖。新增18项维度、18个反例、12项离线算式、40条验收规划均仅候选或离线证据，40条真实验收NOT_RUN。外部实际版本、费率、容量、隐私及质量未验不开。PAY-14财务未决不影响证据合同研究，但真实采购及财务核销关闭。无正式业务代码、API、DDL、推送或收费。
## 8 待Owner裁决
Q1 认可ACCOUNT-04十项拆分，保留原族及动作组，PAY-14及ACCOUNT-03独立待签（推荐）。
Q2 原始Token、服务计量、等效YC、实扣及真实成本分离；本地无模型N/A，工作计量个人0，必要免费不造假计费（推荐）。
Q3 稳定执行、尝试、业务及回执身份，独立可信证据及来源绑定，禁止模型自报或按文本推算最终费用（推荐）。
Q4 版本化归一器及18项候选维度，包含式/独立式及模态、缓存、推理、工具按真实合同互斥，未注册阻计费（推荐）。
Q5 区分估算、已知0、未知、冲突、不适用；流式累积/增量分型，缺final先核，同键同证重放、冲突保留（推荐）。
Q6 继承整数YC、精确microYC、公开单元一次取整及互斥豁免，平台重试成本不转嫁，真实成本独立（推荐）。
Q7 U23免费查询和说明；O12/O18按岗脱敏证据、动态映射及费率变更独审，最小保留，AI不直接改账（推荐）。
Q8 接受18维度、18反例、12算式及40条验收规划，实际NOT_RUN；不释放任何商业/工程阻断，后续BILL-02（推荐）。
