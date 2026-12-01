# APR-01 · 审批动作策略与请求上下文快照

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
为每类后台变更定义允许角色、风险、审核人数、MFA新鲜度、TTL及处理器。

O02策略管理页只读显示action、风险、所需reviewer数、角色、MFA要求、handler、schema版本和policy hash。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O02策略管理页只读显示action、风险、所需reviewer数、角色、MFA要求、handler、schema版本和policy hash。

## 5. 前端组件与状态契约
ApprovalPolicyTable、PolicyDiffDrawer、RequestContextBadge；政策版本只读，编辑必须提交新版本审批。

## 6. 后端服务边界
Core ActionPolicyRegistry加载签名/批准的不可变policy；请求创建时写context快照；执行时重验policy状态和hash。

## 7. 数据库与数据所有权
owner_change_action_policy_versions、owner_change_request_context；复用owner_change_requests。

## 8. API契约
GET /owner/o02/action-policies；POST /owner/o02/action-policies/requests；POST /owner/changes/{id}/cancel。

## 9. 业务规则与不变量
policy包含action_key、schema_key/hash、handler_key、risk、required_reviewers、allowed roles、mfa_max_age、request_ttl、emergency_mode；未知action不受理。初始bootstrap policy由受控迁移/签名配置建立，后续变更由旧policy审批。

## 10. AI融合与模型执行边界
AI可解释规则但不能生成或激活policy；模型建议只能创建草稿。

## 11. 计费与资源控制
策略发布本地0学生YC；如需外部AI分析，必须走平台permit。

## 12. 安全、权限与隐私
权限检查由Core基于principal和有效role grant；请求body不能指定reviewer、actor或environment。

## 13. 异常处理与恢复
policy过期、target snapshot变化、schema hash不匹配、handler不存在均拒绝；不做宽松兼容。

## 14. 测试与验收场景
T01未知action拒绝；T02policy hash变更拒绝；T03环境错配拒绝；T04schema多余字段拒绝；T05bootstrap策略不能由无审批用户覆盖。

## 15. 面试追问与技术含金量
- 技术点：['RBAC/ABAC', '策略即代码与版本化', 'Hash canonicalization', '安全配置变更', '如何避免审批规则自身被绕过？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
候选policy结构待与现有角色服务和真实认证会话对接。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-01：审批动作策略与请求上下文快照。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：为每类后台变更定义允许角色、风险、审核人数、MFA新鲜度、TTL及处理器。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
