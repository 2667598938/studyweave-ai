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
