# AUTH-A0 规范映射（读证据）

实施分支：`feature/auth-a0-foundation`，基线 HEAD `08449e5`（2026-12-02）。
A0 权威文件（均在 `engineering-spec/product-freeze/reviews/`）：

| 文件 | 用途 | 关键约束 |
| --- | --- | --- |
| AUTH-A0-owner-authorization.md | Owner 授权（原指派豆包；2026-12-04 用户改为 Muse 为开发方） | 只允许工程底座、依赖、构建、独立测试 MySQL/Redis、合成隔离、测试、迁移工具空库演练；不允许业务认证、真实邮件、生产数据、外部 AI、收费、正式 DB 迁移、推送或合并 |
| AUTH-A0-implementation-handoff-R4.md | 实施交接 | 布局 apps/core、apps/web、infra/local、tests/evidence、docs/implementation；本地分支、不推；隔离、健康真实、Web 仅基础 shell |
| AUTH-A0-acceptance-R4.csv | 12 项验收 A0-01~A0-12 | 全部 NOT_RUN → 本次逐项实跑，见 tests/evidence/acceptance-report.md |
| AUTH-G0-review-R4.md | G0 审查 | A1 NOT_READY 成立，不阻 A0；全局 S7 不关闭 |

继承规范（handoff §1）：`docs/ARCHITECTURE.md`、`baseline/r2/engineering/05_BACKEND_JAVA.md`、
`CONTRIBUTING`、`engineering-spec/START_HERE`、ACCOUNT01、AUTH01–20、S1/S2/S5/S7。
本 A0 只取其中与隔离基础直接相关的部分（Java 21 + Spring Boot 3.x、Vue3/TS、
MySQL 8、Flyway 单一迁移工具）；不实现任何业务契约，不冻结任何合同。

## 映射

| Handoff 要求 | 本次实现 |
| --- | --- |
| apps/core：Java 21、Spring Boot 3.x、Maven wrapper | apps/core，Spring Boot 3.5.16，Java 21，mvnw（Maven Wrapper） |
| apps/web：Vue3、TS、Vite、Pinia，单一包管理器及锁 | apps/web，Vue 3.5.47 + Vite 7.3.8 + Pinia 4.1.0 + TS 5.9.3，npm + package-lock.json |
| infra/local：隔离 Compose | docker-compose.yml（MySQL 8.0.46 digest 锁定）；本 VM 容器无法运行，见 docker-deviation.md，执行路径为本地独立 mysqld |
| tests/evidence | tests/evidence：命令与输出原文、acceptance-report.md |
| docs/implementation | 本目录：version-lock.md、docker-deviation.md、spec-mapping.md、runbook.md、known-issues.md |
| 单一 ORM，A0 只验证连接，不写认证 repository | 仅 spring-boot-starter-jdbc（DataSource 健康检查），无 JPA/其他 ORM，无 repository |
| 单一迁移工具，空库基线演练，不执行历史 R2 SQL、不建业务表 | Flyway 11.7.2（Boot 3.5.16 管理版），db/migration 为空目录，baseline-on-migrate |
| 健康/readiness 真实，非 health 业务路由 404/禁用 | Actuator health + readiness（含 db 指示器）；无任何业务 Controller；测试断言 /api/auth 等 404 |
| Web 仅基础 shell 和错误页面，无假登录/账户/验证码/AI/Owner | App.vue：Core 状态卡 + 未实现清单 + 错误态；无路由、无登录表单 |
| 缺配置拒启、不回退生产、不提交密钥、日志脱敏 | DB 配置无默认值（缺 env 则启动失败）；密码只走环境变量；证据中密码已脱敏 |
| 只绑定 loopback、拒绝运行时外网 | Core server.address=127.0.0.1；MySQL bind 127.0.0.1:13306；Web 127.0.0.1 |
| 本地提交审查，不推送、不合并 | 仅本地分支 feature/auth-a0-foundation；无 remote 操作 |
