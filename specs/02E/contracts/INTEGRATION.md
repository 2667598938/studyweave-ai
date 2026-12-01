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
