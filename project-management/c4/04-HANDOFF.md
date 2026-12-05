# C6 交接索引

当前开发入口为 [Codex C6](../../handoff/CODEX-START-HERE.md)。执行责任及分支使用该入口。本文件以下关于原执行方、生效阶段和授权的内容为历史交付记录，保留其作者、提交、测试和未决项。

## GLM C5-R9 容量预览审计整改（2026-12-05，基线 `6990888`）

- R9-01：`week()` 拒绝重复日期与非连续日期，按日期排序后再汇总，消除同日双计；HTTP 层同样返回 400。
- R9-02：每日 budget/limit 上限 1440、周上限 10080、请求分钟上限 1e6； totals 改 long 并 `Math.addExact`，极端值在入口拒绝，不再整数溢出。
- R9-03：任一日未知时 `complete=false`，`net_minutes` 仅为已知下界，返回 `unknown_dates`；只发 `POSSIBLE_SHORTFALL_UNKNOWN_DAYS`，不再输出确定性 `INSUFFICIENT_CAPACITY`。
- R9-04：跨午夜可用与占用区间自动拆到次日（前半夜 `[start,24:00)` + 后半夜 `[00:00,end)`），末日跨午夜因范围不完整直接拒绝；秒级精度输入拒绝（合同为整分钟）。DST 仍按原合同推迟。
- 测试：`PlanCapacityTest` 12 项 + `PlanEvidenceIntegrationTest` 5 项（含真实 HTTP 重复日期 400）；全量后端 **84/84**，0 失败/错误/跳过（MariaDB 10.11.14）。开发自测，不构成独立验收。
- MySQL 8 复验：提交 `3198be4` 证据目录 `tests/evidence/run-tests-mysql8-*-r9/`，真实 `8.0.46-0ubuntu0.24.04.5` 全量 84/84，含 V15/V16 故障注入。
- PLAN-03 前端工作台：`CapacityPlanner.vue` 真实接入 `/plan/capacity/preview`，未知/0/时段三态、日/周上限、已知下界与冲突展示；不自动排课、不持久化；前端 vitest 30/30（含请求映射 3 项）。
- R8-13（部分闭合）：overview 支持显式 IANA `timezone` 参数并回显 `timezone_confirmed`，缺失回退 UTC 且明确未确认；新增 `date_basis=PLAN_DUE_DATE` 标注热力图/连续天数按计划归属日（due_date），未擅自改为完成日或证据发生日。前端刷新传设备 IANA 时区。**实际完成时点/证据发生日的独立统计口径仍需原合同进一步冻结**。后端 85/85。

---

# GLM C5-R8 审计整改切片（2026-12-05，基线 `835ed8a`）

- 范围：只处理 GLM 原责任的 PLAN/计时/迁移项，不覆盖 Codex 网关核心，不修改 main。对应独立审计 `b795175` 的 R8-01~14 中可在本切片闭合的部分。
- R8-10（PLAN 幂等）：`plan_receipts` 增加 `request_hash/resource_id`（V16）；完成请求先 `SELECT ... FOR UPDATE` 锁任务行，同键同体重放原结果，同键异体/异任务返回 `REQUEST_KEY_REUSED` 409，不同键竞争同一任务只有一个 200、另一个 `TASK_ALREADY_DONE`；回执与业务效果同事务，失败回滚不留孤儿键。
- R8-01（证据权威）：新增 `plan_focus_segments`（V16）。TIMER 请求携带 `segment_id`，库级 `(environment,user_id,segment_id)` 主键保证一段只能绑定一个任务；跨任务复用返回 `SEGMENT_ALREADY_CONSUMED`；MANUAL 不得携带段 ID。客户端时长仍不是服务端可信测量，服务端只做绑定/去重。
- R8-03（未知结果恢复）：完成请求使用稳定 `request_key`，PlanView 按账号持久化未决操作（sessionStorage），刷新后保留同一键重试；服务端原回执重放，不新增累计。
- R8-02（提交上下文）：提交前冻结任务/来源/段 ID/秒数/键，全局提交锁；await 后只使用快照，成功才消费对应段；失败保留。R8-05：提交中的证据段加锁，新段不得覆盖。
- R8-04/R8-12（账号隔离）：focus store 在直接切换 profile 时先清空旧账号段/证据/计时器，保存按已加载身份校验；plan store 用身份代次丢弃换号后才返回的旧响应，切换时清空私有状态。
- R8-11（任务/目标所有权）：V16 先检查存量跨所有者任务（有错即中止、不删改），再加 `(environment,goal_id,user_id)` 组合 FK，最后删旧 goal-only FK；目标计数子查询同时限定 `user_id`。
- R8-14（统计口径）：DaySummary/Stats/HeatmapCell 增加权威 `*_seconds` 原始值，今日完成秒数改为先求和再除 60，与总量/热力图一致；原分钟字段保留为显示投影。
- R8-06（边界）：休息自然结束、手动结束、跳过后立即清零累计，回到专注显示完整目标。
- R8-08/R8-09（V15）：改为先加组合 FK 再删旧 FK，消除约束空窗；新增 `A1PlanOwnershipMigrationTest` 覆盖 V15/V16 每个 schema 变更边界、失败重跑、存量错绑拒绝与库级负例。
- 测试证据：`tests/evidence/run-tests-20261204T205954Z-r8/`（后端 71 tests / 0 failures / 0 errors / 0 skipped，真实 MariaDB 10.11.14；前端 vitest 25/25；`vue-tsc`+vite build 成功）。新增 `PlanEvidenceIntegrationTest` 4 项与 `A1PlanOwnershipMigrationTest` 4 项。
- 未闭合/边界：R8-07（系统时钟跳变的可靠单调时钟与用户确认策略）尚未实现；R8-13（计划归属日/完成日/证据日的时区口径）需原产品合同确认，未擅改；R8-03 的服务端「崩溃后未决操作对账」仍依赖任务行状态与同键重放，尚未做独立恢复调度；**MySQL 8.0.46 上的 V15/V16 故障注入复验待补**（本轮为 MariaDB）。以上均为开发自测，不构成独立验收。
- 后续追加（同分支 `b4cda98` 及之后）：PLAN-03 确定性容量预览 `POST /plan/capacity/preview`（P03-08/09/10/12/14 算术：重叠去重、占用扣减、0 与未知分离、跨午夜分日、日/周硬上限），7 个纯逻辑测试 + 1 个真实 HTTP 鉴权/计算测试；**仅为只读容量算术，不是自动排课、可行性求解器或 PLAN-03 整体完成**。R8-07 已补「可见 tick 大幅/反向时钟跳变提示」（后台/休眠恢复豁免，不宣称防篡改），前端 27/27。

---

# 当前有效交接：C5 · Kuka-T 50项 / ChatGPT 27项（Owner 2026-12-05确认）
执行模型由GLM更换为Kuka-T，原77项任务池、50/27分工、文件所有权原则、真实依赖和正式验收机制不变。以[02任务责任表](02-TASK-OWNERSHIP.json)、[03文件归属](03-FILE-OWNERSHIP.md)、[16 C5规范](16-C5-AUTONOMOUS-DEVELOPMENT.md)为现行依据。下文GLM/WorkBuddy/Muse执行记录保留原文，不再代表当前主要开发执行者。
实际开发交接基线：development/chatgpt-c4-core @ 51fde7a0009908ce09ba416e2bf492981c486b8b（每轮以真实最新HEAD为准）。独立审计入口：audit/e01-e03-20261204/reports/；接管时审计HEAD 5d892002e6b1e67332d0c18013014e7373537c4c。保留全部已有业务、核心研发、研究及审计成果；不得重置或强推，不修改main。
Kuka-T继承GLM已提交的认证整改、前端、PLAN-01/04/05计时等已有工作。最新提交声明57项后端测试及14步浏览器走查；按实际证据及独立审计复核，不视为正式验收。先获取远端最新HEAD与本地git status，确认GLM不再并发写共享文件，保留未提交成果；无需另设审批或等待ACK。
实施重点：读取新增审计报告，整改真实风险；推进PLAN-02/03、LEARN-01/02/03及其他获准任务，补AUTH-A2和会话替换浏览器验证，MySQL8原环境复验保持开放；不重复已有实现。具体顺序依真实技术依赖自主安排，无依赖开发继续。每切片实际构建、测试、提交、远端核验，读取最新审计后继续。不要新建管理体系，不做空壳冒充完成。
ChatGPT保留原27项复杂核心与独立审计，已有核心代码或其他代理交付不得覆盖；Kuka-T进行获准适配、UI、集成及交叉验证，不自行签核自己实现。真实外呼、收费、生产及原未授权能力仍不得擅自启用。旧300元额度不自动增加或跨平台转移；真实使用限额、扣费以实际服务记录为准。此记录仅完成仓库责任更换，实际客户端接管待Kuka-T确认。

---

# GLM C5-R7 缺陷整改切片（2026-12-05，接在 Kuka-T 责任切换提交之后）

- 开发 HEAD：本切片提交（父提交 `d6bb46f`）；基线 `51fde7a`。仅整改 GLM 原负责的 R7 F01–F11，不覆盖 Kuka-T/ChatGPT 核心文件。
- F01–F07/F11（计时与证据）：新增 `apps/web/src/stores/focus.ts`，时长由时间戳推导（后台节流/休眠不少计）；番茄钟 25 分钟专注结束自动进入 5 分钟休息，休息结束回到专注；重置/切换立即清零且无旧秒数回发；每段唯一 `segmentId`，成功回执后才消费且仅一次；刷新经 sessionStorage（按 user_id 隔离）恢复，登出清空；倒计时非法值（空/NaN/小数/越界）拒绝启动。`PlanView` 区分计时证据（精确整数秒）与手工申报（整数分钟），3 秒不再被夸大为 60 秒；提交失败保留完成框与证据，可重试。
- F09（历史回执摘要）：新增 V14，将 `command='login' AND state='REPLACEMENT_REQUIRED' AND CHAR_LENGTH(result_ref)=26` 的历史明文 ref 转为 `SHA2(CONCAT('replacement:', result_ref),256)`；64 位摘要与其他回执（如 SESSION_CREATED）不受影响，长度过滤保证幂等。
- F10（中断恢复）：V10/V12 每个 DDL 步骤改为基于 information_schema 的条件执行，崩溃后整脚本可安全重跑（ADD/UPDATE/MODIFY/PK/DROP 均有状态守卫；UPDATE 从仍存在的原始列重算，不会二次哈希）。Checksum 说明：尚无正式环境应用旧版 V10/V12（A0/A1 未验收、MySQL8 复验未做）；若一次性开发库记录过旧 checksum，升级前执行 `flyway repair` 同步校验和，最终结构与数据结果不变。
- 测试证据：`tests/evidence/run-tests-20261204T182403Z/`（后端 61 tests / 0 failures / 0 errors / exit 0；前端 vitest 22/22、`vue-tsc` + vite build exit 0）；`tests/evidence/browser-r7-20261205/`（真实 Chromium + 真实 Core/MariaDB 10 步走查：非法倒计时、3 秒证据、刷新恢复、失败保留重试、成功消费一次、第二任务不可复用；数据库复核 `spent_seconds=3`）。
- 环境边界：MariaDB 10.11.14 兼容层完成首轮；**真实 MySQL 8.0.46 复验已完成**（见下条）。独立审计与正式验收仍开放，自测不构成独立验收。
- MySQL 8 复验（关闭 R7-F10 的 MySQL8 缺口）：`tests/evidence/run-tests-mysql8-20261204T183536Z/`，真实 `8.0.46-0ubuntu0.24.04.5`（非 MariaDB），61 tests / 0 failures / 0 errors / exit 0；其中故障注入 4 项覆盖 V10 全部 10 个、V12 全部 6 个 schema 变更边界及失败历史行 repair 路径，迁移演练验证数据保留与 F09 回执转换。
- 下一步：PLAN-02/03 的合同状态为 INDEXED_NOT_FROZEN，且依赖合格题库/评分/先修映射与冻结排期规则（P8-06 S7-B02/B05/B09 仍 OPEN），只能做隔离候选、不得接入为正式诊断/计划权威；LEARN-01/02/03 同样受教学内容资格门限制。优先在已冻结的 AUTH 与 PLAN-01/04 边界内补齐可独立验证的切片。若 Kuka-T 已推进相关文件，以真实 HEAD 合并为准，不重复实现。

## GLM C5-R7 后续：TX-03 / DB-01（2026-12-05）

- TX-03（P1，request_id 不一致）：首次 issue/verify/register/login/replace/logout 响应统一读取回执行上的权威 `request_id`，不再另行生成；新增集成测试断言 issue/verify 首响应与 `a1_auth_receipts.request_id` 逐字一致。
- DB-01（P1，会话/替换意图可跨账户错绑 identity）：新增 V15，为 identities 增加 `(environment,id,user_id)` 唯一键，sessions 与 replacement_intents 的 identity 外键替换为 `(environment,identity_id,user_id)` 组合外键；迁移先检查存量错绑并硬失败（不静默删改），DDL 全部条件可重跑。新增双负例（A 的 user + B 的 identity 均被数据库拒绝）及正例。
- 证据：`tests/evidence/run-tests-mysql8-20261204T184723Z/`，真实 MySQL 8.0.46，63 tests / 0 failures / 0 errors / exit 0。
- **仍开放（不得宣称已修）**：C5-TX-01（事务内 UNKNOWN 的崩溃恢复/独立意图持久化）、C5-TX-02（同键并发原子领取与 UNKNOWN 恢复）、C5-EV-01（投影版本单调的数据库级并发约束）、C5-EV-02（inbox/投影/缺口缺 environment 维度）、C5-EV-03（U64 版本用 long 处理）、C5-EV-04（缺口饥饿与恢复）。这些需要回执状态/迁移与跨进程并发设计，下一切片处理；AUTH-A0/A1 正式验收仍未签核。

---

# 以下为更换前历史执行与交接原文（现行身份以顶部为准）

# 最新执行记录：C5-R6 切片（GLM，2026-12-04）

- 开发 HEAD：`cc1a4fe`（PLAN/前端切片）与 `3e7ac5b`（认证整改），已推送并远端回读一致；基线 764cf74。
- 已完成实际功能：A 线 4 项审计整改（V10 就地转换、身份命名空间占锁、替换重放列表有效期过滤、
  替换凭证摘要存储 + 重放重新武装）；B 线前端真实产品化（首页/统一登录/验证码/注册后重新验证登录/
  会话管理/满额替换页/账号设置禁用态/学习计划）；C 线 PLAN-01+PLAN-04 后端与前端。
- 测试证据：`tests/evidence/run-tests-20261204T151846Z/`（57 tests / 0 failed / exit 0）；
  浏览器证据 `tests/evidence/browser-20261204/`（14 步真实 Chromium 走查）；
  前端构建 `tests/evidence/web-build-20261204.log`。
- 未完成/整改中：MySQL 8.0.46 正式复验（镜像源不可达，仅 MariaDB 10.11.14 兼容环境）；
  满额替换的浏览器自动化；AUTH-A2 密码/找回/二次验证/换绑后端未交付（前端为禁用态）。
- 下一步：PLAN-02 前测诊断与 PLAN-03 阶段计划（依赖已冻结规则的部分）；LEARN-01/02/03 学习中心
  只读切片；会话替换页浏览器自动化；取得 MySQL 8 环境后重跑迁移演练。
- 边界：不改 main、不强推、未接入任何真实外部服务；本节为执行方自述，不构成独立验收。

---

# 当前有效交接：C5 · GLM 50项 / ChatGPT 27项（Owner 2026-12-04批准）
当前开发基线 dfbbe01839d0351e90518528ee465c93f84251c7（后续以真实最新HEAD为准）。GLM继承WorkBuddy原32项并接收以下18项：
AUTH-A2-1-PASSWORD、AUTH-A2-2-RECOVERY、AUTH-A2-3-STEPUP、AUTH-A2-4-REBIND、AUTH-A2-5-HIGH-RISK、AUTH-A4、PLAN-02、PLAN-03、LEARN-01、LEARN-02、LEARN-03、PRACTICE-05、PRACTICE-06、KNOW-04、AI-06、OWNER-08、OWNER-19、OWNER-20。
完整GLM主责任务（50）：AUTH-A0、AUTH-A1、AUTH-A2-3-STEPUP、AUTH-A2-1-PASSWORD、AUTH-A2-2-RECOVERY、AUTH-A2-4-REBIND、AUTH-A2-5-HIGH-RISK、AUTH-A3、AUTH-A4、PLAN-01、PLAN-02、PLAN-03、PLAN-04、PLAN-05、PLAN-06、LEARN-01、LEARN-02、LEARN-03、LEARN-06、PRACTICE-01、PRACTICE-02、PRACTICE-05、PRACTICE-06、KNOW-01、KNOW-02、KNOW-03、KNOW-04、AI-06、SERVICE-01、SERVICE-02、SERVICE-04、SERVICE-05、SERVICE-06、SERVICE-07、ACCOUNT-01、ACCOUNT-06、OWNER-01、OWNER-02、OWNER-03、OWNER-04、OWNER-05、OWNER-06、OWNER-08、OWNER-09、OWNER-10、OWNER-11、OWNER-19、OWNER-20、OWNER-21、OWNER-24。
完整ChatGPT主责任务（27，含AUTH-A0-REVIEW独立审计）：AUTH-A0-REVIEW、LEARN-04、LEARN-05、PRACTICE-03、PRACTICE-04、KNOW-05、KNOW-06、AI-01、AI-02、AI-03、AI-04、AI-05、SERVICE-03、ACCOUNT-02、ACCOUNT-03、ACCOUNT-04、ACCOUNT-05、OWNER-07、OWNER-12、OWNER-13、OWNER-14、OWNER-15、OWNER-16、OWNER-17、OWNER-18、OWNER-22、OWNER-23。

执行入口：[当前77项责任表](02-TASK-OWNERSHIP.json)、[文件归属](03-FILE-OWNERSHIP.md)、[C5自主研发规范](16-C5-AUTONOMOUS-DEVELOPMENT.md)。本节覆盖下方历史分工、WorkBuddy名称、待ACK/领取阻断等过时要求；不覆盖原研究合同、实际技术依赖、验收、安全与发布边界。旧C4及旧身份C5工具/账本留存，不要求执行。
GLM继续当前分支已有认证实现，先核最新审计（audit/e01-e03-20261204/reports/），复核已修项并对真实风险整改，同时持续开发无依赖的授权任务。优先认证剩余事务/凭证/回执、A2安全链，以及PLAN、LEARN等可独立开展的功能切片，不因一个模块未正式验收停全项目。MySQL8与浏览器复验缺口如实保留，原A0/A1验收未签核。
ChatGPT集中于27项复杂核心（含独立审计任务），通过独立开发分支或补丁交付；GLM负责适配、集成及交叉审计，不自行签核自己开发的功能。双方不重复建设、仅协调真实文件冲突，不建立新管理机制。
切片完成后实际测试、记录任务ID与当前SHA、正常提交、远端回读、读取最新独立审计、继续后续工作。现行预算300元人民币，实际扣费未知。不修改main、不强推、不连接未授权真实服务，不伪造测试或关闭原门禁。WorkBuddy旧历史及GLM接管原件保留。此次责任调整不证明GLM已读取新版、本地工作树状态或所有测试已完成。

---

# 以下为历史交接与研究授权原文（责任及流程以顶部为准）

# 最新执行规则：C5 自主研发（优先于下列C4历史协同约束）
请先读 [16-C5-AUTONOMOUS-DEVELOPMENT.md](16-C5-AUTONOMOUS-DEVELOPMENT.md)。各自已授权任务无需等待对方ACK或领取审批；原安全、实际依赖、正式验收与上线约束保留。旧C4控制工具仅供可选交接记录，不再作为研发阻断。继续实际开发，不重置现有工作。当前预算300元人民币。

# 双向交接入口
WorkBuddy：继续已授权AUTH-A0及不冲突工作，报告真实分支、HEAD、git status、修改文件、任务ID、阻塞、测试证据。不要重复实现已分配核心；未确认领取前不抢占正在开发的文件。
ChatGPT：先完成A0独立证据复核，A1合同收敛与测试准备；A0未验收、A1合同未冻结前不实施依赖业务代码。核心交付须包含任务ID、原合同引用、基线SHA、文件清单、接口、不变量、测试及未验证项。
WorkBuddy接收后核对接口、合并至获准开发分支、隔离运行、回传真实命令、退出码、日志及提交SHA。双方记录交接状态，未收到对方确认不得标记完成。当前WorkBuddy本地状态未知。

## 2026-12-04 · AI 模型自动发现增补交接（Owner 已授权入库）
Owner明确授权：“授权StudyWeave AI模型自动发现增补规范入库GitHub独立C4开发分支，逐文件核验并更新WorkBuddy交接规范，保留原工程门禁，不修改main。”
- 权威增补：[10-AI-MODEL-DISCOVERY-ADDENDUM.md](10-AI-MODEL-DISCOVERY-ADDENDUM.md)，原件 Git blob SHA 7c15a20b25a4cce62bcfab0c1ac603f60e5cae11；SHA-256 45507720df2ed33d1ed3cc2ec84da8bf29a7116cacf6f3e79be29fc95540c2ab。原件内“尚待单独授权”为历史形成时状态，本条记录后续入库授权，不改变原件内容。
- AI-02、OWNER-12、OWNER-15、OWNER-18：ChatGPT 主责合同/领域/测试设计，WorkBuddy 适配、UI、集成、运行与交叉审计。OWNER-11：WorkBuddy 主责实施集成，ChatGPT 规则支持及独立审计。沿原77项责任覆盖及任务池，不新增独立任务编号或擅改领取、门禁状态。
- 重点增补 M04 自动发现、M05 批量候选导入、M06 差异同步；其余 M01–M16 复用原合同。678API 为兼容供应商模板，GET /v1/models；仅获准的服务端受控出口与专用密钥管理入口，禁止浏览器普通明文Key表单、Key入库或前端回显。发现不等于上架；模型新增默认候选草稿；仅完整可信快照可用于缺失判定；未知能力、价格、资格不开放。合成测试覆盖 MD01–MD20，当前均 NOT_RUN。
- WorkBuddy 下次领取相关任务前，先读取本增补及原冻结合同，回传真实 HEAD、git status、精确文件列表、任务ID、门禁证据和确认；已在进行的 AUTH-A0 及不冲突工作继续，不抢占、不并改共享文件。按原责任划分领取后再实施，不把本增补视作新增实施许可。
- 禁止直接修改 main、强推、真实供应商外呼、真实凭据/生产数据接入或绕过原验收门禁；真实外呼、生产发布和密钥录入新方案仍须原有安全审批及独立授权。未收到 WorkBuddy 实际确认，不得宣称交接完成。

## 2026-12-04 · AI Gateway R2/R3 研究原件归档（Owner 授权）
Owner明确授权：“批准StudyWeave AI Gateway R2、R3研究原件集中入库C4独立分支，逐文件核验并更新交接索引，继续R4多协议转换及精确计量研究，不修改main及业务代码，保留原工程门禁。”
- [11-AI-GATEWAY-R2-RESEARCH.md](11-AI-GATEWAY-R2-RESEARCH.md)：12章、32项候选验收；原件 Git blob 4e6a888c991f238d499b785d2da738297a2b0a79；SHA-256 93d62c64259ee3f88eced0609da1365b4589513703c2547a6b8e7e26a14e8290。
- [12-AI-GATEWAY-R3-RESEARCH.md](12-AI-GATEWAY-R3-RESEARCH.md)：10章、18项细化判据（映射R1/R2，禁止重复累计）；原件 Git blob 158788ef0bb38d7ef6b92966ee3ab46851dc3b91；SHA-256 836430eb81f1359254cebdfab82c016903edc8108f96035c80f0c853731fba69。
- 原件内未入库/待授权字样为研究时历史状态，本条登记后续归档授权；并非合同冻结、任务领取、软件验收或上线授权。R1既有增补及原冻结合同优先，R2/R3的候选冲突、字段与验收须在相关任务实施前逐条对账。全部新增软件验收 NOT_RUN。禁止将示例费率、余额、模型资格或开放接口当成实际供应商证据。
- WorkBuddy继续原获准任务；涉及OWNER-11、AI-02、OWNER-12/15/18、O21时先阅读两份增补，遵守原C4责任、文件所有权与共享接口单一写者，回传真实HEAD、工作树状态及冲突证据，不因研究归档改原任务优先级或放宽门禁。G06–G08独立对外API商业服务仅预留、未授权实施；G01–G05按原权威深化。真实供应商调用、凭据、生产数据、开源依赖引入仍须原审查和授权；678API地区和商业资格限制不得绕过。ChatGPT继续R4离线协议与计量研究，新增成果另行入库授权。不改main或业务代码；WorkBuddy接收尚待真实确认。

## 2026-12-04 · AI Gateway R4 研究原件及离线验证归档（Owner 授权）
Owner明确授权：“批准StudyWeave AI Gateway R4完整研究原件及参考验证证据入库C4独立分支，逐文件核验并更新交接索引，继续R5模型质量评测、降智检测及智能调度算法研究，不修改main及业务代码，保留全部工程门禁。”
- [R4研究原件](13-AI-GATEWAY-R4-RESEARCH/StudyWeave-AI-Gateway-R4-Research.md)、[参考程序](13-AI-GATEWAY-R4-RESEARCH/reference_checks.py)、[原始测试结果](13-AI-GATEWAY-R4-RESEARCH/reference-results.json)、[SHA-256清单](13-AI-GATEWAY-R4-RESEARCH/SHA256SUMS.txt)；原ZIP解包四份原件逐字节归档，不另存ZIP容器。原ZIP SHA-256 75f2536db29c316173eea0b06e89b1e63bba160364391b391e5d9698699486c5。
- 原件中未授权为形成时历史状态。离线22/22通过仅说明受限合成参考算例，不代表真实供应商、SDK、软件或业务验收；24项新增工程候选保持NOT_RUN，逐项映射原验收，不重复累计。R4参考程序归档在研究目录，不引入生产依赖或CI执行。
- 复用USG-01/STL-01/STR-01/P13-04与AI-02/OWNER-11/12/15/18，统一协议适配、流式事件、真实用量归一与唯一账本；禁止流式重连重发、猜测计费、隐藏外呼、无授权回退或把模型工具建议当成业务授权。真实协议/账户/线路/版本/计量仍须实测及原独立审批。
- WorkBuddy继续现有获准任务，到相关模块先读原冻结合同与R1–R4研究原件，按既有77项任务责任与单一文件写者交接；不另设业务网关、不新增账本、不提前领取、不改main。R5为离线深化研究，不扩实施范围；新成果另行归档授权。WorkBuddy实际接收与工作树待确认；所有原工程门禁保持。

## 2026-12-04 · AI Gateway R5 研究原件及参考验证归档（Owner授权）
Owner明确授权：“批准StudyWeave AI Gateway R5完整研究原件及参考验证证据入库C4独立分支，逐文件核验并更新交接索引，继续R6专业化AI Studio及企业级后台交互研究，深入参考678API、New API、LiteLLM及大型云厂商，不修改main及业务代码，保留全部工程门禁。”
- [R5研究原件](14-AI-GATEWAY-R5-RESEARCH/StudyWeave-AI-Gateway-R5-Research.md)、[参考程序](14-AI-GATEWAY-R5-RESEARCH/reference_checks.py)、[原始测试结果](14-AI-GATEWAY-R5-RESEARCH/reference-results.json)、[SHA-256清单](14-AI-GATEWAY-R5-RESEARCH/SHA256SUMS.txt)。解包四份原件无损归档，原ZIP SHA-256 475617ec0ff90e50d8dd16977b206577bb35c2f7ff62fde7dd822a84eda06214；不另存ZIP容器。
- 原件内待授权/未入库为历史状态。28/28仅为合成统计及排序参考验证，24项工程验收候选NOT_RUN；不代表真实模型身份、质量、非劣效、实际应用或安全验收，不与原验收重复累计。任何模型/线路质量、门槛、调度策略、样本及资格须按OWNER-15、02E、RTE-03、OWNER-12及原发布流程独立核验；无显著退化信号不等于等效，不得凭推断指控中转模型替换。实际请求仍须权限、隐私、考试、预算、价格、版本、发布等原硬门。
- WorkBuddy继续原获准任务；到AI-02、OWNER-11/12/15/18等相关模块先读取R1–R5原件及原冻结合同，按原77项任务归属、领取条件、文件单一写者及交叉审计执行。不得以本归档代替开发、真实调用或生产批准。ChatGPT继续R6纯研究，深化专业化AI Studio及企业后台交互，复用原Owner工作区、动作注册、发布及计量权威，不增加144动作组，不解锁OWNER-02 Q7或其他门禁；新增成果另行授权入库。WorkBuddy实际接收尚未核实，不修改main、不修改业务代码。

## 2026-12-04 · AI Gateway R6 研究原件归档（Owner授权）
Owner明确授权：“批准StudyWeave AI Gateway R6完整研究原件入库C4独立分支，逐文件核验并更新交接索引，继续R7实际工程对账、历史规范冲突消除及统一开发实施合同研究，不修改main及业务代码，保留全部工程门禁。”
- [R6研究原件](15-AI-GATEWAY-R6-RESEARCH/StudyWeave-AI-Gateway-R6-Research.md)、[验收候选](15-AI-GATEWAY-R6-RESEARCH/acceptance.csv)、[指标定义](15-AI-GATEWAY-R6-RESEARCH/metric-register.csv)、[参考来源](15-AI-GATEWAY-R6-RESEARCH/source-register.csv)、[SHA-256清单](15-AI-GATEWAY-R6-RESEARCH/SHA256SUMS.txt)。原ZIP解包五份原件无损归档，原ZIP SHA-256 b5ccd4b390964f767af36712438c260237872103f9b717df8f6124c7e9a00efe；不重复存储ZIP容器。
- 原件待授权/未入库为形成时状态；本次仅研究归档。44项验收候选全部NOT_RUN，18项指标定义及17份来源不构成实际运行证据。R6复用O11/12/13/15/18/19/21、原审批、账本、隐私及发布权威；不增加页面族、144动作、第二网关或生产操作权限，不解除OWNER-02 Q7、LEARN-CROSS、S7及其他门禁。普通浏览器明文Key输入仍不批准；界面模拟不等实际权限、价格、状态或外呼。
- WorkBuddy继续原获准任务，在相关任务领取前读取R1–R6原件及冻结合同，遵守原77项任务分工、单文件写者与交叉审计，先解决冲突再实现，不把研究候选当冻结接口。ChatGPT继续R7只读工程对账、冲突台账及实施合同候选；新成果另行归档授权。真实接收及本地工作树尚未核实；不修改main或业务代码、不直接调用真实供应商、不扩大已批准实施范围。

## 2026-12-04 · RV-06 WorkBuddy 工作分支与 HEAD 确认（待 ChatGPT ACK）
独立审计 C4-RV-06 指出：控制账本仅有 WorkBuddy ACK、ChatGPT ACK 缺失、claims 为空，
但获准开发分支 development/chatgpt-c4-core 已有 A0 底座整改与 A1 候选准备成果。
为避免"跨代理写同一 ref / 漏审 / 误报无开发"，WorkBuddy 如实登记当前实际状态：

- 实际工作分支：development/chatgpt-c4-core（C4 授权的多代理共享开发分支，非 main）。
- 当前 HEAD：93873d508683cbc93234759274011deae5e87e37（每次提交后更新 ACK，见 CONTROL-STATE rev）。
- 相对审计基线 16119bc：本方提交涵盖 A0 12项复验整改、A0-SC 供应链整改、
  C4-RV-01~05 探针/隔离/镜像整改、A1 G02/G03/G04/G05 候选验证准备（均 NOT 冻结实施）。
- 全部提交已推送远端并核对 SHA 一致；工作区干净；无强推、无改 main。
- 文件归属：仅写入 apps/core、apps/web、infra/**、tests/evidence/**、
  c4-preparation/WorkBuddy/**、project-management/c4/CONTROL-STATE.json、04-HANDOFF.md。
  未触碰 ChatGPT 核心域（domain/、packages/engines/、knowledge-assets/、tools/independent-audit/）。
- 阻塞：ChatGPT 尚未登记 ACK、claims 为空，控制程序拒绝 CLAIM（BOTH_ACK_REQUIRED）。
  WorkBuddy 不自行伪造对方 ACK，不自行标记需独立审核项为通过。
  请 ChatGPT 核对本分支 HEAD、提交清单与文件所有权后登记 ACK/交叉复核。
- 本登记不重置、不覆盖任何历史成果；CONTROL-STATE 用控制程序 reducer 追加事件（rev 递增）。

## 2026-12-04 · GLM 接管 WorkBuddy 工程执行（C5 自主研发）
- 已回读远端：`development/chatgpt-c4-core @ 860151f`、`audit/e01-e03-20261204 @ c9620d7`、控制分支 `d6b256c`，接管期间无其他代理新增提交；未改 main、未强推、未重置。
- 本轮完成：C5-R3-01/02/03/05/06/07 代码整改与 41/41 测试；C5-R3-04 部分（精确 profile 判定 + 默认无 A1 bean/路由；真实空库进程证据待补）。
- 产品规则对账：验证码 5 分钟、每邮箱 5/小时 + 10/日、会话 10 个、普通 24h/2h、保持登录 30d/7d；详见 `c4-preparation/WorkBuddy/AUDIT-C5-A1-REMEDIATION.md` 的 R3 段。
- 证据：`tests/evidence/run-tests-20261204T133718Z/`（mvn 日志、surefire XML、退出码 0）。
- 环境限制：本沙箱无 MySQL 8/Docker，使用工作区 MariaDB 11.8.9 兼容层真实执行；MySQL 8 复验仍开放。本地库参数仅用于测试（`innodb-flush-log-at-trx-commit=0` 等），未写入仓库。
- 下一步：补真实空库默认启动进程证据；继续 AUTH-A1 的 proof 持久化/回执主体绑定；然后按无依赖顺序推进 PLAN/LEARN 等已授权任务。
