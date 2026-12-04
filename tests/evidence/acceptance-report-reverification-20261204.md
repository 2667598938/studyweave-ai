# AUTH-A0 复验与整改报告（WorkBuddy 独立执行，2026-12-04）

执行者：WorkBuddy（接管 Muse 后的 C4 双代理模式）。本报告是对
`acceptance-report.md`（Muse 报告，6 PASS / 5 PARTIAL / 1 BLOCKED，
受其沙箱 Java TCP 拦截限制）的**真实环境复验与缺陷整改记录**。

基线：`development/chatgpt-c4-core` @ `16119bc83b253d7aa66d8843be3ed06cfb9f0922`
（接管起点为 `development/muse-continuous-20261204` @ `48ed28b`）。
本机环境：Ubuntu 24.04、Oracle OpenJDK 21.0.2（锁文档为 21.0.13.1，
apt 源不可达故用二进制包，**如实登记为环境偏差**）、Maven 3.10.0（锁
3.8.7，同样登记偏差）、Node v22.22.3、npm 10.x。构建经
mirrors.tencent.com Maven 镜像在线完成（依赖与锁版本一致）。

复验方法：不信任 Muse 证据，全部在本机重跑。PASS 判定一律要求
真实运行证据（命令、退出码、HTTP 响应、SQL 输出、DOM dump），
静态核查单独标注。不修改冻结的验收 CSV（其 actual 列仍 NOT_RUN，
是否回填由 Owner 决定）。

## 整改内容（对应 06-A0-INDEPENDENT-REVIEW-20261204.md）

| 审计项 | 整改 | 文件 |
| --- | --- | --- |
| C4-AUD-02 | healthcheck 改为真实认证 SQL 探针（`SELECT 1`）+ 修正 `$$MYSQL_PASSWORD` 变量名；镜像引用支持 `${STUDYWEAVE_MYSQL_IMAGE:-官方digest}`，默认保持原 digest 锁定 | infra/local/docker-compose.yml |
| C4-AUD-03 | 密码强制 `[A-Za-z0-9!%+_-]+` 白名单校验（拼接前拒绝）；仅首次初始化允许无密码 root，已有数据目录拒绝回退；密码不落盘不打印 | infra/local/run-isolated-mysql.sh |
| C4-AUD-04 | 测试入口改为外层记录器：完整日志、Surefire XML、真实退出码落盘 `tests/evidence/run-tests-<时间戳>/`，失败不吞错 | tests/evidence/run-tests.sh |
| C4-AUD-05 | 停止脚本验证 PID 真实身份（/proc cmdline 含 mysqld + 本 datadir）才发信号；超时未停退出码非 0；socket 残留告警；仅确认后声称停止 | infra/local/stop-isolated-mysql.sh |
| C4-AUD-06 | health store 增加 5s AbortController 超时、区分超时/无响应错误态 | apps/web/src/stores/health.ts |
| 新发现 A0-07 缺陷 | readiness 组未含 db 组件：DB 断开 36s 后总 health=DOWN 但 readiness 仍 UP，违反"DB 断开后 readiness 非 UP"。修复：`management.endpoint.health.group.readiness.include: readinessState,db`；修复后实测断开转发 readiness→DOWN，恢复→UP，测试套件无回归 | apps/core/src/main/resources/application.yml |

## 12 项复验结果

| ID | Muse | 本次复验 | 证据要点 |
| --- | --- | --- | --- |
| A0-01 | PASS | PASS（复验） | 仓库真实克隆；基线/合同/授权文件在位；分支切换至 C4 分支 |
| A0-02 | PASS | PASS（复验+偏差登记） | 构建日志显示 Spring Boot 3.5.16、Flyway 11.7.2 等与锁一致；JDK 21.0.2/Maven 3.10.0 与锁版本差异已登记 |
| A0-03 | PARTIAL | **PASS** | `mvn -B test` 真实通过：Tests run 2, Failures 0, Errors 0, Skipped 0（两份证据：run-tests-20261204T090215Z、T090428Z）；web `npm run build` exit 0 |
| A0-04 | PASS | PASS（复验） | CSS 哈希不变（index-CphlysNq.css）；JS 哈希 index-B6W7PZTf.js→B1WXmJn6.js，**唯一原因是 C4-AUD-06 修复改变了源码**，属已解释差异 |
| A0-05 | PASS | PASS（Compose 路径） | digest 拉取镜像 sha256:7dcddc01…（与 Compose 锁一致）；重建卷后 `SHOW TABLES` 零表、information_schema 业务表零行 |
| A0-06 | BLOCKED | **PASS** | Core 真实启动；Flyway 11.7.2 日志：创建 flyway_schema_history、空 schema 跳过 baseline；库中唯一表为 flyway_schema_history（0 行）；无业务表、无历史 R2 SQL |
| A0-07 | PARTIAL | **PASS（整改后）** | 错误端口启动：Flyway 连接失败→上下文取消（a0-07 复跑）；正确配置 readiness=UP；运行中断开 DB：总 health DOWN、（修复后）readiness DOWN；恢复转发后回 UP |
| A0-08 | PASS | PASS（复验） | 无任何 STUDYWEAVE_DB_*：`AUTH-A0: missing required configuration STUDYWEAVE_DB_URL (no default; refusing to start)`，立即抛出，无回退 |
| A0-09 | PARTIAL | PASS（+环境偏差） | `ss -ltnp`：Java 仅监听 [::ffff:127.0.0.1]:8080；进程仅 2 条 loopback:13306 ESTAB 连接（Hikari pool=2），零出站。**偏差**：沙箱 iptables 受限，Compose 端口发布失效，用 socat 用户态转发 127.0.0.1:13306→容器（仅 loopback，拓扑等效，已登记） |
| A0-10 | PARTIAL | **PASS** | 真实 HTTP：8 条业务路径 GET 均 404 + POST/PUT/DELETE 404；`/actuator/health` UP；smoke 测试断言亦真实通过 |
| A0-11 | PARTIAL | **PASS** | 截图入库：`a0-11-web-shell-up.png`（53750B）+ `a0-11-web-shell-down.png`（55455B）；DOM dump 实证 UP 态"readiness: UP"、down 态"readiness: HTTP 500 / Core 未就绪"，均为真实探针渲染，无假数据 |
| A0-12 | PASS | PASS（复验，Compose 卷路径） | compose down -v（容器/卷/网络全删）→ rm target/node_modules/dist → 全新卷初始化（healthy、零表）→ npm install → build → run-tests.sh 2/2 通过 → jar 重建（28MB）→ 重启后 readiness UP、业务路径 404、库内仅 flyway_schema_history |

## 结论与移交

- 本机环境未复现 Muse 沙箱的 Java TCP 拦截；此前 BLOCKED/PARTIAL 项
  （A0-03 完整测试、A0-06、A0-07 差异、A0-10 实测、A0-11 UP 态）均以
  真实运行补齐。C4-AUD-01 所要求的最新完整非 skip 测试日志与
  Surefire XML 已入库（run-tests-*目录）。
- Docker 偏差处理：本次 Compose 拓扑**真实执行**（digest 一致镜像、
  命名卷、internal 网络、健康探针），但端口发布受沙箱限制改为 socat
  等效转发，属环境偏差，是否接受由 Owner/审计决定。
- 环境偏差（如实登记，不视为版本漂移）：JDK 21.0.2（锁 21.0.13.1）、
  Maven 3.10.0（锁 3.8.7）、Node 22（锁 24）、MySQL 容器为镜像源
  digest 拉取（内容与官方 digest 一致）。
- 本报告为实测记录，不修改冻结验收 CSV，不替代 ChatGPT 独立审计
  （C4 流程：WorkBuddy 交付 → ChatGPT 交叉 REVIEW）。AUTH-A0-REVIEW
  独立审计与 A1 门禁保持不变。
