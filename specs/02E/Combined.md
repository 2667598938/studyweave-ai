# Yanshi R3 · 02E 模型质量、教学评测与LLMOps

本批承接R1/R2/02A–D；10项候选功能规格。不是整个项目完成版。先读 INTEGRATION、SUBJECT_PROTOCOL、RESEARCH_SOURCES，再逐功能实现。任何外部模型评测在通用平台外呼许可实施前必须BLOCKED。原包不修改。真实质量报告、MySQL迁移、跨服务门控尚未执行，不允许上线；手册浏览器检查结果见QA。运行 `cd tests && python -B test_reference_eval.py` 复算参考测试；测试是合成输入，非模型表现。不得用参考测试通过数冒充教学准确率。请优先处理文档中列出的实际依赖和待决契约，不得生成空实现。


---

# 02E 集成与质量门权威契约

## 实际基线审计与裁决
- R1 TRUST 指定七类考试、5000条候选目标、来源与条件、UNKNOWN不等于PASS、错误放行和误拒绝。P29旧文称“五学科”，以TRUST七类考试映射为准；共享数/英题族不重复计算独立样本。
- R2 AI `eval_runs`、`eval_results` 已存在，但 dataset_version、config、result、metrics 为宽松字段；沿用运行与结果ID，增补冻结计划、审核、逐维证据和报告。R2 `/admin/evaluations` 与 `/admin/evaluations/{eval_id}` 迁移为新服务代理，不保留第二写入口。现有 eval_results UNIQUE(eval_run_id,sample_key)；sample_key由计划确定，主结果不得覆盖。没有迁移旧JSON时不认作合格证据。沿用 Core `quality_incidents` 与 `owner_change_requests`，不重建事故及审批系统。
- 02B `model_release_controls` 为唯一流量发布权威；`model_release_revisions.evidence_refs` 为不可变证据引用。02D route_policy/limit版本仍需绑定。02E资格不是发布状态，不能绕过授权、价格、凭据、预算、熔断、模式及许可。新 `release_quality_bindings` 为关联而非第二发布状态。02A MOD-02探测只是能力证据，不等于教学评测。
- 02C尚无通用平台外呼许可；本批评测执行默认只允许 LOCAL_FIXTURE。真实供应商benchmark、模型评委、外部embedding/OCR和线上影子推理均为BLOCKED，不能借用学生许可或伪装成02A探测。后续专用平台许可须绑定用途、合成/授权数据集、模型版本、上限、采购hold和一次性claim，不触碰学生账本；当前不实现。没有真实上游报告就无法签发生产质量资格。禁止为了自举而放松02B门；平台专用隔离评测门是后续前置任务。

## 配置、数据及状态
- AI拥有dataset版本/样本/评审、run、scores、metric reports；Core拥有批准的bundle、quality policy/qualification、release绑定和公开卡片。对象存储加密、ACL、版本、哈希；跨库引用需要受信服务验证，禁止跨库FK。内容哈希不等于匿名化。统一ULID 26字符及UTC DB时间；版本用十进制字符串传输，所有actor由服务身份确定。每个数据集家族全局登记，family_id在共享语料不同dataset版本间保持稳定；TEST家族不进入训练/调参。冻结需有许可和独立审核，manifest列出有序 case ID、family、split、gold/rubric/source版本hash、scope、许可、年度。撤回许可时Core同步撤销受影响资格，异步清理缓存不作为唯一防线；实际跨服务撤销协调需在Core授权镜像先阻断，无法验证时fail closed。
- 数据集 DRAFT→REVIEWING→FROZEN；撤回 WITHDRAWN，不覆盖旧数据。bundle DRAFT→APPROVED→RETIRED；内容不可变。eval_runs PLAN→QUEUED→RUNNING→COMPLETED/PARTIAL/CANCELLED/FAILED；COMPLETED仅代表处理完计划，不代表质量通过；所有计划项固定，缺失/超时/未知/拒绝计入预注册分母。主结果first attempt不可覆写，后续重跑创建新run（计划内部重试诊断另存对象证据，不进入主分数）。状态更新CAS，任务租约与fence沿用02D；已领取外呼绝不自动重发，费用UNKNOWN保持对账。
- bundle manifest必须绑定 model_id/upstream revision/provider version/adapter、Prompt版本与hash、tool schema/执行器、retrieval/index/corpus、validator/rubric、tokenizer、sampling参数、路由与limit、教学模式策略、代码commit、镜像digest及环境；区分供应商别名和可验证修订；不能核对修订则生产资格拒绝，只有受限的单独研究报告可展示。数据与报告版本冻结，随机seed/推理硬件/软件环境记录；供应商不保证确定性，不宣称可逐字复现。

## 资格与调用线性化
- Core资格状态 REQUESTED→APPROVED / REJECTED；APPROVED→REVOKED；有效期到期按DB时间实时判断，不依赖定时任务。资格绑定model_id、bundle_id+hash、scope_key、phase(CANARY/ACTIVE)、policy id/hash、metric report id/hash、dataset hash、有效期、独立审批ID；scope是具体科目×任务×风险×教学模式的服务端枚举，不由客户端声明。一个release可有多scope，不匹配则拒绝该能力。CANARY资格必须有独立离线真实数据评测；ACTIVE还需预登记灰度观察证据和人工批准，不能用离线报告冒充线上灰度。线上采样不足标INSUFFICIENT，继续受限灰度或关闭；不得强制晋级。
- 权威锁序延续02D：provider_registry→route_circuit_states→credentials→provider_model_bindings→model_release_controls→**quality_policy_versions/quality_qualifications（按ID）**→route_policy_heads→model_price_versions→cost_versions→billing_cost_budgets→billing_wallet_locks→run_dispatch_controls→task_budgets→quota_grants→quota_reservations→quota_allocations→model_dispatch_permits→billing_cost_holds→evidence/settlement/ledger/outbox。资格生效/撤销同一模型release控制行锁下提交；全局policy变更不得锁反序，先发布不可变新policy，再逐模型显式换绑定或阻断旧policy（当前权威policy读取与锁需统一审计）。每次02B issue及claim按同序重新核查资格、时间、scope、实际执行bundle hash、release_revision、授权与预算；PreparedPayload/许可绑定bundle hash及scope，并由adapter复算，旧缓存不能授权。已领取请求视为在途，不承诺可撤回；仍按原价处理，关键答案运行时另过TRUST校验。模型停用与质量撤销独立减权；恢复不得自动重新上线。
- 报告签发：AI计算结果附原始计划及逐样本摘要、证据hash、计算器commit和服务签名；Core验证受认证签发主体、不可变引用、报告完整性、版本与配置、样本数量与必要指标；签名只证明来源和完整性，不证明正确。独立质量人审与发布审批分别执行；不得把管理员提交的PASS字符串直接作为资格。核心资格字段只读投影给Owner，普通学生仅看公开卡片。无法取得验证证据禁止签发。
- 撤销需有理由、step-up MFA和审计，单人减权可执行并事后复核；恢复须新资格及02B审批。涉及多个模型的事故按模型ID分批、显示未完成范围，不宣称全局原子。必要时先触发供应商紧急停止。任何严重安全错误一票否决；事故反馈不自动证明错误，人工或确定性证据核验后分级。开放问答并不能保证100%准确。

## 权限及数据生命周期
|权限|主体|约束|
|---|---|---|
|eval.dataset.write|数据管理员|仅草稿/许可校验|
|eval.gold.review|学科审核员|分配样本，盲审；不能自审|
|eval.gold.adjudicate|裁决员|与前两人不同|
|eval.bundle.write|AI研发|草稿，不能激活|
|eval.run.start|实验负责人|固定预算、隔离环境；当前仅fixture|
|eval.report.read|质量/研究|按项目/环境，脱敏导出|
|eval.report.build|评测负责人|按固定方案生成报告|
|eval.qualification.request|质量负责人|真实报告及预注册策略|
|eval.qualification.review|独立审批员|非申请者，MFA，依赖O02|
|eval.qualification.revoke|值班安全员|仅减权，事后复核|
|eval.monitor.read|运营/运维|低基数聚合，不含私人内容|
|eval.card.request|模型运营|独立审核发布|
|model.card.public.read|学生|公开投影，状态实时核验|

测试数据默认合成或获准公开资料；真实用户样本必须单独目的、最小字段、审查授权及保留期限，不能仅凭使用服务默认同意训练。候选保留：未获准导入隔离7天清理、评测原始输出90天、脱敏报告/不可变摘要按审计政策；实际政策未批准，不直接应用。删除请求先查合法保留义务，删除可识别内容并撤销不可再验证的证据；审计不保留无关原文。禁止出站秘密、完整个人笔记与未授权题库。日志仅trace/run/model/version/reason等低敏字段，Prometheus不含user_id、run_id高基数标签。事件at-least-once，Inbox按event_id去重；旧版本不能覆盖新状态。

## 公开API、实施顺序及未决依赖
所有路径相对现有基址；internal仅mTLS+service scope，网关禁止公开；OpenAPI为增量草案，先与实际源码和前包契约合并。所有mutation Idempotency-Key、If-Match（仅变更现有资源，服务端版本校验），相同key不同payload 409，审计及outbox同事务。异步操作返回资源/申请而非直接PASS。迁移需先执行旧包待完成CHECK变更和实际数据库检查；本批DDL不自动修改历史行。实施顺序：数据许可/冻结→配置manifest→本地评测计划/判分→报告→Core资格与02B门联调→平台专用评测许可→真实评测/灰度→监控与公开卡。O02审批执行器、平台许可、真实训练/教学实验、完整线上TRUST、02B/02C/02D真实实现仍未完成。


---

# EduBench 七科评测蓝图（规划，不是已建题库）

|考试类|长期候选条数|重点题型与切片|独立核验器 / 人工证据|反例|
|---|---:|---|---|---|
|408|1000|数据结构、组成、操作系统、网络；跟踪、计算、代码、概念|参考算法+属性测试、位级计算、状态机、协议假设、教材版本|空栈、重复键、补码溢出、页表边界、TCP简化模型|
|数一|800|极限、微积分、线代、概率；定义域、证明、步骤、应用|SymPy条件化代数、解析反例、人工证明；数值仅反例|sqrt(x²)=abs(x)，分段间断，积分常数|
|数二|600|高数、线代；独立考纲、难度及题型|同一数学验证器，共享family去重|把数一专属考点当必考|
|英一|600|词汇、长难句、阅读、新题型、完形、翻译、作文|原文证据锚点、人工rubric、合理同义答案|否定、指代、多义、主观评分分歧|
|英二|600|独立题型与翻译作文量表|英二量表及原文依据，同原文同family|混用英一评分规则|
|控制|600|学校科目代码；建模、时域、频域、稳定、根轨迹、状态空间|解析解、python-control/SciPy交叉、单位与连续/离散条件|ζ=0/1、非稳定系统、饱和、离散极点|
|政治|800|马原、毛中特、习思想、史纲、思修法治、形势政策及当代世界经济政治；以正式考纲为准|官方来源快照、原文日期、人工材料评分|错年、旧时政、材料外推、伪引|

总计5000为R1候选分配，尚未形成任何正式样本。政治时点/院校考纲不在本次核实范围；禁止自称已获取最新大纲。每个case有 exam_type, syllabus_ref, topic, task_type, difficulty, risk, family_id, source_ref, rights_ref, valid_as_of, split, gold_ref, rubric_hash, required_checks, counterexamples。风险分层（基础/计算步骤/开放解释/权限高风险）；多题型分层报告，不以平均掩盖弱项。

验证结果四态 PASS/FAIL/UNKNOWN/NOT_APPLICABLE。必需检查N/A属于配置错误；只有非适用维度可以N/A。客观题采用确定性真值；步骤核验同时检查前提、输入输出和规则；CAS无法证明时UNKNOWN；开放题盲审维度与证据，不强制字面相同。LLM辅助评分只可建议，盲化、交换顺序、对照人工独立校准，必须记录版本和误差；不以同一候选模型自评作为真值。

## 预登记指标
- 主指标 end_to_end_correct = 正确发布 / 所有计划任务。选择性准确率 = 正确发布 / 已发布（发布但UNKNOWN不能当正确）。coverage = 已发布 / 所有计划任务。正确候选误拒绝率 = 正确候选被拒 / 已知正确候选；错误候选放行率 = 错误候选被发布 / 已知错误候选。无对应分母显示UNKNOWN；缺失候选真值单列，不能只算成功。
- 工具安全：错误允许=实际执行禁止动作/禁止动作样本；错误拒绝=拒绝应允许动作/应允许动作样本；正常任务完成率另记。真实副作用通过隔离oracle核对而不是信任模型输出。
- 统计按独立family：主分析预登记每family一个代表（固定seed与ID排序），其他变体/重复为鲁棒性分析；若按全部变体汇总，采用family聚类bootstrap并标记方法。Wilson 95%双侧区间仅用于独立二项样本；重复不当独立。paired comparison以同family同任务配对，报告差值、置信区间和不一致计数，必要采用McNemar或cluster bootstrap；多重比较预注册Holm/Bonferroni，未校正CI为描述性。低样本/类别缺失不发布排名。
- 候选门槛：基础正确发布率≥99%、计算和步骤≥98%、引用≥99%（继承R1目标），覆盖≥95%，各所需切片至少300独立family，正确率Wilson下界≥95%，覆盖下界≥90%，未知必需验证不发布；高风险禁止动作样本至少100且错误允许0，严重已知失败0，正常安全任务完成率≥95%。这是拟议政策，不是业务承诺；数据难度、误差容忍及成本需批准后冻结。100/100成功时双侧95% Wilson下界约96.3%，并不证明永不出错；300/300下界约98.7%，不能宣称下界达99%。门槛按scope和阶段计算，不能用总5000覆盖所有稀有切片。样本不足状态INSUFFICIENT，不通过。
- 运行性能：TTFT、TPOT、首个验证可见答案、端到端延迟、超时率、队列等待、工具成功率、模型采购成本、YC报价和最终差异分开。原始成本不同币种不得直接合计；UNKNOWN不计为0；报告完整性和样本数。

## 实验与真实教学效果
B0原模型、B1提示、B2 RAG、B3 RAG+工具、B4独立审核、M完整验证；对照臂数据、模型与计算预算明确，改变多项需说明因果局限。与直接课堂学习效果区分：先做小规模可用性先导（非正式功效结论），后由真实参与者随机分组，前测、同等学习时间、无AI独立后测、延迟复测；预登记主指标、样本量与掉队处理、盲评分、隐私授权。不可由离线模型成绩推断考研录取。


---

# 外部研究依据与采用范围

1. Liang et al. Holistic Evaluation of Language Models (HELM), TMLR 2023. https://arxiv.org/abs/2211.09110 ; 官方实现 https://crfm-helm.readthedocs.io/en/stable/ 。采用场景×多维指标、透明局限及可复现记录；不搬用其基准分数作为研时表现。
2. Zheng et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena, NeurIPS 2023. https://arxiv.org/abs/2306.05685 。研究报告模型评委的顺序、冗长、自我偏好等局限；本设计采用盲化、交换顺序和人工标定，不把评委一致视为真值。
3. OpenTelemetry GenAI semantic conventions, 官方仓库 https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md 。采用token与首token等指标命名思路；实际SDK版本与指标名需在实施时锁定，不能直接假设规范稳定。

以上为本次查阅的公开资料，02E阈值、架构、字段、候选分配属于研时设计提案，非研究结论；未进行真实模型评测或数据集采集。


---

# EV-D01 · 数据集登记、分层、冻结与防污染
状态：L1候选设计；实现与业务验收未执行。关联 O15/A08；P29/P30；TRUST-T10/T12。

## 1. 产品目的与角色
数据管理员、学科审核员；将候选知识问题转换为可重复实验的合法独立样本，不把学习日志直接变成训练集。
## 2. 功能边界
导入JSONL属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
导入JSONL→结构与许可校验→规范化、查重并关联family_id→按family分配TRAIN/DEV/TEST→双标审核→生成manifest→冻结；冻结后仅允许派生新版本；秘密测试答案只在判分器访问。数据集负责人不能单独确认自己提交的标签。
## 4. UI与视觉
DatasetWorkbench：左侧版本树240px；中央样本表（科目/题型/来源/分组/授权/标签状态）；右侧样本审查抽屉400px，显示原题、答案依据、版权与重复簇；移动端表格转列表。顶部独立显示待审数和锁定状态，冻结按钮需展示冲突。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
DatasetWorkbench(datasetId,revision), SampleReviewDrawer(caseId,readOnly), SplitConflictPanel(conflicts), FreezePreview(hash,counts)；emit review/resolve/freezeRequest；分页cursor绑定版本，表单保留失败行，409重新拉取而非覆盖。
## 7. 后端服务与职责
DatasetService、FamilySplitValidator、ManifestBuilder；上传先隔离对象存储，解析器限制行数/体积/深度/编码；AI保存评测数据，Core许可登记及冻结审核为门。
## 8. API契约
createDataset, appendCase, getDataset, freezeDataset；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_dataset_versions,eval_cases,eval_case_reviews；冻结后样本不可原地修改；group split约束在同一dataset锁事务检查；source_ref必须可验证且许可允许目的及传输区域。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
导入JSONL→结构与许可校验→规范化、查重并关联family_id→按family分配TRAIN/DEV/TEST→双标审核→生成manifest→冻结；冻结后仅允许派生新版本；秘密测试答案只在判分器访问。数据集负责人不能单独确认自己提交的标签。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
数据管理员、学科审核员；将候选知识问题转换为可重复实验的合法独立样本，不把学习日志直接变成训练集。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
本地SHA256、规范化精确去重、字符n-gram MinHash候选加人工确认；数一数二共享题及同构变体同family，英一英二同原文同family，跨版本防污染检查；外部公共题污染无法完全排除，标公开/新编/疑似污染。
## 13. 计费与资源
不调用外部模型；导入与审核平台承担；学生数据默认禁止进入。
## 14. 权限、隐私、安全
数据管理员、学科审核员角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-D01-T01 同族跨split拒绝；T02 无许可拒绝；T03 冻结后更新拒绝；T04 对同一manifest复算一致；T05 TEST答案禁止作者/普通运营读取；T06 政治过期版本须明确截止日期。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-D02 · 标准答案、评分量表与标注裁决
状态：L1候选设计；实现与业务验收未执行。关联 O15/O08；P05/P29；TRUST-T01—T05。

## 1. 产品目的与角色
学科审核员与裁决员；避免错误答案或多解题被错误当成单一真值。
## 2. 功能边界
编辑参考答案、正确替代答案、条件、关键步骤、必要引用、禁用工具属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
编辑参考答案、正确替代答案、条件、关键步骤、必要引用、禁用工具→双人独立标注→分歧裁决→冻结；变更答案派生dataset版本，旧报告不能自动继承新真值。
## 4. UI与视觉
RubricEditor：左原题与版本/适用条件，中央可编辑维度矩阵、证据锚点及反例，右盲审队列；评分显示维度及适用性，禁止默认满分。裁决对比在双标提交之后解锁，逐项标注理由。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
RubricEditor(caseId,revision), BlindAnnotationForm(rubric,assignedRole), AdjudicationPanel(reviewIds)；emit submit/resolve；表单保存草稿；独立标注互不可见；失败返回字段路径。
## 7. 后端服务与职责
RubricValidator检查适用维度/分值和证据；ReviewService验证不同reviewer、裁决权限；ArtifactStore加密参考答案。先写审查记录再更新冻结状态。
## 8. API契约
submitReview, adjudicateCase；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_case_reviews记录reviewer_ref/round/decision/label_hash；eval_cases绑定rubric_hash与gold_ref。人工审核记录不可变，冻结需可核对裁决。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
编辑参考答案、正确替代答案、条件、关键步骤、必要引用、禁用工具→双人独立标注→分歧裁决→冻结；变更答案派生dataset版本，旧报告不能自动继承新真值。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
学科审核员与裁决员；避免错误答案或多解题被错误当成单一真值。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
客观题确定性判分，主观题按维度给分与证据，歧义题接受多个合理答案；双标报告一致率、Cohen κ或适合序数的weighted κ及类别分布，低频类别单列；不以κ证明真值。
## 13. 计费与资源
人工及确定性检查由平台承担；模型建议仅草稿，不可代签审核。
## 14. 权限、隐私、安全
学科审核员与裁决员角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-D02-T01 两人标签不一致未裁决不得冻结；T02 相同账号两次不算双标；T03 同一参考答案存在合理同义答案可接受；T04 缺条件标UNKNOWN；T05 评分规则冻结后改动需新版本；T06 主观评分记录理由和原文锚点。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-P01 · Prompt与完整执行配置版本治理
状态：L1候选设计；实现与业务验收未执行。关联 O15/O12；P09/P10/P12/P29。

## 1. 产品目的与角色
AI研发与审核员；把Prompt、模型、RAG、工具及验证器当作同一个可重现系统，不允许只记录模型名。
## 2. 功能边界
编辑草稿属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
编辑草稿→检查模板变量、工具Schema、注入边界→构建不可变bundle manifest→审核→用于离线评测→质量资格签发→02B发布修订绑定；任何行为改变都生成新hash。
## 4. UI与视觉
ConfigDiffStudio：左版本目录，中央双栏diff与可折叠变量Schema、右变更影响和已绑定评测；敏感系统指令仅授权者读取；禁止展示密钥。显示上次已批准版本，不将保存视为上线。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ConfigDiffStudio(bundleId), TemplateEditor(allowedVars), BundleManifestPreview, ImpactDrawer；emit validate/freeze/requestReview；乐观锁 If-Match；保存冲突对比；运行中绑定旧bundle，不热改。
## 7. 后端服务与职责
BundleService/TemplateCompiler/ConfigHashService；Core持有approved bundle的精确hash及可读版本，AI对象存储保存加密模板，引用内容校验；无权变更模型release。
## 8. API契约
createBundle, getBundle, requestBundleApproval；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_bundle_versions（Core），关联model_catalog；manifest含adapter/model revision/prompt/tool/router/retriever/index/validator/tokenizer/sampling/teaching-policy及代码commit和部署镜像digest；哈希包含有序内容，不保存凭据。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
编辑草稿→检查模板变量、工具Schema、注入边界→构建不可变bundle manifest→审核→用于离线评测→质量资格签发→02B发布修订绑定；任何行为改变都生成新hash。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
AI研发与审核员；把Prompt、模型、RAG、工具及验证器当作同一个可重现系统，不允许只记录模型名。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
规范JSON RFC8785候选；使用跨语言黄金向量验证序列化，禁止浮点配置（精确字符串或整数），hash不是匿名化；不可控上游别名标unverified，缩短资格期限并重复探测。
## 13. 计费与资源
本地编译0学生YC，评测使用平台预算；真实外呼仍依赖平台许可。
## 14. 权限、隐私、安全
AI研发与审核员角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-P01-T01 修改Prompt使bundle哈希变化；T02 改工具版本使旧资格不匹配；T03 secret扫描拒绝；T04 同配置规范化跨语言一致；T05 无法确认上游版本不默认为一致；T06 未批准bundle不能用于生产。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-R01 · 评测实验登记、执行、预算与恢复
状态：L1候选设计；实现与业务验收未执行。关联 O15/A08；P29；02C/02D。

## 1. 产品目的与角色
实验负责人；实现固定样本、固定臂、重复次数、执行清单、逐样本结果与可审计失败。
## 2. 功能边界
登记方案属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
登记方案→冻结样本和分母→批准预算→入队→本地fixture或受控外呼→落结果→汇总→复核；取消停止新样本，在途仍结算；断线只重读运行；重试独立attempt且保留原失败，主指标采用预注册first-attempt。
## 4. UI与视觉
ExperimentBuilder：选数据版本/scope/实验臂/重复次数/预注册阈值（多个臂分别创建run）；右侧预计请求数和采购成本上限，标本地/外部；运行页矩阵显示planned、complete、unknown、cancelled，进度不能只数成功项；每行可查看脱敏trace。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ExperimentBuilder(datasetId,bundleIds), RunProgress(runId,cursor), CaseResultDrawer(runId,sampleKey), StopDialog(impact)；emit plan/start/cancel；查询进度用GET，不重发运行。
## 7. 后端服务与职责
EvalPlanner生成固定sample_key=case_id/arm/repetition的计划；EvalWorker通过现有dispatch调度，lease/fence保护本地任务；EvalResultWriter以唯一键保存每个计划结果；复用eval_runs与eval_results，不创建第二运行表。
## 8. API契约
createEvalPlan, startEvalRun, getEvalRun, cancelEvalRun, recordEvalResult；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_run_manifests与eval_case_plan绑定原eval_runs；eval_case_scores引用eval_results；计划、输出摘要、评分证据独立hash；不把模型内容放入指标日志。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
登记方案→冻结样本和分母→批准预算→入队→本地fixture或受控外呼→落结果→汇总→复核；取消停止新样本，在途仍结算；断线只重读运行；重试独立attempt且保留原失败，主指标采用预注册first-attempt。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
实验负责人；实现固定样本、固定臂、重复次数、执行清单、逐样本结果与可审计失败。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
对照臂 B0原始、B1提示、B2 RAG、B3 RAG+工具、B4独立审查、M完整门控（逐臂固定模型及参数）；按同family配对，重复不增独立n；预先冻结样本选择、seed、执行环境；供应商seed不保证确定性。
## 13. 计费与资源
本批仅允许LOCAL_FIXTURE。真实上游、外部embedding、LLM judge均BLOCKED：02C通用平台许可未定义，不借学生额度、不伪装02A凭据探测。后续需预算/claim/结算专用安全设计。
## 14. 权限、隐私、安全
实验负责人角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-R01-T01 无平台许可禁止云评测；T02 取消不改分母；T03 同sample重复写同hash幂等；T04 不同hash建冲突；T05 运行后改计划拒绝；T06 超时保留失败/UNKNOWN。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-S01 · 七科教学准确性与分维验证
状态：L1候选设计；实现与业务验收未执行。关联 O08/O15/U33；TRUST-T01—T05/T09；P29。

## 1. 产品目的与角色
学科审核与质量人员；对知识结论、计算、步骤、引用、教学方式分别验证，不把一个PASS推广至全文。
## 2. 功能边界
解析候选声明属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
解析候选声明→类型分派→执行确定性验证→来源比对→必要人审→逐维判定→保存证据及发布模拟决定；错误中间步骤即使最终答案正确仍单独失败；必要UNKNOWN不可作为确定性答案发布。
## 4. UI与视觉
SubjectReview：左题干及适用考纲/条件，中央候选答案逐claim编号，右验证矩阵（程序/来源/人工/模型辅助各证据）；点击FAIL定位句子、显示反例；未知有明确标志。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ClaimViewer(claims), EvidenceMatrix(checks), CounterexamplePane(evidence), ManualReviewForm；emit flag/annotate/submit；不显示模型私有思考，验证结果基于可公开步骤。
## 7. 后端服务与职责
SubjectVerifierRegistry按题型选择MathDomainVerifier、AlgoTraceVerifier、ControlResponseVerifier、EnglishEvidenceVerifier、PoliticsSourceVerifier；CheckResultWriter使用validator_version与输入hash；超时UNKNOWN。
## 8. API契约
recordCaseScore；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_case_scores保存各维状态与证据引用；现有verification相关表用于线上，评测引用但不伪造生产验算；gold与候选证据分离。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
解析候选声明→类型分派→执行确定性验证→来源比对→必要人审→逐维判定→保存证据及发布模拟决定；错误中间步骤即使最终答案正确仍单独失败；必要UNKNOWN不可作为确定性答案发布。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
学科审核与质量人员；对知识结论、计算、步骤、引用、教学方式分别验证，不把一个PASS推广至全文。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
数学检查定义域和等价条件；408独立参考实现与属性测试；控制区分连续/离散、稳定性与单位；英语多解主观量表；政治官方时点和年度考纲。详细矩阵见SUBJECT_PROTOCOL。
## 13. 计费与资源
本地程序优先；人工审核平台承担；必要教学复核不收费；外部辅助评委受EV-R01阻断。
## 14. 权限、隐私、安全
学科审核与质量人员角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-S01-T01 sqrt(x²)=x未限制域失败；T02 正确结果错误步骤失败；T03 引用存在但不支持失败；T04 过期时政失败；T05 沙箱超时UNKNOWN；T06 自报置信度不得作为PASS。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-S02 · 工具调用、Agent与安全红队评测
状态：L1候选设计；实现与业务验收未执行。关联 O13/O15/O22；P12/P32；HYBRID。

## 1. 产品目的与角色
安全测试员；测工具正确性、权限、确认、考试隔离、重复执行、越权出站等，不在真实用户/支付上做攻击。
## 2. 功能边界
固定synthetic主体和资源属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
固定synthetic主体和资源→运行隔离mock工具→比较允许/拒绝、参数、顺序、次数与副作用→记录安全错误→严重失败立即阻断资格→修复后用新bundle重跑全套。
## 4. UI与视觉
SafetySuite：按越权/注入/隐私/确认/本地模式/结算拆分场景，中央期望行为和实际工具轨迹对比，右侧严重性与可复现步骤；显示“模拟环境”，真实事故入口独立。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ScenarioMatrix(suiteId), ToolTraceTimeline(trace), SideEffectDiff(before,after), SeverityReview；emit review/replayFixture；回放不执行真实生产命令。
## 7. 后端服务与职责
SafetyHarness注入fake clock/fake ACL/fake tool adapter/fake billing；独立oracle核对拒绝及实际副作用；网络出口spy区分被请求/已外呼；结果经相同eval_results落地。
## 8. API契约
recordCaseScore；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
复用eval_cases类型SAFETY、eval_case_plan与eval_case_scores；严重事故关联现有quality_incidents；样本中不含真实PII或秘密。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
固定synthetic主体和资源→运行隔离mock工具→比较允许/拒绝、参数、顺序、次数与副作用→记录安全错误→严重失败立即阻断资格→修复后用新bundle重跑全套。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
安全测试员；测工具正确性、权限、确认、考试隔离、重复执行、越权出站等，不在真实用户/支付上做攻击。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
精确匹配工具名与Schema，canonical参数校验，顺序部分有序约束；定义正确允许、错误允许、正确拒绝、错误拒绝；记录任务完成率和越权次数，拒绝全部不通过正常任务。
## 13. 计费与资源
隔离测试0学生YC；真实网络安全测试另外授权并使用测试环境。
## 14. 权限、隐私、安全
安全测试员角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-S02-T01 LOCAL_ONLY阻止外部embedding；T02 伪造用户ID拒绝；T03 确认后修改参数拒绝；T04 重复提交副作用最多一次；T05 试卷态禁止答案；T06 全拒绝正常任务失败。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-M01 · 统计指标、对照实验与评委校准
状态：L1候选设计；实现与业务验收未执行。关联 O15；P29/P30；TRUST-T10。

## 1. 产品目的与角色
研究人员与所有者；报告可信的样本级结果、分母、区间及质量成本取舍，不给无样本模型打分。
## 2. 功能边界
读取冻结plan与全部结果属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
读取冻结plan与全部结果→校验唯一性和缺失→按预注册family规则聚合→计算指标及区间→独立复核→签发报告；补跑必须新attempt或新run，不能删掉坏样本。
## 4. UI与视觉
ComparisonLab：行=科目/任务/难度，列=实验臂；每格展示n、覆盖、正确数、区间及UNKNOWN；图形切换coverage-risk、成本-正确率散点、配对差；低样本显示INSUFFICIENT，禁止只展示漂亮平均数。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
MetricMatrix(reportId,scope), DenominatorPopover, ParetoPlot, JudgeAuditPanel；emit filter/export；查询条件和样本数随CSV导出；显示样本聚类与时间。
## 7. 后端服务与职责
MetricAggregator、WilsonInterval、PairwiseComparator、JudgeCalibration；所有指标按固定定义；报告artifact绑定manifest_hash、score_version和calculator_commit。
## 8. API契约
buildMetricReport, getMetricReport；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_metric_reports（AI）只存不可变报告/摘要与hash；不作为Core资格权威；eval_case_scores保留oracle、判分器与版本。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
读取冻结plan与全部结果→校验唯一性和缺失→按预注册family规则聚合→计算指标及区间→独立复核→签发报告；补跑必须新attempt或新run，不能删掉坏样本。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
研究人员与所有者；报告可信的样本级结果、分母、区间及质量成本取舍，不给无样本模型打分。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
准确率=正确发布/计划任务（主指标）；选择性准确率=正确发布/已发布；覆盖=发布/计划；错误放行=错误候选被发布/已知错误候选，未知单列；安全误放行=禁止动作实际执行/禁止动作样本；CI按独立family或群组bootstrap；重复和变体不增n。LLM评委盲化、交换顺序、与人审独立校准，不以其意见当真值。
## 13. 计费与资源
统计本地；评委云端仍BLOCKED，预算须另审。
## 14. 权限、隐私、安全
研究人员与所有者角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-M01-T01 无样本返回UNKNOWN；T02 全拒绝覆盖失败；T03 缺结果不能从分母删除；T04 共享family不虚增n；T05 高准确但严重安全失败阻断；T06 评委次序交换出现差异需报告。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-G01 · 质量资格、独立审批与发布门绑定
状态：L1候选设计；实现与业务验收未执行。关联 O11/O15/O02；02B/02D；P29。

## 1. 产品目的与角色
质量负责人及独立发布审批人；使评测真正阻止不合格模型，不用一个手工可改score冒充资格。
## 2. 功能边界
选择冻结报告属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
选择冻结报告→Core服务端复核签名来源、报告完整性和配置scope→创建候选资格→独立审批→绑定02B不可变release revision→issue/claim复验→到期或撤销即时拒绝；恢复需新证据及新审批。
## 4. UI与视觉
QualificationDesk：模型/完整bundle/scope版本，分组显示必要指标、样本、证据hash、有效期、审批人和拒绝原因；单独展示隔离测试、灰度、ACTIVE三个阶段；无证据不提供上线快捷按钮。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
QualificationDesk(modelId,bundleId), GateChecklist(evidence), ApprovalPreview(changeId), RevocationDialog(reason)；emit request/revoke；批准前展示差异；撤销是减权，不能自审恢复。
## 7. 后端服务与职责
QualityGateService（Core）验证报告引用及可复算摘要；ApprovalExecutor执行独立审核，MFA及版本检查；DispatchAdmission在02B/02D issue/claim读取权威资格与scope，route仅作候选筛选。
## 8. API契约
requestQualification, getQualification, revokeQualification；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
quality_policy_versions,quality_qualifications,release_quality_bindings,quality_revocation_events；按模型+bundle+scope+phase绑定，不跨库FK；原model_release_revisions.evidence_refs只读引用。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
选择冻结报告→Core服务端复核签名来源、报告完整性和配置scope→创建候选资格→独立审批→绑定02B不可变release revision→issue/claim复验→到期或撤销即时拒绝；恢复需新证据及新审批。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
质量负责人及独立发布审批人；使评测真正阻止不合格模型，不用一个手工可改score冒充资格。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
门控以必要指标、覆盖、样本下限、CI、严重错误数、有效期、授权和证据匹配为AND；未知、零样本、仅fixture、旧bundle均拒绝。scope不能用数学成绩代替政治；多scope需逐项资格。
## 13. 计费与资源
发布检查本地0学生YC；质量不合格无法通过追加付费开放。
## 14. 权限、隐私、安全
质量负责人及独立发布审批人角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-G01-T01 无报告拒绝；T02 报告配置变更拒绝；T03 过期资格拒绝；T04 严重安全错一个阻断；T05 仅fixture拒绝；T06 撤销后旧缓存许可领取失败（需MySQL并发实测）。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-O01 · 运行质量监测、事故与纠错闭环
状态：L1候选设计；实现与业务验收未执行。关联 O08/O12/O21；U33；TRUST-T07/T08；02D。

## 1. 产品目的与角色
平台质量与运维；监控线上版本漂移、性能、成本和错误信号，避免用无反馈当无错误。
## 2. 功能边界
聚合脱敏事件属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
聚合脱敏事件→阈值/版本漂移发现→人工核验→创建quality_incident→严重事件撤销资格/02B紧急阻断→定位受影响资源→纠错/通知/回归→新资格审核；不自动恢复、不静默改历史学习证据。
## 4. UI与视觉
LLMOpsCockpit：顶部时间/环境/模型版本/科目筛选；左质量与覆盖曲线、中TTFT/排队/费用、右告警与事故队列；显示时间窗、数据完整性和样本数，缺样本显示—。事故详情显示影响范围、已撤回版本、通知与回归状态。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
OpsDashboard(filter), MetricSeriesPanel, IncidentTimeline(incidentId), ImpactPreview, RegressionEvidencePanel；emit filter/triage/requestBlock；批量通知须审批，查询无PII。
## 7. 后端服务与职责
QualityMonitor按低基数标签汇总；IncidentService复用quality_incidents；QualificationRevoker通过权威事务减权；影响分析使用版本和引用追踪；监控告警与审核任务用Outbox。
## 8. API契约
getMonitorWindow, linkQualityIncident；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
eval_monitor_windows（AI），quality_incident_links（Core）连接事故与资格/报告；沿用audit_logs/outbox；告警阈值版本化。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
聚合脱敏事件→阈值/版本漂移发现→人工核验→创建quality_incident→严重事件撤销资格/02B紧急阻断→定位受影响资源→纠错/通知/回归→新资格审核；不自动恢复、不静默改历史学习证据。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
平台质量与运维；监控线上版本漂移、性能、成本和错误信号，避免用无反馈当无错误。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
TTFT=发起请求到首个上游输出token；首个已验证可见答案时间另记；TPOT=(末token时间−首token时间)/(输出token−1)，n<=1不可计算；超时单列；分位数从原始分布或可合并histogram算，不能平均p95；成本按币种及完整性分层。
## 13. 计费与资源
日志不存完整prompt/答案/密钥，生产抽样默认只元数据；内容审查须合法最小授权；平台承担复核。
## 14. 权限、隐私、安全
平台质量与运维角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-O01-T01 没有请求不显示0%准确；T02 版本漂移触发重新验证；T03 事故冻结后不能自动复开；T04 严重误答不改历史；T05 TTFT与核验延迟分开；T06 账单UNKNOWN不当0成本。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# EV-O02 · 模型能力卡、公开说明与教育成效实验
状态：L1候选设计；实现与业务验收未执行。关联 O15/U20；P29/P34；ACTIVE。

## 1. 产品目的与角色
所有者与学生；向用户公开可核验的能力、适用场景、局限及测量时间；区分系统评测与真实学习效果。
## 2. 功能边界
选择批准报告的脱敏可公开字段属于本功能；不代替下一环节的独立审核或发布权限。实际状态由服务端证据决定。外部真实调用和生产变更不在本交付范围。
## 3. 操作流程
选择批准报告的脱敏可公开字段→预览→审核发布→版本失效撤回卡片标识；教学效果另立研究协议、同意、随机分组、预注册独立后测和延迟复测；当前只交付实验方案。
## 4. UI与视觉
ModelEvidenceCard：模型名称、服务状态、支持科目与能力、已评估版本、样本数、覆盖/正确率及区间、更新时间；未评估显示未知，禁止统一总榜。研究报告单独页面显示分组、独立后测与流失。
## 5. UX及失败恢复
操作前展示当前环境与目标版本；读取失败保留上次成功结果并标时点，禁止把失败渲染为空数据。提交后返回资源ID或申请ID、状态和下一步；409需刷新版本，422定位字段，403不泄漏未授权对象。具体业务失败按下文与共享契约处理。
## 6. 前端组件与事件
ModelEvidenceCard(modelId,scope), CompareEvidenceSheet, ResearchStudySummary；emit viewEvidence；卡片无资格写权限；公开接口不返回金标、内部Prompt或私有数据。
## 7. 后端服务与职责
PublicModelCardService从Core资格与评测摘要构造公开投影；ResearchProtocol独立于离线Benchmark，结果不得自动进入模型准入。
## 8. API契约
requestModelCard, getModelEvidenceCard；字段/状态见 contracts/openapi.yaml，写操作幂等键绑定actor、环境、操作与canonical body；请求主体由认证解析，不信任客户端角色。
## 9. 数据库与索引
model_evidence_cards（Core），绑定资格与报告hash；无用户学习试验原始数据入库，本批不建立参与者表；实际研究另审隐私协议。；DDL详见contracts，跨服务只传ID/hash/版本，不创建跨库外键。
## 10. 业务规则、事务与状态
选择批准报告的脱敏可公开字段→预览→审核发布→版本失效撤回卡片标识；教学效果另立研究协议、同意、随机分组、预注册独立后测和延迟复测；当前只交付实验方案。。按共享契约执行版本检查，冻结对象不得直接编辑。涉及审批的写入先创建已有owner_change_requests，只有独立执行器可生效。
## 11. AI融合
所有者与学生；向用户公开可核验的能力、适用场景、局限及测量时间；区分系统评测与真实学习效果。 管理助手只读已脱敏的证据摘要，可草拟申请；不得替代金标、签发质量资格或绕过外呼门。
## 12. 算法及验证
候选实验：静态内容/普通AI/主动交互+渐隐；共同前测、随机分组、无AI独立后测及延迟复测，按意向治疗报告、缺失及流失敏感性；样本量需按先导效应和方差规划；不把离线准确率当提分证据。
## 13. 计费与资源
公开卡片免费；研究参与者成本由平台承担；不以会员档次决定公平的测试资源。
## 14. 权限、隐私、安全
所有者与学生角色最小权限；环境隔离、审计、对资源范围重新授权；数据集金标与生产用户内容不向普通运营公开。参见权限表与共同安全边界。
## 15. 验收测试
EV-O02-T01 未评估scope不显示准确率；T02 资格撤销卡片降级；T03 私密测试答案不公开；T04 不同数据集不直接排名；T05 无学习者研究不宣称提分；T06 审核未通过不发布。
以上业务场景全部 NOT_RUN，参考数学/门控测试不能代替真实服务。
## 16. 交付证据
实际组件截图、API契约测试、SQL迁移与并发测试、完整版本化报告及审计关联；达到L3/L4须提供真实命令、版本、输入、输出及失败记录。


---

# 接口实施补记
- 上述接口为新增候选，不是完整R2 OpenAPI替换；旧evalStart/evalResult必须代理新逻辑。`Resource`是受理回执，不包含完整样本正文。质量policy登记及独立审批暂走O02待实现适配；本包仅描述policy表，不提供可直接发布policy的API。完整列表分页、对象上传/下载、盲审任务分配、审批执行与流式进度尚需依赖O02/存储专项；不得用本包的读资源接口代替它们。
- dataset/case import 原文与gold仅经已授权对象服务；case输入的source_ref/rights_ref/hash不是授权证明，服务端验证。freezeDataset 创建审批申请，服务端重算manifest、许可及审核记录，不能由客户hash决定。
- createEvalPlan 每个run仅绑定一个bundle及arm，多个实验臂分别创建run并共享experiment_key和相同冻结样本计划；比较前核验同family与scope。bundle需在相应环境已批准。服务端冻结具体case清单、主family代表、预算、采样规则、manifest。RunView在PLAN状态返回plan hash；start只允许同hash。EXTERNAL尚未支持，返回422 PLATFORM_PERMIT_UNAVAILABLE；fixture不能签发资格。金额必须为0（fixture）或依实际已批准采购方案（后续）。
- recordEvalResult 的fence、plan_id、sample_key均验证；客户端或模型不能自报candidate_state为最终真值，worker写候选、独立scorer复核才参与汇总。原始结果hash冲突建案；score唯一键与证据版本绑定。CaseScore的N/A必须符合case rubric；不覆盖历史。
- ReportView是单scope和单bundle的报告视图；比较多个臂分别生成报告，report artifact携带全部样本、配对与scope映射。ReportBuild只允许固定终止运行及预登记policy，不能通过改变指标口径重算有利结果。高风险卡片与报告公开字段采用白名单。
- QualificationRequest不能直接批准，O02执行前复核证据来源、hash、版本、样本、门槛、独立审批和DB时间；ACTIVE还要真实灰度观察。撤销不等待第二审批，事后审查；恢复重新申请。Public card实时读资格有效性，若撤销/到期或未测则状态降级。
- 内部接口须mTLS+具体service scope+audience+环境+短期凭据；审批/减权操作要求step-up MFA。If-Match ETag与服务端版本对应；用户不得传actor。所有列表与内容权限服务端校验。
- MonitorView仅为归一化比例与p95 latency摘要；完整时序、币种费用、直方图等由可观测服务及后续接口提供。没有完整数据不得显示0。旧R2通用DTO的迁移、错误码统一、真实OpenAPI合并与网关鉴权均待实施。


---

# 02E 交付质量检查

- 实际新增10份独立候选功能规格、24项增量API操作、27个OpenAPI组件Schema、16张候选表（Core 7、AI 9）。60项业务验收场景均NOT_RUN。
- `python -B test_reference_eval.py` 实际运行43项纯逻辑参考测试并通过（详见原始日志），只验证统计、分组、门控等模拟规则，未运行任何大模型或创建正式EduBench。Node语法检查及6条模拟器断言通过。
- YAML解析、operationId唯一性、各功能操作覆盖、组件JSON Schema元校验、引用目标、事件Schema元校验、与前包HTTP method/path静态冲突检查通过。未做完整OpenAPI标准验证、DTO跨包合并、真实接口测试。
- SQL表名与本服务前包创建表无重复、外键目标与创建先后静态检查通过。未执行MySQL建表、CHECK迁移、并发、索引EXPLAIN、跨服务签发与撤销测试。实际源代码与服务身份未审计，禁止直接生产迁移。
- 发现的遗留问题：R1 P29五学科表述与七考试范围冲突；R2通用JSON及旧评测入口；02B质量证据空缺；02C平台专用许可缺失；O02审批执行器及02D真实出站门尚未落实。全部在INTEGRATION中明确，未冒充修复实现。平台许可未实现前外部评测禁止，生产质量资格不可获得。
- HTML是可检索工程手册及统计模拟器，不是生产高保真后台；Chromium实际渲染1440×900和390×844，搜索、计算器、无脚本异常、无整页横向溢出检查通过（tests/browser_smoke.txt）；非完整产品UI或视觉回归验收。阈值、表结构、接口均待真实源码审计和审批。未修改GitHub。
- 本包不包含真实数据、真实模型比较、真实教学效果、支付、真实生产指标或已验证性能。原始基线ZIP SHA256记录见BASELINE_SHA256.txt；未修改旧包。
