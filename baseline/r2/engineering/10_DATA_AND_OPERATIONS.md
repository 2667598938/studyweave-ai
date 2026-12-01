# 数据平台、运营、可观测性与部署

## 数据链
Core与AI分别写业务库，事务Outbox发最小必要事件，ETL消费去重写ODS→DWD（清洗事件）→DWS（用户日/科目周汇总）→ADS（报告/运营）；首期MySQL只读副本或导出+Python/DuckDB，规模证明再Kafka/Flink/ClickHouse。禁止把生产业务库当BI任意大扫描。数据事件含schema_version、event_id、匿名/假名用户标识、occurred_at、ingested_at、source、trace_id、resource_version。版本变更向后兼容；删除传播到分析表、训练数据和索引。指标口径登记分母、时间窗、过滤、时区、迟到事件和刷新时间。

学习指标：独立正确率=独立有效作答正确数/有效独立作答数，辅助正确率单列，样本不足显示未知；周闭环用户=完成有效学习并独立检测且在可观测期限内复测的用户，不等于全部活跃；留存按注册或激活 cohort 分开；AI任务成功以真实任务回执，错误放行/覆盖/误拒绝并报；本地命中率只计有真实回执且provider_calls=0的请求。商业指标：付费用户、实际收入、退款、供应商净成本、质量复核成本、YC用量、UNKNOWN账本；不得用模拟数据当业绩。

## 部署拓扑
Nginx HTTPS→静态Vue/同源API→Core/AI，内部服务私网，MySQL与Redis不暴露公网；对象存储用短期签名URL，服务账户最小权限。AI worker、Core outbox worker可独立扩展；先Docker Compose测试/试点，Kubernetes仅有规模与运维需求时考虑。开发、测试、预发、生产使用独立库、凭据、支付开关；生产禁止mock provider。环境变量只含引用，不入git；日志与配置不回显密钥。健康探针分liveness与readiness，依赖故障降级、短期不接受新任务，已接受任务持久化。

配置清单：CORE_DB_DSN、AI_DB_DSN、REDIS_URL、OBJECT_BUCKET、JWT_ISSUER、JWT_AUDIENCE、JWT_KEY_REF、PROVIDER_KEY_REF_*、PAYMENT_MODE、WECHAT_CERT_REF、AI_EXTERNAL_ENABLED、MAX_TASK_YC、MODEL_TIMEOUT_MS、MAX_TOOL_STEPS、ALLOWED_ORIGINS、LOG_LEVEL、OTEL_ENDPOINT。开发默认MOCK与AI_EXTERNAL_ENABLED=false，生产启动必须检查商用授权与配置有效性，不提供假密钥。固定时区UTC，业务显示按用户时区。Nginx SSE关闭代理缓冲并设合理超时，上传和API限额不同；TLS和CORS/CSRF按部署检查。

## CI/CD与发布
PR：lint/typecheck→单测→SQL迁移空库/旧版本→Testcontainers→API契约→Playwright关键路径→安全/许可证→制品构建。合并以小批次、版本化迁移和回滚方案为条件。预发使用脱敏测试数据，实际跑模型仅限授权预算；上线先canary/feature flag，监测错误率、延迟、账本不变量、未知用量与用户反馈。数据库expand-contract，应用版本可回滚但新数据语义不可自动回滚，必须事先演练。生产发布、真实支付和删除需独立批准。

## SLO与事故
候选：业务读API p95≤500ms（定义设备/并发/数据规模），本地路由p95≤500ms（不含用户交互等待），可用性99.5%月度作为试点讨论值，AI首字延迟按模型单列。监控 HTTP错误率、p95、DB池/锁等待、Redis队列、Outbox backlog、SSE断线、Agent UNKNOWN、模型成本、教学验证FAIL、上传失败、缓存权限撤销。OpenTelemetry trace贯穿浏览器requestId→Core→AI→工具→账本，Prometheus/Grafana告警；禁止监控标签含用户ID或文本高基数。备份候选每日全量+binlog，RPO/RTO由成本和恢复演练确定；至少测试单库恢复、对象恢复、事件回放、账本重建。事故分级：资金/越权/严重教学错误立即停相关能力、保全证据、核对受影响范围、修复回归、通知、复盘。平台不隐瞒失败。
