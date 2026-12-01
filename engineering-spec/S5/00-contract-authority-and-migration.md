# S5 R1 权威合同与迁移总则
固定基线 6730cd175ff84fd8343a5cf45300e8229c6c84d9。实际读取冲突台账、D14–D17、02C INTEGRATION/core_additive.sql、02D INTEGRATION、02F REVIEW_ADDENDUM、R2 DATABASE/API相关行；结合已归档S2设计。01精确登记C01–C50，C37–43由台账段落还原为七条。不是50个独立生产缺陷，任何未迁移项不得标已关闭。分批 A总纲8/B计费11/C配置9/D任务6/E安全13/F证据3，按01记录实际分组。
## 规范优先级
用户确认的D14/D15/D17产品原则与D16运营需求优先于冲突的早期产品描述，但不自动废除02F安全阻断、03G撤回、03F可信验证及独立考试锁；02F补充优先其旧稿。S5是待审批的统一合同候选，不覆盖真实部署、不将尚未确认的细节变为用户决策。旧R2/02A–03H SQL/OpenAPI保留为历史迁移输入，未经差异审查不得串联执行。02C旧模型专属账务路径与新本地收费冲突的具体字段见02；未迁移前不得启用新计费/平台外呼。
## 权威数据域
|域|现有实体/责任|唯一写入方|禁止|
|---|---|---|---|
|身份、权限、考试|users、consents、权威教学锁|Core|AI/浏览器自授权限|
|任务、学习|plans、plan_tasks、focus、原作答/评分|Core|AI直接写库、完成任务即掌握|
|会员、资金、额度|memberships/orders、quota_grants/reservations/allocations/ledger|Core|第二余额、历史直接改账|
|AI出站与预算|run_dispatch_controls、model_dispatch_permits、02C/02F预算|Core|AI自行签发、Redis替代权威|
|AI计算与运行投影|agent_runs、steps、model_calls、tool_runs、run_events、payload|AI|调度状态冒充业务提交|
|内容、配置、发布|权威版本、owner_change_requests、执行回执|Core各域|任意配置脚本、双重生效指针|
|私人记忆和索引|AI派生内容及索引、Core授权/墓碑|各自领域|跨库直接写、恢复已撤回|
跨域引用用不可变ID、版本及授权核验，不建跨库外键。Redis/客户端均非业务事实。相同业务的手动UI与AI走同一固定命令；权限/计费purpose由Core决定。
## 迁移方法
先列旧表/字段/索引/接口/事件与消费者→明确保留/扩展/替代/禁用→在一次性MySQL验DDL及数据迁移→新旧读取对比、单一写路径→集成/并发/恢复→受控切换。不存在已部署新软件可直接迁移的证据。实际源代码及数据库未来须先审计；对未知历史用量不得补0。不能双写账本或跨库事务；事件按outbox/inbox去重并验版本。
本轮B/C提供核心逻辑合同，A建立总纲，D/E/F按01分派；后续做统一物理DDL、OpenAPI及事件Schema，不声称本轮已完成。
