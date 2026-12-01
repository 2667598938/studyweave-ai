# PAI-A01 · 平台AI工作授权Envelope

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
为一次平台内部AI项目授予有边界的目的、数据、模型、次数和期限。

O12/O15/O14等模块的项目负责人申请：purpose、environment、dataset hash、data class、model target、调用次数、总成本、有效期。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O12/O15/O14等模块的项目负责人申请：purpose、environment、dataset hash、data class、model target、调用次数、总成本、有效期。

## 5. 前端组件与状态契约
PlatformAuthorizationWizard分步骤：项目/目的→数据来源和等级→模型目标→预算向量→风险预览→提交审批；禁止自由填写任意scope。

## 6. 后端服务边界
Core AuthorizationService负责授权状态、目的白名单、target列表与预算绑定；AI域只保存authorization_id引用和工作项状态。

## 7. 数据库与数据所有权
platform_ai_authorizations、platform_ai_authorization_targets；跨AI库run_id只存opaque work_ref，不建跨库FK。

## 8. API契约
POST /owner/platform-ai/authorizations/requests；GET /owner/platform-ai/authorizations/{id}；POST /owner/platform-ai/authorizations/{id}/revocation-requests。

## 9. 业务规则与不变量
授权绑定project_key、purpose、environment、data_scope、dataset_hash、policy_hash、expires_at、max_calls；每个target绑定provider/model/bundle hash/cost version/budget/currency/call cap/cost cap。授权不可原地扩大；扩大需新申请。

## 10. AI融合与模型执行边界
评测/索引/内容生成服务按服务身份调用；模型不得通过Prompt要求扩大授权；AI服务不能自报actor。

## 11. 计费与资源控制
允许SYNTHETIC、LICENSED_PUBLIC、INTERNAL_REDACTED；PRIVATE_USER_CONTENT默认拒绝；SECRET_OR_CREDENTIAL永不允许进入模型payload。

## 12. 安全、权限与隐私
AI Operator申请，独立Reviewer审批；scope由服务端policy映射；许可撤回需实时Core阻断。

## 13. 异常处理与恢复
dataset撤回、许可过期、bundle hash变化、policy失效、预算冻结均阻断新permit；已领取调用进入在途结算。

## 14. 测试与验收场景
T01目的越权拒绝；T02私密用户内容默认拒绝；T03跨环境拒绝；T04超次数拒绝；T05授权过期实时拒绝；T06模型target不匹配拒绝。

## 15. 面试追问与技术含金量
- 技术点：['OAuth service identity', 'ABAC/RBAC组合授权', '数据分类与最小化', '不可变授权快照', '为什么不能只靠服务账号角色？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
当前无真实身份注册表、数据许可服务和Core执行器；所有真实授权均BLOCKED。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-A01：平台AI工作授权Envelope。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：为一次平台内部AI项目授予有边界的目的、数据、模型、次数和期限。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
