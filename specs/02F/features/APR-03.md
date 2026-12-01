# APR-03 · 统一审批执行器与命令处理器注册表

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
将APPROVED申请可靠地转成受控域命令，追踪执行结果。

O02展示READY/RUNNING/SUCCEEDED/FAILED/UNKNOWN、执行fence、最近attempt、目标域回执；无“立即任意执行”按钮。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
O02展示READY/RUNNING/SUCCEEDED/FAILED/UNKNOWN、执行fence、最近attempt、目标域回执；无“立即任意执行”按钮。

## 5. 前端组件与状态契约
ExecutionTimeline、AttemptDrawer、ReconciliationPanel；retry按钮仅在执行器判定NO_SIDE_EFFECT且策略允许时出现。

## 6. 后端服务边界
Java Core ApprovalExecutor Worker；ActionHandlerRegistry白名单；LocalTxHandler与RemoteIdempotentHandler分型；复用outbox/inbox。

## 7. 数据库与数据所有权
owner_change_execution_jobs、owner_change_execution_attempts；复用owner_change_requests、owner_change_reviews、outbox、inbox、audit_logs。

## 8. API契约
GET /owner/changes/{id}/execution；GET /owner/changes/{id}/attempts；POST /internal/owner-change-executor/commands/{id}/ack仅服务间。

## 9. 业务规则与不变量
change_id+payload_hash是域命令幂等键；每次worker lease有fence；目标版本在执行时重查；UNKNOWN禁止自动重试；跨库使用事件和接收方inbox，不宣称全局exactly-once。

## 10. AI融合与模型执行边界
AI只可草拟申请与解释执行轨迹；绝不能调用执行器任意工具或拼装命令。

## 11. 计费与资源控制
执行平台AI预算的命令本身不得通过平台AI调用；执行器是确定性Java逻辑。

## 12. 安全、权限与隐私
worker使用独立service identity；action handler绑定最小权限；payload经过schema校验，禁止shell、任意SQL、任意URL和脚本。

## 13. 异常处理与恢复
本地事务失败回滚；远端响应丢失转UNKNOWN；接收方通过change_id查询；目标版本变化FAILED并要求重新申请。

## 14. 测试与验收场景
T01审批成功生成唯一job；T02重复outbox不重复副作用；T03worker崩溃fence旧worker写拒绝；T04远端超时UNKNOWN；T05UNKNOWN不盲重试；T06handler未知拒绝；T07同change_id不同payload冲突。

## 15. 面试追问与技术含金量
- 技术点：['Transactional Outbox', 'Inbox去重', 'Fencing Token', 'Saga与补偿事务', '为什么分布式系统不应承诺exactly-once？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
未连接真实域服务；job worker、outbox投递、故障注入均NOT_RUN。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 APR-03：统一审批执行器与命令处理器注册表。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：将APPROVED申请可靠地转成受控域命令，追踪执行结果。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
