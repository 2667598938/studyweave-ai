# PAI-A02 · 平台单次调用Permit签发与领取

**状态：L1候选工程规格；不是已实现功能。**

## 1. 产品目标与角色
将工作授权变成一次性、可核验、可结算的模型外呼许可。

平台Worker不面向普通用户；后台仅查看脱敏permit状态、拒绝原因和预算占用。

## 2. 功能边界
本功能只负责本规格列明的领域能力；不代替其他批次的供应商接入、学生YC计费、模型发布、评测资格或完整Agent DAG。跨模块动作必须通过明确API和版本引用，不允许直接改其他服务数据库。

## 3. 主流程
按申请/授权/预算/permit/执行/证据/结算的先后顺序运行；所有外部副作用均须在Core持久化授权后发生。状态未知时先查询权威状态，不进行盲目重试。

## 4. UI与视觉
平台Worker不面向普通用户；后台仅查看脱敏permit状态、拒绝原因和预算占用。

## 5. 前端组件与状态契约
PlatformCallTimeline显示ISSUED/CLAIMED/UNKNOWN/SETTLED；permit token只在服务间传递，浏览器不可见。

## 6. 后端服务边界
Core PermitService原子锁authorization、target、budget、provider authorization、credential和cost version；签发permit+hold；claim时再次校验；同主体同Idempotency-Key重放返回原claim，EgressGuard另设一次性send gate，避免claim响应丢失后重复外呼。

## 7. 数据库与数据所有权
platform_ai_call_permits、platform_ai_budget_holds；不复用model_dispatch_permits或billing_cost_holds。

## 8. API契约
POST /internal/platform-ai/permits；POST /internal/platform-ai/permits/{id}/claim；GET /internal/platform-ai/permits/{id}；POST /internal/platform-ai/permits/{id}/release。

## 9. 业务规则与不变量
permit绑定request_id、payload_hash、data_ref_hash、provider/model/credential版本、bundle/config hash、max_usage、max_cost、currency、expiry；每个permit只有一个claim；同一服务主体使用相同Idempotency-Key重试claim时返回同一claim_id（幂等恢复），不同主体或不同key冲突。EgressGuard对permit/claim持久化一次性SEND_STARTED闸门；任何worker重启不得再次外呼。claimed后绝不透明重试。

## 10. AI融合与模型执行边界
DispatchFacade/EgressGuard是唯一外呼出口；SDK自动重试关闭；服务端以mTLS+短时证书绑定Token识别调用者。

## 11. 计费与资源控制
permit签发前平台预算和授权target成本双重预占；无学生YC、无学生consent、无student model_dispatch_permit。

## 12. 安全、权限与隐私
服务主体只允许授权purpose与environment；permit audience限制到Core；token证书指纹绑定；网络策略拒绝其他服务直连供应商。

## 13. 异常处理与恢复
claim响应丢失或供应商响应未知→UNKNOWN；只有可信no-send proof才能release；旧permit过期不能claim；同request_id不同hash 409。

## 14. 测试与验收场景
T01同permit重复claim只成功一次；T02跨环境身份拒绝；T03学生permit不能调用平台API；T04LOCAL_ONLY拒绝平台私有数据外呼；T05claim后超时不重发；T06无hold不签发。

## 15. 面试追问与技术含金量
- 技术点：['RFC8705 mTLS绑定Token', '一次性能力令牌', '并发CAS与Fencing Token', '网络Egress allowlist', '如何处理permit被窃取/重放？']
- 需要能解释数据所有权、状态机、并发边界、幂等键、失败恢复和测试证据；只会讲页面功能不能证明工程能力。

## 16. 验收等级与证据要求
目前仅候选协议与参考逻辑；mTLS部署、Egress阻断、真实Core并发未验证。

达到L2需有真实代码、接口和数据库迁移；L3需自动化测试和运行日志；L4需真实MySQL并发、故障注入、安全测试及业务验收证据。文档、Mock和纯逻辑测试不能代替这些等级。

## 17. 可直接交给代码AI的开发提示词
```text
你现在只负责实现Yanshi R3功能 PAI-A02：平台单次调用Permit签发与领取。
开始前必须检查当前仓库的真实目录、技术栈、实体、API、迁移、权限和测试，不得假设本规范中的候选表已存在。
先输出需求到现有文件的映射表；发现与R2、Batch01、02A–02E冲突时先停止并报告，不得创建第二套学生账本、permit、Owner申请或review表。
实现范围：将工作授权变成一次性、可核验、可结算的模型外呼许可。。遵守本功能的状态机、字段、API、权限、锁序、异常处理与验收条件。Java Core是预算/审批/授权/permit/结算权威；Python AI只执行工作并维护运行投影；Vue3只负责交互展示；Redis不是账务权威。
先写迁移和测试，再写Service/Controller/Worker，最后接前端。所有写操作实现鉴权、环境隔离、幂等、版本检查、审计和明确错误码。跨服务使用Outbox/Inbox与接收方幂等；UNKNOWN不得盲目重试或释放。
禁止修改无关模块、任意SQL/shell/URL执行、记录密钥/原始prompt/私人学习内容、将模拟测试说成生产验收。
交付实际修改文件、迁移版本、接口样例、测试命令及原始结果、未完成事项和回滚方案；未运行的测试标NOT_RUN。
```
