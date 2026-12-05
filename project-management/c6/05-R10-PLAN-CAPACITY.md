# C6-01 · R10 计划容量回归

日期 2026-12-05（北京时间）。代码提交 `864caa47945c953c01cb44a641c0732d002f5389`。依据 [R10 独立审计发现](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-05-C5-bc666a5-8202f5e-incremental-review.md) 和 [PLAN-03-R1 §2–3](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/PLAN-03-R1.md)。

- R10-01。可用及占用窗口均按实际日期分片。恰好到 `00:00` 时只保留当日部分，允许窗口出现在最后一天。实际跨过午夜时仍需提供次日事实。
- R10-02。预览最多支持 31 个连续日期。合同规定当地日历、七天滚动试行及自定义阶段，未指定固定周起始日。预览采用用户所选的开始日期为锚点，每七个日期分别应用周上限，末尾不足七天的窗口同样应用上限。API 返回分周结果，界面显示同一口径。存在未知日时，相关分周和总容量继续标示为已知下界。

## 开发者实测

| 验证 | 结果 | 覆盖 |
|---|---|---|
| `mvn -Dtest=PlanCapacityTest,PlanEvidenceIntegrationTest test` | 22 通过，0 失败，0 跳过 | 15 项容量算术测试及 7 项隔离 MySQL 8.0.46 / Spring HTTP 集成测试。覆盖午夜端点、跨日需次日、跨年分周及 31 日范围。经认证的八日预览返回两周净容量 120 与 45 分钟，总容量 165 分钟。 |
| `npm test` | 30 通过 | 日期及请求映射、计划和专注状态回归。 |
| `npm run build` | 通过 | Vue TypeScript 与前端生产构建。 |
| 浏览器端到端、独立复验、生产验证 | NOT_RUN | 待实际环境验证。 |

PLAN-03 整项仍为部分实现，阶段排程、排程不可行解释和动态重排仍待交付。
