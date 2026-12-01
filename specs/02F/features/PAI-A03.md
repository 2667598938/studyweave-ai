# PAI-A03 · 平台用量证据与成本结算

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
把供应商真实计量证据转成可追溯平台采购成本。

财务与AI运营查看按provider/currency/purpose分组的实际成本、UNKNOWN、差异和证据来源。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
财务与AI运营查看按provider/currency/purpose分组的实际成本、UNKNOWN、差异和证据来源。

## 5. 前端组件与状态契约
UsageEvidenceDrawer展示billable tokens、cache read/write、reasoning包含关系、provider request id、normalizer版本和证据hash；不展示prompt。

## 6. 后端服务边界
Core PlatformSettlementService校验签发/领取链、usage normalizer、cost_version与预算hold；AI服务上传引用和hash，不得自报最终账本数。

## 7. 数据库与数据所有权
platform_ai_usage_evidence、platform_ai_usage_lines、platform_ai_settlements；hold和budget状态由Core写入。

## 8. API契约
POST /internal/platform-ai/permits/{id}/usage-evidence；POST /internal/platform-ai/permits/{id}/settlement；GET /owner/platform-ai/settlements/{id}。

## 9. 业务规则与不变量
unknown dimension、usage缺失、reasoning与output重叠不明、供应商无终态均UNKNOWN；结算证据hash冲突进入对账；实际成本不得按hold截断。

## 10. AI融合与模型执行边界
OpenTelemetry记录用量与延迟；账务结算以供应商可计费usage/账单为准，不用监控histogram推导账单。

## 11. 计费与资源控制
采购成本使用cost_versions；不经过YC计算；零费用也必须有可验证的零费用证据。

## 12. 安全、权限与隐私
仅计费服务与财务审核者访问证据；对象存储短签名；敏感请求内容不进事件和日志。

## 13. 异常处理与恢复
重复同hash幂等；不同hash建case；UNKNOWN保持reserved；settled后发现错账用单独调整/补偿流程，禁止改历史。

## 14. 测试与验收场景
T01相同回执重放；T02冲突回执；T03无usage不结算0；T04真实成本超cap冻结；T05reasoning包含输出不双算；T06账单与本地差异进入case。

## 15. 面试追问与技术含金量
- 技术点：['Usage normalization', '账务证据链', 'OpenTelemetry vs billing source of truth', '幂等结算', '为什么指标监控不能代替供应商账单？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
没有供应商真实sandbox/账单，所有业务结算场景NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-A03：平台用量证据与成本结算。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：把供应商真实计量证据转成可追溯平台采购成本。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
