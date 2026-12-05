# C6-01 · R8-07 专注计时与页面恢复

日期 2026-12-05（北京时间）。代码提交 `231b0e57e4dfc657758c63e3968198fb2a088361`、`b3c85514962b000abc66a4a7f9ada5001c7bbe0f`。依据 [R8-07 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-05-C5-835ed8ab-R8-reverification.md) 和 [PLAN-05 正式签核](https://github.com/2667598938/studyweave-ai/blob/d6b256c5e1abf688c99378def9e182da1c255b13/engineering-spec/product-freeze/reviews/PLAN-05-final-signoff.md)。

正在计时的页面以 `performance.now()` 累计，墙钟仅用于时间标记和差异检测。暂停排除暂停期。墙钟跳变、单调时钟停走和新页面恢复会提示核对，结束操作等待用户确认本机已计时长。跨页面恢复保留原计时段 ID 及最近检查点的累计值，恢复缺口留待人工处理。旧运行快照只恢复已累计部分。休息等待用户开始，倒计时和番茄钟专注按目标秒数封顶。新账户无需考试目标即可开始自由计时。

隔离环境在 V18 迁移完成后重启 Core 时，启动检查发现 V16 的 `plan_focus_segments` 缺少所属登记。补齐这张表的允许项，明确启用 A1 的进程才能接入已迁移的业务库。

## 开发者实测

| 验证 | 结果 | 范围 |
|---|---|---|
| `npm test` | 36 通过 | 含 31 项计时状态测试，覆盖时钟正负跳变、单调钟停走模拟、暂停、刷新、旧快照与确认逻辑。 |
| `npm run build` | 通过 | Vue、TypeScript 和生产构建。 |
| `mvn -Dtest=A1IsolationGuardIntegrationTest,A0DefaultProfileTest,PlanEvidenceIntegrationTest test` | 11 通过，0 失败、0 错误、0 跳过 | MySQL 8.0.46 实例上的迁移库启动守卫、默认隔离和学习计划回归。 |
| Chrome 158.0.8127.108 与真实隔离 Core/MySQL | 通过 | 正常重启 Core，使用模拟邮件完成测试账户认证。在无考试目标的 `/plan` 操作真实界面。注入墙钟前拨 600 秒，确认后记录 2 秒。真实重载显示待核提示，确认后仅恢复 2 秒。模拟跨过番茄钟边界，学习证据固定 1500 秒并等待开始休息。 |

本机检查点仍是客户端候选证据。服务端权威计时与跨端同步、物理设备休眠及移动浏览器、正式独立验收和生产验证为 `NOT_RUN`。PLAN-05 整项仍为部分实现。

## C6-01 启动守卫复核

[最新独立静态审计](https://github.com/2667598938/studyweave-ai/blob/3a7dc1f203269e5291710e329cb22e023233e84d/reports/2026-12-05-C6-88aa444-integration-and-a0-evidence.md) 审阅的统一分支为 `88aa444`，记录了同一 V16 表登记缺陷。业务分支 [2b75c9c](https://github.com/2667598938/studyweave-ai/commit/2b75c9cfe93cc0bce045dab3af09b472d36f7abf) 的迁移表覆盖测试原样迁入，保留 GLM 署名。

隔离 MySQL 从空库应用 V18 后，运行 `mvn -Dtest=A1IsolationGuardIntegrationTest,A0DefaultProfileTest,IsolationGuardTableCoverageTest test`，6 项通过。已迁移库允许显式启用 A1，默认 A0 拒绝业务库。测试在隔离库创建一张临时未知表，真实 Java 主入口非零退出并准确指出该表，随后清理测试表。A0 十二项正式验收仍按原矩阵执行。
