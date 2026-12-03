# P8-02 · PLAN 工程合同对账（候选，第一批）
2026-12-04。P8-01已核验；本批对账既有产品合同与R2/S5/S7，不扩展功能、不发布API/DDL、不启动Muse。当前D0指定Java21/Spring Boot 3.x、Vue3/TS、MySQL8；原34门、S7、LEARN-CROSS、OWNER-CROSS、Q7暂缓保持。仅AUTH-A0原限定许可，A1仍BLOCKED。

## 一、固定输入
以下均本轮读取；摘要不是原件替代。完整产品合同保留：
- engineering-spec/product-freeze/reviews/PLAN-01-R2.md：f017dc3c0143d8a5cb38015dd1e3cd395845b2db
- PLAN-02-R1.md：24f525178fafd821b817a9f77986b41da202b89c
- PLAN-03-R1.md、PLAN-04-R1.md、PLAN-05-R1.md、PLAN-06-R1.md：以P8-01锁定签核及其原件引用为准；本轮输出未完整展示，后续逐段复核，不宣称完整逐条审定。
- baseline/r2/engineering/contracts/core_schema.sql：687ca265346686f236d31178a50ef6cffc52dbb2
- baseline/r2/engineering/contracts/openapi.yaml：e26b932ed4285204ecadcfe42cddb5c3692815a2
- engineering-spec/S5/13-learning-runtime-entity-dictionary.csv：5a16e527f199af892fd089e07d9d10004ef35ded
- S5/14-learning-task-and-evidence-contract.md：01443576f717659a730cb36adba52039e2bd9fbe
- S5/16-learning-runtime.openapi.json：f0d691761b1080ab50fadc925112a789f92b4e1b
- S5/17-learning-runtime-events.schema.json：7fb8b2327db236f1da70918e5aa17371869962d6
- S5/19-learning-runtime-migration-and-acceptance.md：30b4ffab2ed11c4ca61313c66f1ed5523272134c
- S7/12-api-collision-dispositions.csv：b89b1b997dffe10ba0f11e262c7cfc02962b6c77
- S7/13-contract-merge-authority.md：d450cf6fef56761d917bb2193f7658b8cadd01ca
- S7/14-event-envelope-reconciliation.md：9ea634857945c2ef59ed421aa9adb4df7b953a10
- S7/15-release-blocker-register.csv：e8a9ddbcb0ba035f0d77b3046def553cad109d01

## 二、3组已定位旧接口碰撞
|既有路径|原操作ID / S5操作ID|候选收敛及不能遗漏的语义|关闭证据|
|---|---|---|---|
|GET /learning/duration|duration / readFocusDuration|同一净时间只读权威；旧授权筛选保留，区间、时区、as_of、来源分桶与coverage显式；旧形状由适配投影，不把未知填零|实际两版query/response解析及兼容样例，半开区间并集、缺失及撤回测试|
|POST /focus/sessions|startFocus / startFocusSession|旧201与S5 202 Receipt不可静默等同；单一活动头/命令/幂等域，正式成功仅以持久回执；旧客户端201必须已提交，不能以202映射假完成|双端并发、旧重试及响应丢失、同键异内容、作用域测试|
|POST /focus/sessions/{session_id}/transition|transitionFocus / transitionFocusSession|旧200与S5 202保持各自语义；expected_version、服务端时间、旧会话身份保留；不信任客户端累计秒数|过期版本、重复暂停/结束、接管旧命令、网络未知及原回执|
全部为S7既有MERGE_SUPERSET候选的具体化；未生成统一OpenAPI，未证明网关base路径或权限等价。POST /plans/preview、POST /plans/{plan_id}/commit、GET /plans、GET /plans/{plan_id}/tasks、GET /learning/report保留既有候选入口；不得重复创建另一计划写权威。S5 /tasks CRUD及transition为既有候选，不擅自上线。

## 三、9组既有动作候选命令归属
|原动作|权威操作/查询|权限及前置|并发、失败和计费界限|
|---|---|---|---|
|S1-ACT-001|目标预览→本人确认；旧版本读取|正式本人；允许跳过，自填与官方分离|档案版本CAS；未知查回执；历史保留；手工免费|
|002|诊断准备/开始/跳过及读取证据|本人；合格题/范围；独立锁|题版冻结、提交去重；放弃不计零；评分归源域|
|003|previewPlan|本人；硬约束、范围及证据版本|草稿无正式写入；超时/不可行/未知分离；主动AI按D14|
|004|commitPlan|本人显式确认固定预览、期限、参数与依赖|重核计划/任务版本、原回执；不得由模型代确认|
|005|task.resume及任务状态查询|本人任务、资格、考试门|义务与会话分离；无隐式计时/完成；拒绝过期或撤权|
|006|task.reschedule.batch / task.skip.preview|本人选定范围，先预览硬约束|批量原子或明示批准子集，源due不变；取消草稿无副作用|
|007|focus.start / focus.transition|本人，单活动头，考试独立计时|CAS及幂等；一段只计一次，断网未知单列|
|008|focus.correct.preview|本人合法纠错，版本及原时间证据|追加纠错，重算有效投影；不得改考试源时长|
|009|reminder.create / plan.optimize|本人用途许可、渠道及有效期；建议预览|ACCOUNT06通知权威；重复不增发生项；接受建议不等正式确认|
动作组仍NOT_COMMAND_FROZEN。ACT-002所复用的020/021/027及实际评分/证据接口待后续源域合同复核。统一幂等身份至少包含环境、认证主体、注册动作及键，绑定规范化请求哈希；真实键域以既有authority对账冻结。相同键同语义返回原结果，异内容冲突；UNKNOWN查询原operation，不盲重试。服务端验证scope、对象归属、考试锁、当前撤权及版本；普通按钮与AI走同一业务命令；普通非AI免费、主动AI计量、Owner工作AI个人扣0。

## 四、物理权威与实际字段缺口
|实体|已读旧事实|候选迁移/剩余阻断|
|---|---|---|
|plans|旧version/constraints_json/timezone存在|保留ID、补约束schema版本及快照引用；确认版本与任务写入同步|
|plan_tasks|plan_id NOT NULL，duration_sec NOT NULL，due_at可空|支持无计划任务须先兼容读取再允许空plan_id；估时未知与历史0分离；DATE/INSTANT/NONE、归属FK、数量及单位分别验证|
|plan_previews|args_hash/base_version/plan_id/expires_at已存在|不创建第二输入hash权威；对齐S5 input_hash语义，计划及任务版本/约束/算法/证据快照须固定，原plan_id非空与首次计划候选场景待解决|
|task_progress_events|S5 NEW|按源事实/operation去重，追加、证据引用、撤回重算；不以计时或打卡替代完成|
|focus_sessions|task_id可空；active_seconds非空；旧state/version|保留原ID及FK；active_seconds仅兼容投影；快照、有效来源、纠错版本和模式阶段需要字段对账|
|focus_active_heads|S5 NEW，user_id PK|每主体一活动头，暂停占用；跨设备并发必须用实际MySQL双连接证明|
|focus_segments|旧started_at/ended_at，缺少来源和确认分类|扩展后按可证事实回填；历史重叠取并集，争议单列；未定位补记不得并入已核|
|focus_correction_events|S5 NEW|原片段保留合法版本，追加修订、CAS；删除/撤权优先于历史保留|
|operation_receipts|S5 NEW|与旧idempotency_records对应同一命令，不创建第二执行器；未知不算提交|
|learning_attempts / grading/evidence revisions|S5保留旧尝试ID及追加修订|前测复用，独立证据、题族、评分、曝光条件；不得重造诊断评分权威|
|review_cards / review_events|S5源due与计划日期分离|排期只引用，不反写记忆due|
|automation_subscriptions/occurrences|S5 NEW|与ACCOUNT06学习提醒发生项和偏好去重规则对账，不创建第二投递权威|
|reports|旧DDL是reporter_id/resource_type/reason举报表|禁止误用为学习回顾持久化；U17候选先按源域投影，若需快照实体须核现有合同后明确权威|
关键状态缺口：S5 TaskView/TaskTransition仅TODO/IN_PROGRESS/COMPLETED/CANCELLED；PLAN04有义务、安排、学习会话、完成证据等独立状态轴及26转移。不能把待评/跳过/延期简单映射COMPLETED或CANCELLED；需逐转移制定兼容投影。S5 FocusStart只含task_id/subject_id、FocusTransition仅PAUSE/RESUME/END；PLAN05六模式与24转移涉及阶段、接管、离线、补记，旧请求不能默认为服务器事实。需明确模式快照及旧接口适用范围。上述不是最终DDL或状态冻结。

## 五、事件与事务
旧plan.committed、learning.focus.finished和S5 task.changed.v1、focus.changed.v1、learning.evidence.changed.v1均来自原登记。旧整数aggregate_version与S5字符串不可浮点互转；U64边界需服务端验证。生产事务、订阅者和投影清单待逐事件确认。
候选：计划提交与任务版本/回执/outbox同事务；计时结束与有效段/活动头/回执/outbox同事务；证据修订与generation同事务。消费者inbox与投影同事务，按生产者/事件ID去重，并对聚合版本拒旧、检测缺口后读权威快照；旧撤回优先，不靠回放复活授权。报告、提醒、同步均只消费事实，不重复创建完成/时长/扣费。当前未证明全局锁图；候选局部顺序以原S7为前提：权限与当前主体状态→计划聚合及排序的任务→必要活动头/会话及片段→回执/outbox；实际所有写命令逐个画锁图前禁止冻结，禁止跨库网络调用夹在事务中。AUTH/PRIV/考试撤权竞争须纳入独立门。

## 六、PLAN-CROSS 18项原编号追踪（全部待真实验收）
|原ID|工程控制候选|实际验收焦点|
|---|---|---|
|X01|目标年、初试年、来源日期独立|仅年份不显示精确倒计时|
|X02|未测/自评/独立证据分离|跳过不生成零分|
|X03|任务发生项同一ID及计划版本|U04/U05同时读取不重复|
|X04|估时、净时间事实分离|超预算不裁剪已核时长|
|X05|原分母按发生项和原日去重；候选需冻结|延期跨日、迟到、新增分别投影|
|X06|安排/提醒不得改源due|延期后源复习到期不变|
|X07|按完成条件与评分证据|待评提交型与分数型差异|
|X08|服务端考试锁优先|跨端、AI、通知不泄题|
|X09|离线待核及原回执|未知不自动加时或重复提交|
|X10|修订版本及合法删除|补记去重、撤回后投影修订|
|X11|报告时区/区间固定，候选需冻结|跨日/DST、旧报告与新投影分开|
|X12|通知已读与任务履行独立|关闭提醒不删除任务|
|X13|建议采纳仅预览|版本变动需本人重确认|
|X14|普通免费、主动AI计量|本地AI与Owner预算分别核验|
|X15|目标/内容版本及历史独立|不复活撤回的旧读权|
|X16|真实分母/覆盖/未知|无样本不画伪百分比、不预测录取|
|X17|Owner只控注册配置及合法聚合|不能批量改私人事实或绕权限|
|X18|教学发布与证据资格门|目录不等于内容可用|
X05/X11及高级图表依原候选状态保留，不把本表视为追加产品批准。

## 七、验收和下一切片
伴随文件 P8-02-PLAN-ACCEPTANCE-TRACE.csv（提交0765728dbc4ef5ea20ec33e59c81b4b63da50fa0，blob eead18d1f3479dc0d308a640abf6a01c7e8c7862）逐条保留PLAN01–05共303个原ID、来源及完整CSV原行，按原Q分组路由。303个唯一ID、303条NOT_RUN，远端逐字回读通过。不是303个独立实测或逐用例执行合同。PLAN06目录无独立验收CSV；原正文12个走查场景作为来源，不擅自补编号称已批准。旧签核中“保持全部实施暂停”属于历史治理验收，现行D0的A0限定例外优先；不据此删除原行或重新放行任务。
P8-02第一批完成：来源回读、3组碰撞、9个原动作、物理权威差异、18项交叉风险和303原验收分组追踪。P8仍未冻结。下一步P8-03：细化PLAN04 26转移、PLAN05 24转移与实际schema映射；逐字段确认原接口和状态轴，建立逐用例执行/证据细化，补PLAN06源场景对应和S7局部门禁；对账目标/诊断/通知/报告已有实体及路径，不新增第二权威。实际HTTP/MySQL/并发/消费者/UI均NOT_RUN，禁止把候选标READY或冻结。
