# AUTH-A0 运行验收记录（绑定提交 0efc6cf）

- 提交：`0efc6cf`（分支 `feature/auth-a0-foundation`，基线 HEAD `08449e5`）
- 运行日期：2026-12-04（UTC 04:52 提交）
- 性质：**Muse 运行记录，不是独立审计结果。** A0 已收件、未签验收（Owner 2026-12-04 13:01）。
- 冻结验收表 `engineering-spec/product-freeze/reviews/AUTH-A0-acceptance-R4.csv` 未改动（md5 `e0b7f17b0607208556df16f61943e7dd`，其 `actual` 列仍为 NOT_RUN）。
- 汇总：6 项通过（A0-01/02/04/05/08/12）、5 项部分通过（A0-03/07/09/10/11）、1 项阻塞（A0-06）。
- 证据目录：`tests/evidence/`（本记录所引日志均在其中，密码已脱敏，0 残留）。

## 逐项

| ID | 状态 | 运行命令 | 退出码 | 脱敏证据 |
| --- | --- | --- | --- | --- |
| A0-01 基线 | 通过 | `git log -1`；核对 handoff R4 / 验收 CSV / 授权文件在位 | 0 | HEAD `08449e5`；`acceptance-report.md` §A0-01 |
| A0-02 版本锁 | 通过 | 实测解析版本（`mvn -o` 依赖解析 + repackaged jar 清单） | 0 | `docs/implementation/version-lock.md`；`tests/evidence/dependency-list.txt`（44 个运行时 jar）。Spring Boot 3.5.16、Framework 6.2.19、Tomcat 10.1.55、Flyway 11.7.2、mysql-connector-j 9.7.0、Vue 3.5.47、Vite 7.3.8；工具链 Java 21.0.13.1、Maven 3.8.7、Docker 29.1.3、MySQL 8.0.46、Redis 7.0.15、Node v24.22.1 |
| A0-03 干净构建 | 部分通过 | `mvn -o clean package -DskipTests`（Core，4 次）；`npm run build`（Web，3 次） | 0（跳过测试的构建） | `core-build-skipTests-{1,2,3,4}.log` 均为 `BUILD SUCCESS`；27M repackaged jar；`web-build-2.log` `✓ built in 2.28s`。完整 `mvn package`（含测试）未通过：2 个测试因 Java TCP 被沙箱拦截、上下文连不上 MySQL 而 error（编译和运行本身正常），见 `mvn-debug-surefire-1.1.log` |
| A0-04 重复构建 | 通过 | 两次 `mvn -o clean package -DskipTests`；两次 `npm run build` | 0 | 插件版本两次构建完全一致（日志 diff 为空）；Web 产物哈希一致；jar 哈希不同仅因 zip 时间戳（MANIFEST 2026-12-04 04:48），已解释 |
| A0-05 隔离 MySQL | 通过 | 隔离 mysqld（127.0.0.1:13306，库 studyweave_a0）上 `SHOW TABLES` | 0 | 两次验证均为空（初建 + A0-12 重建后）；仅系统库 + studyweave_a0，无业务表 |
| A0-06 迁移空库 | 阻塞 | Flyway 空库基线 migrate | 未跑出 | 空库已验证、迁移目录 `db/migration/` 为空（除 README）、未执行历史 R2 SQL、未建业务表。但 Flyway migrate 本身无法在 Java 进程内跑：JDBC 被沙箱拦截（`correct-config-blocked.log`）。待 other_tcp 按目标放行后重跑 |
| A0-07 错误 DB 配置 | **不能算通过** | 错误端口（13307）启动 Core | 1 | 错误配置启动 exit 1、永不就绪（`a0-07-wrong-db.log`）。但**正确配置目前报完全相同的错**（`correct-config-blocked.log`：`Packet for query is too large (7,566,701 > 65,535)`），正确与错误配置无法区分。按 Owner 决定，在可区分前不能算通过，需重测 |
| A0-08 缺少配置 | 通过 | 不设任何 `STUDYWEAVE_DB_*` 启动 Core | 1 | `main()` 显式检查立即抛 `IllegalStateException: AUTH-A0: missing required configuration STUDYWEAVE_DB_URL`，无回退、无默认库（`a0-08-no-config.log`）。另修一真问题：Spring 占位符不会 fail-fast，曾原样透传给驱动，现已显式检查 |
| A0-09 网络隔离 | 部分通过 | 核查绑定与监听（`ss`） | 0（核查项） | `server.address=127.0.0.1:8080`；MySQL `bind-address=127.0.0.1:13306`；只见 127.0.0.1 监听。运行时“禁止外部出站”的完整验证需 Core 能起，待补 |
| A0-10 仅基础路由 | 部分通过 | 静态核查 + 冒烟测试断言 | 0（静态/断言） | 代码中无业务 Controller，只暴露 actuator health；冒烟测试对 8 条业务路径断言 404（/api/auth/login、/api/auth/register、/api/account、/api/payment、/api/ai、/api/owner、/login、/actuator/env）。实测 curl 待 Core 能起后补 |
| A0-11 前端 shell | 部分通过 | Playwright + headless Chrome 159 实拍 1280×800 | 0 | 真实截图 `a0-11-web-shell.png`：shell 正常渲染，Core 未就绪时显示真实错误态（readiness HTTP 500 + 重试按钮），无假登录/假渠道。Core 就绪态（UP）截图待补 |
| A0-12 清理重建 | 通过 | 停库 → 清 target/node_modules/dist/数据目录 → 重建 | 0（各步） | MySQL 重新初始化后 `SHOW TABLES` 仍空；`npm install`、`npm run build`（产物哈希不变）、`mvn -o clean package -DskipTests`（27M jar）均 exit 0。日志 `a0-12-*.log`。Docker 合成卷重建未执行（容器无法运行，见 docker-deviation.md） |

## 未解决的阻塞与偏差

1. **Java TCP 被沙箱拦截（最大阻塞）**：JDBC 连 127.0.0.1:13306 收到的是 193 字节拒绝文本而非 MySQL 握手包，驱动误读为超大包。MySQL 本身正常（CLI 可连）。卡住 A0-06、A0-10 实测、冒烟测试 DB 断言、A0-11 UP 态截图、A0-07 区分性重测。解除办法只限按目标授权（见下条），代码配置无需改动。
2. **other_tcp**：不全局改成 Allow。优先用能跑 Compose 的隔离测试环境，或只批准这次 Java 到测试库（127.0.0.1:13306）的本地连接。放行后按 `docs/implementation/runbook.md` §2 重跑：先证正确配置能连库启动、Flyway 空库跑通，再换错误配置验 readiness 确实失败；重跑后更新本记录，不改冻结 CSV。
3. **Docker 偏差**：Compose 未执行，隔离 MySQL 用本地独立 mysqld 以相同参数执行（`docs/implementation/docker-deviation.md`）。实测：daemon 能起、镜像能拉，但容器跑不起来（`runc create failed: unable to join session keyring`）。独立 mysqld 只作本地排障，**不替代最终 Compose 验收**（Owner 决定）。
4. **mvnw 不可用**：wrapper 本身是 Java，沙箱拦截其 TCP，无法下载 Maven 发行包；已改用系统 Maven 3.8.7（`mvn -o`）。

## 重跑更新栏

- 2026-12-04 初版：绑定 0efc6cf，6 通过 / 5 部分通过 / 1 阻塞；A0-07 明确不能算通过。
- 2026-12-04 补跑尝试（UTC 05:33，工具链已用持久化方案重装，隔离 MySQL 重建后 `SHOW TABLES` 仍空）：正确配置启动 Core（`java -jar target/studyweave-core-a0-0.1.0-A0.jar`，JDBC `127.0.0.1:13306/studyweave_a0`），exit 1，仍报同一错 `Packet for query is too large (7,566,701 > 65,535)`（证据 `a0-rerun-correct-config-blocked.log`）。本次运行未弹出按目标放行的审批卡（待批列表为空）；此前两次相关审批卡均已超时未决；现行有效权限中无 `127.0.0.1:13306` 规则，`other_tcp` 仍为默认拒绝。按 Owner 决定不擅自改全局 Allow，补跑至此停止；A0-06 仍阻塞、A0-07 仍不能算通过、A0-03/09/10/11 未补跑项维持部分通过。待能跑 Compose 的隔离测试环境或按目标批准本次本地连接后，再按 runbook §2 重跑。
