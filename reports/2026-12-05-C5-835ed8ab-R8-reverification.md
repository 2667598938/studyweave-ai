# StudyWeave C5-R8 独立工程审计：R7整改、计时证据、认证与迁移
审计日期：2026-12-05（北京时间）。
固定开发 HEAD：835ed8ab20a78ceae08e6e9c8bdc12cfefdb0bc7，development/chatgpt-c4-core。
比较基线：51fde7a0009908ce09ba416e2bf492981c486b8b；ahead 8 / behind 0。
上轮审计：b6f9daaf3a6729fe953af3ccc2ac7c069dd0882d；审计分支原HEAD 5d892002e6b1e67332d0c18013014e7373537c4c。
范围：新增切片源码、调用链、迁移和测试源码，11份后端报告及交接；静态远端复核，未独立执行任何仓库代码、数据库或浏览器，非全仓审计。未发现已证实P0或生产事故。原A0/A1、S7及上线验收不签核；无关已授权开发继续，不新增管理门禁。

## 1. 执行归属与证据
责任表已切为 Kuka-T 50 / ChatGPT 27；04-HANDOFF.md 仍明确写三次整改为GLM，且实际客户端接管待确认，不能把提交归因于Kuka-T。保留既有成果与最新真实HEAD。
- 88923a2c3d4e86760cd4e881941fa6acd9da8916：R7计时器、V10/V12/V14。
- 2f3ab21ee101fb96681faccfdf7a283654183b69：MySQL8迁移证据。
- 835ed8ab20a78ceae08e6e9c8bdc12cfefdb0bc7：TX-03、DB-01、V15。
远端 tests/evidence/run-tests-mysql8-20261204T184723Z/exit-summary.txt 声明 exit_code=0，MySQL 8.0.46-0ubuntu0.24.04.5。逐份读取同目录 surefire-reports/com.studyweave.*.txt：
A0DefaultProfileTest 3；EffectiveConfigEnvironmentPostProcessorTest 5；EffectiveConfigGuardTest 4；JdbcTargetTest 9；StudyweaveA0ApplicationTests 2；A1DevMailboxTest 3；A1FlowIntegrationTest 24；A1MigrationFaultInjectionTest 4；A1MigrationRehearsalTest 2；A1ResendCooldownTest 3；PlanFlowIntegrationTest 4。合计63，失败/错误/跳过均0，与摘要一致。仅确认提交报告内部计数，不证明实际执行环境真实性、完整性或CI独立通过。前端 focus.test.ts 有22个测试定义；交接声明22/22及Chromium十步、精确3秒写库；本轮没有独立核验前端运行日志、浏览器原件或重跑。不得把63个测试当63项产品验收。

## 2. 风险及复现验收（10个审计条目，6 P1/4 P2；按旧ID映射，不重复累计）
下述均为静态推导及建议复现，不宣称已实测。P1优先修复，P2边界/证据补齐。文件行号固定在上述HEAD。

### R8-01 P1（延续F04）计时证据仅客户端单次消费
apps/web/src/stores/focus.ts:308-315、353-370；views/PlanView.vue:149-172；api/plan.ts:92-97；apps/core/src/main/java/com/studyweave/plan/PlanService.java:168-197。
请求只有spent_seconds和新request_key，没有segmentId或来源；数据库仅确保单个TODO任务完成一次。复制/恢复同一客户端段或并发不同任务可形成两次入账，客户端内存 consumedSegmentIds 并非持久权威。
验收：在冻结合同范围内定义计时段权威标识、所有者/环境、证据来源与原子绑定消费；手工申报另行标识，不将客户端时长当服务端可信测量。两标签/两设备、同段不同任务、同任务重复、并发、恢复及响应丢失的库级验证，计时证据只可成功绑定一次；失败不消耗。

### R8-02 P1（F04/F11）异步提交后读取可变表单
PlanView.vue:125-174、400-434。confirmComplete 在await前仅取秒数，await后重新读取completeSource/consumingSegmentId；取消、改为手填或另一任务的记录完成按钮没有统一in-flight锁。等待时用户可改选另一证据，导致实际写A段却清除B段，或者A不被消费。验收：捕获不可变的账户、任务、来源、段ID、请求键与秒数；提交锁或独立操作上下文，回执匹配后消费对应段；测试延迟响应期间切任务、换段、取消、切手填、退出/换号。

### R8-03 P1（F11）未知结果恢复不足
api/plan.ts:92-97每次调用newRequestKey；stores/plan.ts:39-60；PlanService.java:178-197。数据库提交后HTTP响应丢失，前端保留证据，重试却使用新键并收到TASK_ALREADY_DONE，不能恢复原成功回执；继续用于另一任务可能重复计量。验收：稳定请求键与请求内容绑定、持久化未决操作，明确失败/未知/成功三态；模拟提交后断网、刷新、原键重放及恢复，不允许未知时释放证据。不要依靠盲目重发或吞掉409。

### R8-04 P1（F07）同一store账户直接变化时旧状态污染
focus.ts:379-421、443-447。load先赋loadedKey，找不到存储就return，无清空旧段/证据/ticker；watch profile变化仅load，只有status anonymous才clear。session.ts:53-75 restore/acceptSession可unknown→authenticated并直接赋新profile。focus.test.ts:328-339 用两个新store而非同一store切账号，因此不能证明该边界。验收：A有运行段/未消费证据，直接恢复B（B无存储、有存储各测），清除A内存/计时器/异步操作，按确认身份恢复B，禁止旧状态被save写入B；同时验证登出/过期/网络unknown及环境隔离。

### R8-05 P2（F04）未消费证据覆盖
focus.ts:244-278，FocusTimer.vue:152-155 明示新段会替换旧证据；与store注释“成功写入前一直保留”不符。属已明示行为但有学习记录丢失风险，不声称违反未核实的冻结产品规则。需明确队列或显式确认丢弃策略；未决提交期间不得覆盖；多段、自然结束、用户取消及刷新验证。

### R8-06 P2（F01/F02/F03/F08）有限计时状态和延迟边界
focus.ts:201-230、244-254、295-300、101-119。自然结束专注后以当前Date.now开始休息，长时间后台恢复不追溯休息边界；结束/跳过休息保留accumulatedMs使回到专注时显示扣减休息秒数（下一次start会重置）；若ticker未及时运行，手动结束按经过秒数、仅86400封顶，可超过倒计时目标；暂停在过期边界也不先结算。验收：明确后台越过多个边界的产品策略；休息结束/跳过立即显示完整专注目标；延迟回调下手动结束/暂停不得超出有限段目标；正计时另行定义上限及分段。

### R8-07 P2（F02）系统时间变更
focus.ts:91-105、167-205。Date.now差值在时钟前拨会多计，后拨会少计/归零。系统休眠与真实经过时间不能仅靠墙钟区分。验收：前台可靠单调时间与持久恢复策略，时钟异常识别及用户确认/降级；测试正负跳变、暂停、休眠、刷新；勿宣称可防客户端篡改。

### R8-08 P1（DB-01迁移残余）V15约束替换空窗
V15__a1_session_identity_ownership.sql:22-42、66-86、99-119。先检查数据、DROP旧外键、再ADD组合外键；MySQL DDL非整脚本原子，中断/并发写可在无identity FK时插入不合规数据，随后重跑前置检查会阻断迁移。稳态组合FK设计方向正确。验收：在隔离库采用先添加新FK再移除旧FK（验证MySQL兼容性）或证明维护期排他/写入禁用；针对每个DDL持久边界和历史错绑负例，确保不静默删改、失败恢复及约束持续成立。不得无依据修改已应用迁移checksum。

### R8-09 P2（F10/DB-01证据缺口）V15全边界声明与测试不符
V15:18-20声明A1MigrationFaultInjectionTest覆盖每个schema boundary，但测试源码:60-116仅有V10十边界、V12六边界、V10 FAILED history repair、V14重跑。V15在升级链中运行不等于专门故障注入；也没有专门V12 FAILED history repair。验收：补V15每个DDL故障注入、失败历史行修复、存量错绑拒绝、旧版已应用checksum治理，实测MySQL8；更新注释如实描述。

### R8-10 P1（PLAN幂等旧实现暴露）回执不绑定正文且竞争非原子
PlanService.java:168-197、356-369。replayId只按环境、用户、请求键、命令查result_id；同键不同taskId/秒数重放返回旧任务而不冲突；两个并发请求同时查空、更新不同TODO任务，INSERT IGNORE回执仅保留一个，业务写入仍可能双成功。验收：原子领取键、绑定命令/资源/规范化参数摘要；冲突409、同键同请求唯一结果；在真实MySQL8测试同键不同任务并发、同键不同秒数、同键同正文并发及故障恢复，数据库只产生一次效果。与AUTH TX-01/02复用不变量，不能直接视作同一代码缺陷已修。

## 3. R7逐项复核
F01 专注→休息→等待专注明确可达，基础静态通过，边界见R8-06；F02 不再按tick累加，墙钟异常/有限段见R8-06/07；F03 统一store及reset清零方向通过，休息结束残余见R8-06；F04 前端单次消费改善、权威未闭合(R8-01/02/03/05)；F05 精确秒传输、手工分钟分支静态通过；F06 有限整数1..180校验静态通过；F07 同账户路由/刷新实现，直接换账号未闭合(R8-04)；F08 22个测试定义及交接浏览器自测，新增边界专项仍缺；F09 V14限定login+REPLACEMENT_REQUIRED+26字符，摘要与V12算法相符，静态通过、待独立迁移验证；F10 V10/V12条件DDL及真实MySQL8报告已补，仍需独立重跑和checksum治理，V15新问题R8-08/09；F11 明确成功才清理的正常路径已改善，未知/并发路径未闭合。
TX-03 AuthService.java:181-184、329-333、398-436、501-533、643-650、727-754、1039-1043 改读回执request_id，静态方向正确；测试只对issue/verify直接断言的声明不足以关闭全部六命令重放/并发一致性。issue重放227-230用当前时间重新计算expires/resend；verify重放253-259同理，须另行按原回执语义核对，不宣称已修。DB-01 V15组合FK稳态正确，迁移安全待R8-08/09。原TX-01、TX-02、EV-01、EV-02、EV-03、EV-04仍OPEN，交接亦明确未修，不重复新增6项。
 
## 4. 交接与后续
Kuka-T主责其已分配功能、UI与适配；先核实本地实际执行者及HEAD，不与GLM并发覆盖。优先R8-01~04/08/10，协调权威核心文件按责任表；并行处理其余四项及原TX/EV未闭环。AUTH-A2和PLAN/LEARN独立已批准切片继续；未冻结规则只做隔离候选，不伪造完成、不新增管理审批。每项记录固定SHA、差异、测试命令、退出码、原始证据、失败及未验证项；独立审计后才签核。禁止修改main、真实未授权外呼/收费/上线、伪造验收或用测试数代替产品进度。
本报告仅归档audit分支；不改变业务代码、不合并、不关闭原验收门禁。

## 5. 固定证据入口
- https://github.com/2667598938/studyweave-ai/compare/51fde7a0009908ce09ba416e2bf492981c486b8b...835ed8ab20a78ceae08e6e9c8bdc12cfefdb0bc7
- https://github.com/2667598938/studyweave-ai/tree/835ed8ab20a78ceae08e6e9c8bdc12cfefdb0bc7/tests/evidence/run-tests-mysql8-20261204T184723Z
- https://github.com/2667598938/studyweave-ai/blob/835ed8ab20a78ceae08e6e9c8bdc12cfefdb0bc7/project-management/c4/04-HANDOFF.md
