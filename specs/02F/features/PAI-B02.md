# PAI-B02 · 平台预算修订、预占、结算与冻结

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
建立平台成本账户的cap变更、预占、结算、UNKNOWN和冻结恢复机制。

预算负责人申请cap、说明原因、提供成本依据；详情展示预算版本、有效期、冻结原因、待对账hold。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
预算负责人申请cap、说明原因、提供成本依据；详情展示预算版本、有效期、冻结原因、待对账hold。

## 5. 前端组件与状态契约
BudgetRevisionEditor、BudgetHoldTimeline、FreezeReasonPanel；按钮按权限显隐但服务端二次鉴权；cap变更前展示reserved/settled/overage影响。

## 6. 后端服务边界
PlatformBudgetLedgerService在Core事务中锁budget行；platform permit创建时同步hold；结算按cost_version重算；冻结恢复是单独owner change，不得由settlement自动解冻。

## 7. 数据库与数据所有权
platform_ai_budget_envelopes、platform_ai_budget_revisions、platform_ai_budget_holds、platform_ai_settlements；不写billing_cost_budgets（学生侧预算）或quota_ledger。

## 8. API契约
POST /owner/platform-ai/budgets/{id}/amendment-requests；POST /owner/platform-ai/budgets/{id}/freeze-requests；POST /owner/platform-ai/budgets/{id}/restore-requests；内部settle接口仅平台计费服务可调用。

## 9. 业务规则与不变量
reserve时检查cap-reserved-settled；UNKNOWN继续reserved；actual>hold记录真实actual、overage并冻结；降低cap不得小于reserved+settled+overage；新周期不吸收旧周期在途hold。

## 10. AI融合与模型执行边界
评测Runner、内容Worker、OwnerAssistant只通过Core预算服务获取可用额度，不可自行维护本地余额。

## 11. 计费与资源控制
成本使用02C cost_versions与normalizer版本；不使用学生YC倍率；金额以原币存储，跨币种换算另走汇率版本。

## 12. 安全、权限与隐私
预算变更须owner_change审批；紧急freeze可走限制性应急路径；restore必须独立审批。

## 13. 异常处理与恢复
结算证据未知保持UNKNOWN；供应商回执重复同hash幂等；不同hash进入reconciliation；冻结后禁止新permit但允许已有调用结算。

## 14. 测试与验收场景
T01并发hold不超cap；T02未知不释放；T03超额真实记账并冻结；T04预算恢复需新审批；T05重复settle不双记。

## 15. 面试追问与技术含金量
- 技术点：['Java事务与锁顺序', 'BigDecimal与币种最小单位', '财务账本不变量', 'Saga与UNKNOWN对账', '如何处理调用已经发出但响应丢失？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
纯逻辑参考测试可验证不变量；MySQL锁、供应商账单和崩溃注入均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-B02：平台预算修订、预占、结算与冻结。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：建立平台成本账户的cap变更、预占、结算、UNKNOWN和冻结恢复机制。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
