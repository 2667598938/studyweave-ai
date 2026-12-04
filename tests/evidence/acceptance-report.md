# AUTH-A0 验收报告（实测记录，2026-12-04）

分支：`feature/auth-a0-foundation`，基线 HEAD `08449e5`
（2026-12-02 "docs: approve LEARN06 and offline assets…"）。
范围：仅 AUTH-A0 隔离基础；本地提交；未推送、未合并；A1 未动。

状态说明：PASS = 真实跑通；PARTIAL = 已跑通的部分证据在手，剩余部分
被环境阻塞（见 known-issues.md 8）；BLOCKED = 未跑，原因见条目。
静态（只读代码/配置）与实测已区分标注，不把静态当成跑通。

## 逐项结果

| ID | 场景 | 状态 | 证据 |
| --- | --- | --- | --- |
| A0-01 | checkout 基线及规范 | PASS | 本报告头；`git log -1` HEAD 08449e5；handoff R4 / 验收 CSV / 授权文件均在位（engineering-spec/product-freeze/reviews/） |
| A0-02 | 依赖版本锁 | PASS | `docs/implementation/version-lock.md`：工具链实测版 + 应用实际解析版（Spring Boot 3.5.16、Spring Framework 6.2.19、Tomcat 10.1.55、Flyway 11.7.2、mysql-connector-j 9.7.0、Vue 3.5.47、Vite 7.3.8）+ OSV CVE 查询 + 许可证；`tests/evidence/dependency-list.txt`（真实 repackaged jar 的 44 个运行时 jar） |
| A0-03 | 干净构建 | PARTIAL | Core：`mvn -o clean package -DskipTests` exit 0（4 次，见 core-build-skipTests-*.log；27M repackaged jar）。Web：`npm run build` exit 0（3 次，见 web-build-2.log / a0-12-web-build.log）。完整 `mvn package`（含测试）目前失败——不是编译问题：测试能编译能跑，2 个测试因 Java TCP 被沙箱拦截、上下文连不上 MySQL 而 error（见 surefire 报告摘要与 mvn-debug-surefire-1.1.log）。测试本身待 other_tcp 放行后重跑 |
| A0-04 | 重复构建 | PASS | Core 连续构建插件版本完全一致（build3/build4 日志 diff 为空）；Web 两次构建产物哈希一致（index-B6W7PZTf.js、index-CphlysNq.css）。jar 文件哈希两次不同，仅因 zip 条目带构建时间戳（MANIFEST 2026-12-04 04:48），属已解释差异，非版本漂移 |
| A0-05 | 隔离 MySQL | PASS | 隔离 mysqld（127.0.0.1:13306，库 studyweave_a0，用户 studyweave_a0，MySQL 8.0.46）上 `SHOW TABLES` 返回空；A0-12 重建后再次验证仍为空。仅系统库 + studyweave_a0，无业务表 |
| A0-06 | 迁移工具空库 | BLOCKED | 空库已验证、迁移目录 `db/migration/` 为空（除 README）、未执行任何历史 R2 SQL、未建业务表。但 Flyway 的空库基线 migrate 本身无法在 Java 进程内跑——JDBC 被沙箱拦截（见 known-issues.md 8）。待 other_tcp 放行后：起 Core 一次，核查仅生成 flyway_schema_history |
| A0-07 | 错误 DB 配置 | PARTIAL | 错误端口（13307）启动：Flyway 连接失败 → 上下文失败 → 进程 exit 1，从不进入就绪状态（a0-07-wrong-db.log）。符合“readiness 真实失败”。但本机无法区分正误配置——正确配置目前报同一错（correct-config-blocked.log），需 other_tcp 放行后重测 |
| A0-08 | 缺少配置或 secret | PASS | 不设任何 `STUDYWEAVE_DB_*` 启动：`main()` 显式检查立即抛 `IllegalStateException: AUTH-A0: missing required configuration STUDYWEAVE_DB_URL (no default; refusing to start)`，exit 1，无回退、无默认库（a0-08-no-config.log）。另注：Spring 占位符本身不会 fail-fast（初版曾原样透传给驱动），已改显式检查 |
| A0-09 | 网络隔离 | PARTIAL | 静态+运行态核查：`server.address=127.0.0.1:8080`；MySQL `bind-address=127.0.0.1:13306`；`ss` 只见 127.0.0.1 监听（13306/18080 代理）；应用本身不发起任何出站调用；Docker 部分未执行（见 docker-deviation.md）。运行时“禁止外部出站”的完整验证需 Core 能起，待 other_tcp 放行后补 |
| A0-10 | 仅基础路由 | PARTIAL | 静态：代码中无任何业务 Controller，只暴露 actuator health（`management.endpoints.web.exposure.include=health`）；冒烟测试对 8 条业务路径断言 404（/api/auth/login、/api/auth/register、/api/account、/api/payment、/api/ai、/api/owner、/login、/actuator/env）。实测 curl 检查待 Core 能起后补 |
| A0-11 | 前端 shell | PARTIAL | 真实截图 `a0-11-web-shell.png`：Playwright + 缓存的 chromium headless shell（Chrome 159）实拍 1280×800，shell 正常渲染，Core 未就绪时显示真实错误态（readiness: HTTP 500 + 重试按钮），“未实现的功能”清单在列，无假登录/假渠道。Core 就绪态（UP）截图待 other_tcp 放行后补拍 |
| A0-12 | 清理重建 | PASS | 停隔离 MySQL（exit 0）→ `rm -rf infra/local/data apps/core/target apps/web/node_modules apps/web/dist`（exit 0）→ MySQL 重新初始化（exit 0，SHOW TABLES 仍空）→ `npm install` exit 0 → `npm run build` exit 0（产物哈希不变）→ `mvn -o clean package -DskipTests` exit 0（27M jar）。日志：a0-12-*.log。Docker 合成卷重建未执行（容器无法运行，见 docker-deviation.md） |

## 未解决的问题（需用户/Owner 拍板）

1. **other_tcp（最大阻塞）**：Java 进程 TCP 被沙箱拦截，JDBC 连不上
   MySQL，Core 无法启动。A0-06、A0-10 实测、冒烟测试 DB 断言、A0-11
   UP 态截图、A0-07 的区分性重测都卡在这里。解除办法：用户在 Muse
   设置 → Permissions → Direct network protocols 把 other_tcp 由 Deny
   改为 Ask/Allow；代码与配置无需改动，之后按 runbook §2 重跑。
   （若用户不改，则 A0 验收只能停在本次 PARTIAL/BLOCKED 状态。）
2. **Docker 偏差（需 Owner 定夺）**：`infra/local/docker-compose.yml`
   未执行；隔离 MySQL 用本地独立 mysqld 以相同参数执行。见
   `docs/implementation/docker-deviation.md`。是否接受此偏差代替
   Compose，需 Owner 决定。
3. **mvnw 不可用**：wrapper 本身是 Java，沙箱拦截其 TCP，无法下载
   Maven 发行包；本机系统 Maven 3.8.7 与目标版本一致，已改用系统
   `mvn -o`。`mvnw` 文件保留在仓库中供有网络的环境使用。

## 证据清单（tests/evidence/）

- acceptance-report.md（本文件）、dependency-list.txt
- core-build-skipTests-1/2/3/4.log（Core 构建，exit 0）
- web-build-2.log、a0-12-web-build.log（Web 构建，exit 0）
- a0-08-no-config.log（A0-08）、a0-07-wrong-db.log（A0-07）
- correct-config-blocked.log（正确配置亦失败，证明沙箱阻塞）
- mvn-debug-surefire-1.1.log（`mvn -X`，已脱敏，含 surefire 领域
  plexus-utils 1.1 的来源证据）
- a0-11-web-shell.png（A0-11 截图）
- a0-12-mysql-reinit.log、a0-12-npm-install.log（A0-12）
- maven-fetch-summary.txt（离线仓库：620 构件，0 失败）
- run-tests.sh（测试入口，待 other_tcp 放行后可用）

## 说明

- 冻结的验收 CSV（`engineering-spec/product-freeze/reviews/
  AUTH-A0-acceptance-R4.csv`）未改动：其 `actual` 列仍为 NOT_RUN。
  本报告是 A0 交付的验收记录；是否把结果回填 CSV 由 Owner 定。
- A1 仍 BLOCKED，未动：A0 验收未完成、A1 合同未冻结、Owner 未授权。
