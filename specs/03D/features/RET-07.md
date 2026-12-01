# RET-07 · 检索服务与版本治理

状态：L1候选规格；不得视作生产完成。

## 1. 产品目标
统一学生搜索、页面Copilot和内部RAG检索入口，并提供可追溯策略切换。

## 2. 业务范围与边界
Core持有策略版本、活动指针及角色权限；AI持有运行记录与路线证据。检索本身不启动模型生成，不执行写业务工具。

## 3. 正常业务流程
Java RetrievalFacade签发权限快照、选择政策、校验版本；Python orchestrator限时并行、合并、二次检查；激活经02F审批和CAS。；按 API 约定输出；最终结果以权威版本与记录为准。

## 4. UI布局
用户搜索页、后台检索策略页及run诊断页；展示空结果/降级/失败不同状态；后台仅看脱敏统计，无默认私人查询全文。

## 5. UX交互
SearchResultList、RetrievalStatus、PolicyDiff；查询运行状态通过run id获取，网络重连只读取既有run。

## 6. 前端组件与状态
SearchResultList、RetrievalStatus、PolicyDiff；查询运行状态通过run id获取，网络重连只读取既有run。；明确 loading/empty/error/stale 四类界面。

## 7. Java Core职责
Core提供身份、授权快照、策略版本及审计；不直接执行检索模型。

## 8. Python AI职责
Java RetrievalFacade签发权限快照、选择政策、校验版本；Python orchestrator限时并行、合并、二次检查；激活经02F审批和CAS。

## 9. API契约
GET /v3/retrieval/runs/{id}；POST /v3/retrieval/policies；GET /v3/retrieval/policies/{id}；POST /v3/retrieval/policies/{id}/activation-requests；不在激活接口直接修改头。

## 10. 数据库与字段
sw_retrieval_policy_versions、sw_retrieval_policy_heads、sw_retrieval_runs；异步事件复用Outbox，不另建用户账本。

## 11. 算法与参数
candidate policy: per-route topK、deadline、subject scope、RRF c、reranker profile、threshold、允许降级条件；hash绑定全部。缓存key含principal、scope epoch、generation set、query hash、policy，命中也重验。

## 12. 计费与资源
本地免费；外部路径按许可；统计调用费用不能混为用户YC和供应商金额。

## 13. 安全与隐私
owner审批、独立审核、服务身份；私人ACL未完成前禁止正式私人检索。外部出站仍依赖02F修订。

## 14. 异常恢复
CAS冲突→409；取消后不创建新外呼；同run id重复读取不重算；策略撤销使未发出的外呼阻断。

## 15. 测试证据
并发CAS、幂等、版本切换、超时、调用隔离与日志脱敏测试。

## 16. 验收标准
以下场景均为计划中的集成验收，参考逻辑测试另列：
- RET-07-AT01: 策略版本冲突
- RET-07-AT02: 同请求异payload
- RET-07-AT03: 权限不足
- RET-07-AT04: 取消不重发
- RET-07-AT05: 缓存epoch失效
- RET-07-AT06: 权威不可达
