# PAI-B01 · 平台AI预算账户与成本组合

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
创建按环境、项目、用途、供应商、币种和周期隔离的预算账户。

所有者/O12/O21；Finance Operator申请，Finance Reviewer审核，平台预算服务执行。页面为预算组合总览、币种分组、周期过滤、预算详情抽屉；cap/reserved/settled/overage/unknown分开显示。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
所有者/O12/O21；Finance Operator申请，Finance Reviewer审核，平台预算服务执行。页面为预算组合总览、币种分组、周期过滤、预算详情抽屉；cap/reserved/settled/overage/unknown分开显示。

## 5. 前端组件与状态契约
Vue3组件 PlatformBudgetPortfolio、BudgetEnvelopeTable、BudgetDetailDrawer；props为environment、purpose、provider、currency、asOf；emit requestCreate/requestAmend/freeze；无数据、0、UNKNOWN、STALE必须有不同状态。

## 6. 后端服务边界
Java Core PlatformBudgetService；Python只读投影。按provider+project+purpose+currency+window唯一；禁止跨币种直接相加；窗口半开[begin,end)，禁止重叠；新建必须绑定已批准change_id。

## 7. 数据库与数据所有权
platform_ai_budget_envelopes、platform_ai_budget_revisions；复用provider_registry、cost_versions、owner_change_requests。Core为唯一写权威。

## 8. API契约
POST /owner/platform-ai/budgets/requests；GET /owner/platform-ai/budgets；GET /owner/platform-ai/budgets/{id}。创建接口只返回change_id，不返回“已生效”。

## 9. 业务规则与不变量
预算维度服务端固定；cap为DECIMAL字符串；reserved+settled不得超cap；overage>0时FROZEN；预算周期和币种不可在amend中改变。

## 10. AI融合与模型执行边界
所有者AI可读取脱敏聚合预算，不可自行创建、提高或恢复预算。

## 11. 计费与资源控制
沿用02C cost_versions；采购价缺失、币种不明、供应商授权不支持purpose时拒绝预算启用。

## 12. 安全、权限与隐私
仅Finance Operator申请；Finance Reviewer独立审批；环境由Core运行配置决定，不信任body。

## 13. 异常处理与恢复
窗口重叠409；budget不存在404；cap格式不合法422；审批服务不可用503并保持申请草稿/未受理状态。

## 14. 测试与验收场景
T01同一维度窗口重复创建拒绝；T02不同币种分开；T03预算缺采购价不开放；T04无审批不能OPEN；T05无数据不显示0。

## 15. 面试追问与技术含金量
- 技术点：['Java BigDecimal/DECIMAL', 'MySQL唯一键与事务锁', '币种与预算维度建模', '管理后台财务可视化', '如何避免多租户/多环境预算串用？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
PAI-B01-T01..T05全部NOT_RUN；真实MySQL并发与财务口径核验后才能升级。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-B01：平台AI预算账户与成本组合。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：创建按环境、项目、用途、供应商、币种和周期隔离的预算账户。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
