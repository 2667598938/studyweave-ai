# APR-04 · 紧急限制性审批与事后复核

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
提供受约束的止损路径，不将紧急权限变成生产绕过通道。

紧急操作必须选择incident、目标、限制性动作、影响范围、理由和MFA；页面明确“只减权，不恢复”。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
紧急操作必须选择incident、目标、限制性动作、影响范围、理由和MFA；页面明确“只减权，不恢复”。

## 5. 前端组件与状态契约
EmergencyStopDialog、ImpactPreview、PostReviewBadge；红色只用于真正紧急阻断；必须二次确认目标和环境。

## 6. 后端服务边界
Core EmergencyChangeService仅允许policy emergency_mode=RESTRICTIVE_ONLY的固定handler；创建owner_change_request/context并标emergency；同一executor执行；24h候选事后review到期告警。

## 7. 数据库与数据所有权
复用owner_change_requests/reviews/context/execution_jobs；新增字段在request_context记录emergency_incident_ref、post_review_due_at、post_review_state。

## 8. API契约
POST /owner/changes/emergency-restrictions；GET /owner/changes/{id}/post-review。

## 9. 业务规则与不变量
允许：模型/供应商阻断、凭据撤销、预算冻结、危险功能关闭、阻止新写入。禁止：提高预算、退款、发YC、改账、提权、导出私人数据、模型上架、恢复服务。

## 10. AI融合与模型执行边界
AI可以提供风险摘要但不能触发紧急动作；不能由模型判定“紧急”。

## 11. 计费与资源控制
冻结预算不抹掉在途真实成本；permit已CLAIMED继续结算。

## 12. 安全、权限与隐私
必须有紧急角色、目标scope、fresh MFA、incident ref和短有效期；紧急操作不扩大任何数据权限。

## 13. 异常处理与恢复
目标不支持restrictive action则拒绝；紧急权限过期拒绝；事后review缺失持续告警但不自动恢复服务。

## 14. 测试与验收场景
T01非白名单action拒绝；T02无MFA拒绝；T03错误环境拒绝；T04冻结后新permit拒绝；T05已领取permit仍结算；T06缺事后review告警；T07紧急路径不能恢复模型。

## 15. 面试追问与技术含金量
- 技术点：['Break-glass design', '最小权限与止损', 'MFA freshness', '安全审计', '如何区分紧急减权和危险提权？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
真实break-glass角色、告警与事后review流程未部署；生产应保持关闭。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-04：紧急限制性审批与事后复核。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：提供受约束的止损路径，不将紧急权限变成生产绕过通道。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
