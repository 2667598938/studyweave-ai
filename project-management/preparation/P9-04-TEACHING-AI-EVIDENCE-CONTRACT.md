# P9-04 · 教学AI、独立检验及证据工程候选
2026-12-04。仅静态准备，不新增产品、不启用模型或正式题、不实施、不关闭门禁。原20教学规则及10 R11动作逐行保留于 P9-04-TEACHING-POLICY-ACTION-TRACE.csv（a304547fa933b0f8790a04801adf95f83dbfd358，blob e34a44dfe05b49791602ae4c1a2d961f2c063344），均NOT_RUN，原10动作RESEARCH_ONLY_NOT_AUTHORIZED不变。
来源：LEARN03签核 bbae415880d98213ef43549106aa494c3e77d8d3；LEARN03-policy-matrix.csv c708ca8dcaac72690bf060fe248ef8fb6dd85f4d；R11 ai-contracts.csv 004b353acb686f463bd737be3a9a94f31d8f714d；03F openapi.yaml 9481c2a8f5e81c2a47b215b352ac46cb12a03186、core_additive.sql a52a79172629cfaca1ab0074c9114bd867a61d2f；S5/14 01443576f717659a730cb36adba52039e2bd9fbe、S5/20 0ee83638a5452fdbd6dad6c48673a37f90a8d8a4；R2 DDL/API及P9-02/03来源。
## 1. 唯一权威与版本
|现有实体|保留职责|候选冲突及冻结门|
|---|---|---|
|learning_sessions（user, knowledge_version, mode, stage, state, version, progress_json）|主动学习会话及合法检查点；本人预测、实际步骤和源回执|不把教学产物state当学习完成；旧progress_json实际字段和CAS约束需兼容审查；独立考试权威不在普通会话|
|sw_teaching_policy_versions/heads（scope_key,revision唯一；policy_hash、qualification_ref、sandbox_only；head epoch/version）|当前合格教学策略，版本不可变、范围独立|正式版本要求02E质量资格，sandbox_only不升格；Owner回滚仍核当前权利/安全，不回写成绩|
|sw_teaching_deliveries（principal_id,request_key唯一；request_hash、policy_id/epoch、task/obligations hash、snapshot_ref）|生成、验证、受控交付状态及回执|RELEASED必须有draft_ref/hash、receipt_manifest_hash、artifact_ref/hash及released_at；旧状态非永久阅读许可；S5补security_snapshot_ref/exam_epoch/dependency_manifest/render_hash/qualification_ref|
|sw_teaching_incident_impacts（incident_id,delivery_id PK）|交付事故影响、阻断、通知、复核；S5补受影响修订/依赖/纠错引用|源纠错与通知分别真实完成；不得删原事实以掩盖错误|
|principal_security_heads候选（user_id,environment；authz/consent/exam/memory epoch）|当前授权和考试锁、撤权线性化|原权威安全事务需全局锁图及双连接验证；snapshot仅快照，不等当前授权|
|learning_attempts、attempt_exposure_events、attempt_grading_revisions、attempt_evidence_revisions|原答、实际曝光、评分修订及独立证据|旧correct/score仅当前评分兼容投影；未知/待评/争议/失效分离；不凭AI标签或旧H0字段推断未曝光|
|mastery_states、review_cards/review_events|按合格证据计算及复习源due|评分/曝光变化同事务更新证据generation；算法仅候选，按输入generation/hash CAS；不得由观看/时长/提示正确推断掌握；BKT与FSRS分开|
## 2. 既有03F接口整合边界
createTeachingDelivery/readTeachingDelivery；submitTeachingDraft；readTeachingCitation；scheduleTeachingCheck/recordTeachingCheck；decideTeachingDelivery；cancelTeachingDelivery/reportTeachingDelivery；restrictTeachingIncident；createTeachingPolicy/publishTeachingPolicy，均沿原03F 12操作及实际路径。普通已审精讲不必须调用模型。主动AI任务经D14计量授权，当前角色、范围、考试锁、源用途许可和预算→固定输入及义务快照→同key同hash去重→草稿仅在隔离验证域→独立检查回执→Core真实决定→交付前再次核当前主体、权限epoch、考试、来源、合格策略及render hash；缺失/冲突明确REJECTED/ABSTAINED/BLOCKED或UNKNOWN按原语义。原03F实体没有通用UNKNOWN终态，不强塞；结合S5操作回执查询原请求，未经确认不显示为失败/已完成。只允许真实可核分段交付，不为“流式体验”提前放未核答案。已交付后读取、引用、重连、导出同样重验；撤回后阻新读并跟踪合法清理。
原03F delivery.state为CREATED/VERIFYING/RELEASED/REJECTED/ABSTAINED/BLOCKED/CANCELLED/EXPIRED/WITHDRAWN。取消与执行成本正交，迟到结果不代表仍可交付；唯一execution身份真实结算不重扣。普通免费、主动智能实际/等效YC、Owner工作AI个人扣0及实际成本统计沿D14，不在P9改变费率。生成/验证/发布动作不等正式知识库写入；公共内容需O05、来源、独审和实际发布权威。
## 3. 提示、考试、复测
H0独立、H1/H2/H3逐级辅助按原产品规则及实际泄露；旧H0–H4先对照实际帮助语义，未知不得强转。先记录实际交付前的曝光许可/尝试，响应未知不能当未曝光；H1实质泄题应阻交付，若实际泄露记录真实较高帮助与事故；不能靠客户端标签覆盖。原尝试绑定题版本、题族、适用范围、曝光/评分修订。考试或独立锁生效时跨全局AI、检索、实验、通知、媒体、可访问文本、导出、历史/缓存、SSE均禁止解题泄露；必要技术支持不解题。退出预览无副作用，用户确认后只由原考试域真实回执解除；未知继续隔离。无合格未见题显示待开放或辅助练习，不生成即席正式独立题。
延迟复测须实际新颖性、可比目标及时间适用，沿源复习due；PLAN安排或AI候选不修改due。待评不填0，AI评分草稿需原域合格审核。评分、证据撤销与generation更新、outbox同事务；消费者按版本拒旧和去重；源撤回优先于旧计算或恢复。学习会话、计时、任务完成、实验运行、评分及教学产物分别拥有真实回执。
## 4. 隔离执行用例候选（全部NOT_RUN）
- D09：构造请求H1却含实质答案的合成草稿，检查发布拒绝、真实曝光及事故；若人为模拟已露，后续同题不得获得H0证据。
- D11/D12：双端开始独立测试后并发读取AI/检索/实验/旧产物、发退出并丢响应；核实际锁、拒泄露与原回执，未知不解锁。
- D14：同一原答提交型任务与分数型任务，评分待评/修订/迟到旧事件；评分原记录、证据generation及任务投影分别核对。
- D16：校验通过后、交付前撤权或源epoch变更；在SSE、缓存、引用、下载重复读取；旧结果不交付，真实已发生成本与合法历史不伪造。
- D17：普通已审资源与主动AI路径分别注入额度不足及外部模型故障；普通可用、不暗扣、不偷切外部；记录原请求和账本。
- D18/D19：用同题重做冒充迁移并跨端恢复旧检查点；资格拒绝、CAS、曝光和源due不变；不同合法新题只按原条件评估。
- D20：Owner配置回滚与当前撤权/考试锁竞争；新合格策略可生效，旧事实不改、不复活无权数据；独立审批真实。
上述验收只是候选操作及观察点，20+10原行未执行。完整P10题库/评分/题族及P11计量/工具/S7 API、事件、DDL、全局锁图仍需原合同整合；144原动作不因本10条完成。全部门禁保持，不得进入实施。
