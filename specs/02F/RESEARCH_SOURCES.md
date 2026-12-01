# 02F 研究依据与设计边界

## 已核对的项目来源
本批逐文件核对了以下现有工程材料，而不是仅凭上一轮摘要推断：

- `Yanshi_R2_Core_Schema.sql`：`quota_grants`、`task_budgets`、`quota_reservations`、`quota_allocations`、`quota_ledger`、`approvals`、`audit_logs`、`outbox`、`inbox`、`idempotency_records`。
- `Yanshi_R3_Batch01/02_接口与数据库/owner_additive.sql`：`owner_change_requests`、`owner_change_reviews`、`owner_role_grants`。
- `Yanshi_R3_Batch01/R3_Batch01_Combined.md`：所有者审批状态机、双人分权、执行器、UNKNOWN对账、紧急限制性操作和单人创始人约束。
- `Yanshi_R3_02A/contracts/core_additive.sql`：`platform_probe_budgets`、`provider_probe_runs`；该预算仅服务供应商探测。
- `Yanshi_R3_02C/contracts/core_additive.sql` 与 `INTEGRATION.md`：`cost_versions`、`billing_cost_budgets`、`billing_cost_holds`、学生YC账本与平台成本的分离原则。
- `Yanshi_R3_02D/contracts/INTEGRATION.md`：Core为外呼授权权威，Python AI为运行时，Redis不是权威账本，Agent子调用必须走统一出口。
- `Yanshi_R3_02E/contracts/core_additive.sql` 与 `INTEGRATION.md`：质量资格、模型配置版本、发布门和平台专用评测外呼许可缺口。

## 外部技术依据

1. AWS Prescriptive Guidance, *Transactional outbox pattern*：同一数据库事务写入业务状态和outbox，发布可重复，消费者必须幂等；分布式多库场景使用Saga/补偿或对账，不宣称跨服务exactly-once。
   - https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html
2. IETF RFC 8705, *OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens*：可将访问令牌绑定到客户端证书，减少被窃取Bearer Token被其他工作负载重放的风险。
   - https://www.rfc-editor.org/rfc/rfc8705.html
3. OWASP API Security Top 10：重点关注BOLA、Broken Authentication、Broken Function Level Authorization、Unrestricted Resource Consumption、SSRF和Unsafe Consumption of APIs。
   - https://devguide.owasp.org/en/07-training-education/07-api-top-ten/
4. OpenTelemetry GenAI semantic conventions：提供模型操作、Token用量、Agent/工具调用等可观测字段。GenAI属性中部分值仍处于Development或已迁移状态；prompt/messages字段可能包含敏感个人信息，因此本项目只采用必要的低基数属性，不默认采集原始prompt/output。
   - https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md
   - https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-token-metrics.md
   - https://opentelemetry.io/docs/specs/semconv/how-to-write-conventions/
5. IETF RFC 8705：OAuth mTLS客户端认证与证书绑定访问令牌。
   - https://www.rfc-editor.org/rfc/rfc8705.html
6. OWASP API Security Top 10 (2023)：API4资源消耗、API5功能级授权、API7 SSRF、API10不安全API消费等风险。
   - https://owasp.org/projects/api-security-project
   - https://api-security.owasp.org/editions/2023/en/0x11-t10/

## 设计推导与明确限制

- 平台AI预算不是学生YC：两者计价单位、付款主体、审批人、退款/补偿路径均不同。
- 02A `platform_probe_budgets` 继续只负责供应商探测；02F新增通用平台AI预算，避免把探测预算偷偷扩展为无限用途。
- 平台预算使用02C `cost_versions` 的供应商采购价版本，不使用学生侧 `model_price_versions` / YC倍率。
- 02F新增平台内部调用授权和单次调用许可；不复用学生 `model_dispatch_permits`，不写学生 `quota_grants` / `quota_ledger`。
- `owner_change_requests` / `owner_change_reviews` 是所有者变更审批唯一申请与审核来源；R2 `approvals` 仍只用于用户/Agent操作确认。
- 统一审批执行器只执行代码中白名单注册的命令处理器，不执行任意SQL、shell、URL或管理员提交的脚本。
- 内部真实模型外呼必须同时具备：有效平台授权、预算预占、单次permit、工作负载身份、数据范围允许、供应商授权与凭据有效、EgressGuard放行。
- 当前没有真实业务代码、部署身份、生产数据库、供应商账单或运行时证据。本批SQL/API/测试为候选工程设计与参考逻辑，不是生产实现。
