# 14 · 测试、运维与生产部署

## CI/CD及候选质量门
PR→lint/typecheck→单测→MySQL/Redis集成→契约→E2E→依赖与密钥扫描→测试环境部署→审批→灰度→回滚。候选门：关键E2E全部通过、已发现高危漏洞零未解决、账本不变量零违反；性能目标在P00测基线后签核（示例非实测：普通API p95 500ms以内，AI按模型区分TTFT，错误率1%以内；RPO 24h/RTO 4h仅演练提案）。k6使用授权测试环境；记录CPU、内存、DB、请求分布、并发及原始结果。
故障演练：kill worker→lease过期恢复；Redis断开→权威DB不超额；供应商断流→UNKNOWN核查；MySQL备份恢复→行数与抽样哈希；旧版本前端与新接口兼容；SSE断开按序号重连。回滚不逆转不可逆迁移；先expand后contract。
