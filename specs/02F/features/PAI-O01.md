# PAI-O01 · 平台AI成本、授权与异常运营中心

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
为O12/O15/O14/O21提供统一的只读运营视图和异常处理入口。

按环境、purpose、provider、币种查看预算cap/reserved/settled/overage、授权有效期、permit状态、UNKNOWN、审批执行状态。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
按环境、purpose、provider、币种查看预算cap/reserved/settled/overage、授权有效期、permit状态、UNKNOWN、审批执行状态。

## 5. 前端组件与状态契约
PlatformAiOpsDashboard、PurposeCostTable、PermitSearch、UnknownHoldQueue、ApprovalExecutionQueue；所有值带as_of、freshness、currency和source。

## 6. 后端服务边界
Core提供预算/permit/审批投影；AI域提供脱敏运行摘要；跨服务只读API，不直连AI数据库。

## 7. 数据库与数据所有权
不新增权威账本表；查询复用02F预算/permit/approval表和现有run/trace投影。

## 8. API契约
GET /owner/platform-ai/overview；GET /owner/platform-ai/permits；GET /owner/platform-ai/reconciliation；GET /owner/changes/{id}/execution。

## 9. 业务规则与不变量
不同币种分开展示；UNKNOWN不能计0；缺数据显示UNKNOWN/STALE；监控指标不代替账务结算。

## 10. AI融合与模型执行边界
Owner Assistant只可查询白名单指标和脱敏聚合，不可直接读取私人提示词、用户笔记或调用执行器。

## 11. 计费与资源控制
按purpose显示真实供应商成本；02A probe成本单列，不重复纳入02F。

## 12. 安全、权限与隐私
Finance/SRE/AI Operator按scope授权；导出需独立审批；高基数ID不做Prometheus标签。

## 13. 异常处理与恢复
上游不可用保留上次值并标时点；Core不可用时禁写；UNKNOWN超时升级人工，不自动释放。

## 14. 测试与验收场景
T01多币种不混加；T02无数据非0；T03probe成本不重复；T04无权限不能查详细permit；T05私有payload不出现在日志。

## 15. 面试追问与技术含金量
- 技术点：['OpenTelemetry GenAI metrics', '低基数指标设计', '财务读模型与数据新鲜度', 'RBAC/ABAC', '如何让可观测性不泄露prompt？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
只有静态页面和模拟数据可演示；真实指标接入、权限联调和运营SLO均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-O01：平台AI成本、授权与异常运营中心。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：为O12/O15/O14/O21提供统一的只读运营视图和异常处理入口。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
