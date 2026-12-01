# R3 · 02B 模型发布与紧急止损
增量包，继承R2、R3 Batch01及02A，不替换原件。先读 INTEGRATION，再读七个功能文件、API_NOTES、OpenAPI与候选DDL。02A只允许草稿，本批给出发布控制面设计；实际生产依赖02C计费、02D路由限流、02E质量及O02独立审批。禁止直接执行生产DDL、真实上架或调用；先按mock环境逐项实现并跑acceptance.csv。参考策略测试仅验证纯逻辑，不能代替MySQL事务与真实并发验收。后续02C价格与倍率、02D路由和降级、02E评测继续深化。O11仍有持续健康、凭据泄漏外部撤销、审批与计费配套待完成。


---

# 02B 共享实施契约

## 基线冲突与迁移决策
02A `provider_registry.state` CHECK 仅允许 DRAFT/SUSPENDED，本批拟扩展 ENABLED；原 `model_catalog.state` 维持目录展示投影（DRAFT/CANARY/ACTIVE/DRAINING/DISABLED/BLOCKED），新增 `model_release_controls` 为唯一发布控制权威，目录状态同事务更新。原模型绑定版本用于业务配置，release_version 独立，不覆盖 02A 的模型版本。旧 `/admin/models`、`/owner/changes/disable-provider` 禁止绕开本门。迁移先查实际表定义和 CHECK 名称，冻结旧写入口；旧记录仅初始化 DRAFT，真实存量流量需单独迁移计划，不直接执行。供应商 ENABLED 只能由审批执行（首次 CANARY 同事务启用 DRAFT 供应商，或独立恢复 SUSPENDED）；不会独立授予模型流量。02C 价格规范、02D 路由治理、02E 教学质量门、O02 审批执行器仍是生产前置依赖；本批不伪造它们。

## 状态与一致性
- DRAFT→CANARY→ACTIVE；CANARY→CANARY（独立审批扩量）；CANARY/ACTIVE→DRAINING→DISABLED；任意非BLOCKED→BLOCKED（紧急）；DISABLED/BLOCKED→CANARY（修复+独立审批）。DRAINING→BLOCKED允许。禁止直接ACTIVE恢复、删除历史。每次实质改变 release_version +1、epoch +1；供应商停止/恢复独立 epoch+1。模型修订绑定 provider_epoch，供应商恢复后旧模型仍无准入。供应商首次 DRAFT→ENABLED 与首个 CANARY 原子执行；SUSPENDED 不得通过发布申请恢复。
- 预检证据是快照，不是通行证。每次发布审批执行重新读取 model version、provider version、active credential及其version、authorization ID/有效期、probe suite/adapter、价格、质量报告、预算及路由版本；不一致标STALE，重新申请。发布版本只保留不可变证据引用与摘要，禁止密钥和私人学习内容进入。
- 锁顺序扩展02A：provider_registry → provider_credentials（id升序）→ provider_model_bindings → model_release_controls → model_price_versions → task_budgets / quota_grants（id升序）→ quota_reservations → model_dispatch_permits → outbox。审批行和幂等记录先确定请求归属，执行器不持审批锁跨网络；实际事务复核 approved hash/version/expiry 与执行唯一键。不得跨服务持锁。

## 准入许可（所有真实外呼必须经过）
1. Core发许可：认证用户与服务主体、环境；检查供应商 ENABLED、模型CANARY/ACTIVE、当前provider epoch、授权范围/时间/地区、active凭据及版本、当前批准价格、能力、学生权益、测验隔离、明确预算授权和有效额度预占。用户地区为合规服务侧确定的信息，未知不开放受限地区。许可绑定 request_id、user_id、model_id、model_version、release_version、model_epoch、provider_epoch/version、credential_id/version、authorization_id、price_version_id、reservation_id、payload_hash、worker audience、expires_at（候选10s）。原始提示词不进许可表。一次 request_id 仅一许可，不允许失效后重用 request_id 再外呼。
2. AI先写 model_calls.CREATED（已有唯一 request_id）及02A model_call_config_bindings，再向Core领取。领取事务按同顺序重新读取全部准入条件、当前数据库UTC和版本，校验 payload_hash、worker 身份，CAS ISSUED→CLAIMED，记录 claim_id；重复领取只能查询原状态，不返回新的发送权。AI在持久化 DISPATCHING 后仅首次成功领取的执行上下文可尝试发出一次；领取响应丢失或崩溃视为可能已发起，不能重领或自动发送。Core签发不等于上游执行。
3. 正常下架、紧急封禁及领取通过同一权威数据库锁线性化；停止提交之后新的领取必失败。已经领取的调用即使尚未到达上游也视为在途；无法保证网络层物理上绝对零新到达。AI发前再次检查停止标志只能缩小窗口，不能代替权威门。所有外呼走受控出口；禁止直接SDK绕行。Core不可用立即拒绝新外呼（不使用缓存许可）；已发起回执仍可缓冲到可靠队列。
4. ISSUED过期/停止时 CAS→REVOKED/EXPIRED，确认未领取则可释放预占（同事务或可靠幂等结算）；CLAIMED不可当作未发送释放。AI结果不明标UNKNOWN；Core保留原价/预占，按供应商凭证对账。已知费用由既有账本结算；不新增用户账本，不从其他用户补扣。供应商实际费用超出预占不静默增扣，走平台差异工单。学生额度不能用于平台探测。
5. 回执内部接口认证worker，绑定permit_id、claim_id、request_id、payload_hash、用量证据ref、状态、price_version；重复相同hash幂等，不同hash进入冲突审计。只允许可信证据证明未外呼才能释放CLAIMED。最终状态与账本状态分别记录；UNKNOWN不可标作排空。任何外呼入口包括Agent、MCP、模型直接问答、缓存未命中、后台重试均需门；02A平台探测走自己的合成请求及平台预算，仍受供应商紧急阻断和授权测试范围约束，不使用学生许可。

## 权限与交互
`owner.model.release.read`, `.request`, `.review`, `.emergency_stop`, `.recover`, `owner.provider.emergency_stop`, `.recover`, `.authorization.revoke` 均为独立权限；非请求者审核、step-up MFA、对象环境绑定，OWNER不得自审。紧急阻断为单人受控减权并事后复核（候选24h，超时告警），不允许恢复。没有第二审核者的单人运营阶段只开放隔离测试；生产高风险发布与恢复保持阻塞。所有写入幂等、审计且不回显秘密。前端 OwnerShell 分栏自适应，表格48px行高，正文14px，状态有文字和图标；移动端全屏抽屉，不能只靠颜色。管理助手只读脱敏视图，可生成草稿文本，不能直接调用高风险接口。平台后台统计与本地预检0学生YC。

## 事件与故障
`model.release.changed.v1`: event_id,model_id,release_version,model_epoch,provider_epoch,state,revision_id,change_id|null,occurred_at。`provider.release.changed.v1`: provider_id,provider_epoch,provider_version,state,incident_id|null,occurred_at。`model.dispatch.reconcile.v1`: permit_id,request_id,claim_id,reason。事件不得有密钥和私人内容。Inbox按event_id去重，单调版本CAS；丢失/乱序触发全量拉取。目录缓存只用于展示，不能授权。应监测领取拒绝原因、未知调用年龄、排空时间、传播滞后、错误率及成本；未知指标明确标记，不造0。


---

# 接口执行补充
所有管理POST使用Idempotency-Key、expected_version、认证身份、环境、MFA（风险操作）；403 DENIED/ENV_MISMATCH/NOT_IN_COHORT；409 VERSION_CONFLICT/STALE_EVIDENCE/ALREADY_CLAIMED/IDEMPOTENCY_CONFLICT；422 RELEASE_BLOCKED/AUTH_EXPIRED/BUDGET_INSUFFICIENT；503 DEPENDENCY_UNAVAILABLE。GET preflight 返回检查失败清单仍200。预检摘要绑定服务端存储或签名快照，不信任客户端hash。审批沿用R3通用review，动作scope单独校验；审批执行及状态查询仍依赖O02。
内部issue的user_id仅允许受认证的AI runtime主体代表已经验证的用户会话，Core从预约及服务端授权记录核验，不接受客户端伪造；reservation必须匹配user/request/price及已授权cap。permit领取绑定mTLS实例与audience；相同幂等键重复claim也只返回send_granted=false（区别于普通POST回放响应），首次响应丢失必须查询并对账，不能靠重试发送。claim_id不等于供应商幂等键。回执UNKNOWN允许后续有证据的终态回执，FINAL不允许覆盖；evidence_ref缺失不得完成已知用量/未发送终态。内部回执验证与账本在Core执行，禁止根据模型自报费用直接扣除。价格版本的实际合法状态、评测门及运行限流由02C/D/E冻结前拒绝生产。接口细节为候选增量，不是完整审批/计费系统。

服务端对请求和回执进行规范化后自行重算摘要，不信任客户端提供的hash；包含状态、用量证据ref及绑定字段。领取时从真实授权会话、权益、地区、测验与预算服务重新核对，且必须匹配授权上下文与能力；有效预占不得在许可未终结时因普通TTL被释放。撤销授权必须验证指定记录属于目标供应商且是当前生效授权，历史记录不允许冒充当前授权。


---

# REL-01 · 上架前检查与发布申请

来源：O11-F04；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
让草稿模型在授权、能力、价格、质量、凭据和运行治理证据完整时才进入受控发布。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
模型详情/发布中心；上方显示模型标识、版本、当前状态；中央逐条检查清单（来源/有效期/版本/阻断原因），右侧显示费用和使用范围；底部提交申请。
## 3 前端实现
ReleaseChecklist props(modelId,modelVersion); emit refresh; ReleaseRequestDrawer props(preflightId,expectedVersion); emit submitted(changeId)。检查状态 idle/loading/blocked/ready/stale/error；提交前刷新，不能依赖旧绿色标记。
## 4 后端实现与事务
ReleasePreflightService 读取权威版本与证据；ReleaseApplicationService 将预检摘要hash、目标CANARY/ACTIVE、明确能力范围、受众、有效期绑定审批。生产首次发布必须CANARY；批准不是立即上线，执行器重新校验。
## 5 API契约
GET /owner/models/{model_id}/release/preflight；POST /owner/models/{model_id}/release/requests。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;owner_change_requests;provider_registry;provider_probe_runs;model_price_versions。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
没有正式价格审核、质量门、预算/限流、独立审批或有效授权/凭据，阻断；仅合成测试环境可用测试替身。预检不产生模型外呼。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
检查列表列出每个缺项，不用总分掩盖硬失败。授权过期或价格变更使申请过时；读失败返回UNKNOWN，禁止提交。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-01-T01：首次发布且所有证据有效→仅允许CANARY申请
- REL-01-T02：缺价或质量证据→422且无申请执行
- REL-01-T03：申请后证据变更→审批执行拒绝
- REL-01-T04：重复申请→同一change_id
- REL-01-T05：直接学生调用DRAFT→拒绝

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。


---

# REL-02 · 灰度接入与扩大范围

来源：O11-F04；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
用稳定、可解释的用户分桶限制真实流量，避免切换时用户反复进入退出。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
发布中心/灰度配置：分桶比例0–10000基点、受众白名单摘要、风险阈值与统计窗口；显示灰度与非灰度人群样本数、错误率、费用、质量证据，未知值显示—。
## 3 前端实现
CanaryEditor props(modelId,revision,allowedAudienceTypes); emit previewed(hash),submitted(changeId); CanaryMetricsPanel 展示窗口和样本量，轮询可取消；比例变化必须重新预览。
## 4 后端实现与事务
CanaryReleaseService 写不可变revision；AudienceEvaluator 根据服务端用户身份HMAC固定分桶（salt_ref、算法版本）；候选受众以授权标签与桶交集判断。扩大范围通过审批，不自动扩大。
## 5 API契约
GET /owner/models/{model_id}/release；POST /owner/models/{model_id}/release/canary。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;owner_change_requests。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
使用HMAC-SHA256的前8字节无符号大端整数 mod 10000；同一模型与分桶版本稳定；不能信任客户端身份/标签。候选统计至少30独立任务才展示比率，样本不足不准晋级；阈值按版本配置，安全事故零容忍。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
灰度指标不可用或观察窗口不足→阻断扩量；灰度中断可紧急封禁；原先未获授权的用户不得凭直连ID绕过。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-02-T01：同一用户固定分桶→重复一致
- REL-02-T02：0基点→无人
- REL-02-T03：非灰度直接调用→403
- REL-02-T04：指标样本不足→不能扩大
- REL-02-T05：相同变更重复提交→不增加版本

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。


---

# REL-03 · 灰度晋级与正式上架

来源：O11-F04；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
只有灰度质量、可靠性及成本均满足冻结阈值后，才允许向符合地区和权益的用户开放。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
晋级页双栏：左灰度证据及统计窗口，右变更前后范围、依赖版本与预计成本上限；明确区分已审批、传播中、生效、局部实例未同步。
## 3 前端实现
PromotionReview props(modelId,releaseVersion,evidenceDigest); emit requested(changeId); 选择正式范围后预览差异；遇409清除旧确认。
## 4 后端实现与事务
PromotionService 检查当前CANARY、观察窗口、最小样本量、指标门槛、严重事故、最新价格/凭据/授权、路由兼容性，重新审批并原子提交ACTIVE revision与Outbox。
## 5 API契约
POST /owner/models/{model_id}/release/promote。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;owner_change_requests;model_catalog。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
没有完整质量及计费服务不可晋级；已审核阈值不由申请者临时修改；旧模型配置不能靠本地缓存获得新准入。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
指标缺失、超阈值、授权到期→拒绝晋级；执行中断重新按已批准hash执行，不创建重复revision；同步滞后展示真实状态。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-03-T01：合格灰度→批准后ACTIVE
- REL-03-T02：严重事故→阻断
- REL-03-T03：证据过时→409
- REL-03-T04：旧缓存仍CANARY→不可扩大权限
- REL-03-T05：重复执行→仅一条revision

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。


---

# REL-04 · 正常下架与在途任务排空

来源：O11-F05；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
停止新增收费请求，同时保护已发起任务及历史账本。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
模型详情危险操作：影响预览显示排队/已领取/结果未知及计费快照；管理员填写原因，二次确认申请；执行进度显示已阻止新增、在途结算、排空完成。
## 3 前端实现
DrainDialog props(modelId,releaseVersion); emit requested(changeId); DrainStatusPanel 显示 counts 与 asOf，不以零值代替UNKNOWN。
## 4 后端实现与事务
ModelDrainService 审批通过后持锁设DRAINING、递增epoch、撤销未领取许可；DispatchPermitService 阻止新领取；已领取视为可能已发起，继续用原price_version结算。结算完成才进入DISABLED。
## 5 API契约
POST /owner/models/{model_id}/release/drain；GET /owner/models/{model_id}/release。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
model_release_controls;model_release_revisions;model_dispatch_permits;quota_reservations;model_calls。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
不删除聊天、模型目录或账本；不能以停用为理由自动释放UNKNOWN；不得静默切换高价模型。排空超时升级人工事故，而非强制清零。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
未领取许可撤销后确认未外呼才释放；已领取超时UNKNOWN保留预占；统计故障阻止标记排空完成。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-04-T01：下架后拒绝新领取
- REL-04-T02：旧许可未领取→撤销
- REL-04-T03：已领取后回调→按旧价格结算一次
- REL-04-T04：UNKNOWN→保持待对账
- REL-04-T05：重复排空→不重复释放

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。


---

# REL-05 · 紧急停用模型或供应商

来源：O11-F05；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
发生密钥泄漏、错误教学、供应商事故或安全风险时迅速阻断新增调用。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
独立红色操作入口，明确目标模型或整个供应商，理由、事件编号、影响范围；step-up认证后执行，显示已阻断新增、旧调用可能在途、撤销密钥需另处理。
## 3 前端实现
EmergencyStopDialog props(targetType,targetId,version); emit stopped(incidentId); 不提供批量恢复按钮，网络断开显示待核实，允许同幂等键查结果。
## 4 后端实现与事务
EmergencyStopService 在Core事务持供应商锁或模型发布锁，设置provider SUSPENDED或模型BLOCKED，增加epoch并写审计/outbox；紧急停止授权角色可先止损后复核。
## 5 API契约
POST /owner/models/{model_id}/release/emergency-stop；POST /owner/providers/{provider_id}/release/emergency-stop。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
provider_registry;model_release_controls;model_release_revisions;model_dispatch_permits;owner_change_requests。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
停止不依赖审批或价格/评测服务可用；不承诺撤回已交给上游的请求；供应商级门优先于模型级。仅可减少权限，不能借紧急入口恢复。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
Core不可用时所有外呼fail-closed；出口隔离、Vault禁用属于独立事故处置；缓存延迟不影响Core领取门；安全事件需后续独立审阅。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-05-T01：供应商停止→所有子模型领取拒绝
- REL-05-T02：紧急请求重复→同结果
- REL-05-T03：未获MFA→拒绝
- REL-05-T04：在途回调仍可结算
- REL-05-T05：缓存ACTIVE→不能绕过Core门

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。


---

# REL-06 · 恢复与重新开放

来源：O11-F05；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
事故修复后重新校验所有依赖，避免一键恢复过期凭据或旧价。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
恢复向导：事故关闭证据、有效授权、凭据探测、最新价格、质量评测、影响范围、恢复灰度配置，显示每个条件。
## 3 前端实现
RecoveryWizard props(targetType,targetId,version,incidentId); emit submitted(changeId); 缺项禁用确认；独立审核者查看完整差异。
## 4 后端实现与事务
RecoveryService 区分供应商SUSPENDED→ENABLED与模型BLOCKED/DISABLED→CANARY；供应商恢复不自动恢复任何子模型，全部受影响模型需重新确认。以供应商epoch绑定模型revision，旧revision自动失效。
## 5 API契约
POST /owner/providers/{provider_id}/release/recover；POST /owner/models/{model_id}/release/recover。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
provider_registry;model_release_controls;model_release_revisions;owner_change_requests;provider_credentials。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
没有独立审核人则生产恢复保持阻塞；旧凭据撤销不可数据库回滚；不直接恢复ACTIVE。供应商单独启用只允许模型重新申请，不开放流量。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
事故证据缺失、授权过期、价格失效、配置漂移→保持封禁；重复恢复审批不会重复切换。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-06-T01：供应商恢复→旧模型epoch不匹配仍拒绝
- REL-06-T02：模型恢复→仅CANARY
- REL-06-T03：自审→403
- REL-06-T04：过期授权→阻断
- REL-06-T05：旧许可→拒绝

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。


---

# REL-07 · 授权到期与撤销治理

来源：O11-F06；R2 P09/P12/P25/P26/P32；02A共享契约。状态 L1 候选。

## 1 产品需求与边界
在商业授权失效时自动阻断调用，防止后台状态仍显示可用。 不属于实际供应商接入或价格上线授权。
## 2 UI与UX
授权中心按到期时间排序，显示有效起止、审查证据、地区、数据政策、提前提醒与撤销状态；模型发布页显示阻断原因。
## 3 前端实现
AuthorizationExpiryPanel props(providerId,authorizationId,version); emit revokeRequested(changeId); 时钟由服务端asOf提供；计时不依赖浏览器本地时间。
## 4 后端实现与事务
AuthorizationGuard 每次许可签发和领取均用数据库UTC检查当前active_authorization、APPROVED、END_USER_SERVICE、有效区间和用户服务地区；ExpiryScanner 提醒并将失效供应商置SUSPENDED；撤销经授权的安全人员可立即阻断。
## 5 API契约
GET /owner/providers/{provider_id}/release；POST /owner/providers/{provider_id}/release/revoke-authorization。精确字段见 openapi.yaml；申请返回202不等于生效，执行/查询返回真实状态。
## 6 数据库与领域实体
provider_registry;provider_authorizations;owner_change_requests;outbox。字段/索引见增量SQL和02A/R2原DDL；跨库不建外键，使用事件与受认证API。
## 7 业务规则、算法和状态机
有效时间 [valid_from,valid_until)；不依赖定时任务正确运行；授权范围UNKNOWN/DIRECT_ONLY不能开放学生服务；证据仅内部授权查看。
## 8 AI、算法与计费
管理动作使用确定性服务；无学生YC扣除。模型不得决定审核或改写发布状态；涉及在途费用沿原价格与原账本结算。灰度算法与许可按共享契约。
## 9 安全、异常与恢复
扫描延迟不影响领取门；授权变更后必须重新检查绑定版本；状态变更与审计原子提交，提醒事件可重投但通知去重。。独立权限、环境绑定、版本校验及脱敏审计见 INTEGRATION.md。
## 10 验收用例
- REL-07-T01：恰好到期→拒绝
- REL-07-T02：扫描服务宕机→仍拒绝
- REL-07-T03：地区不允许→拒绝
- REL-07-T04：授权撤销→所有子模型阻断
- REL-07-T05：授权续期→不自动恢复

证据：实际HTTP响应、数据库断言、mock上游计数、账本差异、操作截图。均尚未执行真实服务验收。
