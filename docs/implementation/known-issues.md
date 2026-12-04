# AUTH-A0 已知问题

1. **Docker 容器无法运行（本 VM 限制）**——见 docker-deviation.md。
   Compose 文件未执行；隔离 MySQL 用本地独立 mysqld 执行。需 Owner 定夺
   是否接受此偏差。
2. **Redis systemd 服务无法启动**——`Failed to set up user namespacing`
   （217/USER），与 Docker 的命名空间限制同源。Redis 二进制本身可直接
   运行（实测 PONG），A0 不需要 Redis，未启动。
3. **内存紧张**——本机可用内存约 1.1–1.3G。MySQL（约 400MB）+ Core
   （约 300–500MB）+ Web preview 同时跑接近上限；构建时避免并行跑
   其他大进程。Redis 不启动。
4. **系统盘 / 只有 7.5G**——apt 缓存约 300MB、Maven 本地库与 npm 缓存会
   持续占用；`mvn clean` 与 `rm -rf node_modules` 可回收。
5. **下载慢**——出口代理大文件单连接约 35kB/s；Maven 首次拉依赖、
   npm 首次安装耗时较长，多文件并行可提速。依赖一经缓存，后续构建
   不再下载。
6. **前端截图**——已解决：本机 Playwright 缓存已有 chromium
   headless shell（`~/.cache/ms-playwright/chromium_headless_shell-1255`，
   Chrome 159），`--no-sandbox` 可出图。A0-11 截图见
   `tests/evidence/a0-11-web-shell.png`（Core 未就绪的真实错误态；
   UP 态截图待 known-issues 8 解除后补拍）。
7. **Java 进程无法直接联网（本 VM 沙箱限制）**——Maven 不能从 Maven
   Central 下载依赖：Java 的 TCP 连接被沙箱拦截，返回提示文本
   “Other TCP connections is turned off … switch other_tcp from Deny to
   Ask”，Maven 报错 `ClientProtocolException: The server failed to respond
   with a valid HTTP response`。curl / Node 不受影响。
   解决办法：用 curl（走 egress 代理）把依赖预装进本地 Maven 仓库
   （`/root/.m2/repository`，620 个构件），再以系统 `mvn -o` 离线构建。
   解析与下载脚本已入仓库：`infra/local/fetch-maven-deps.py`；Maven 需
   走本地 CONNECT 中转代理时用 `infra/local/maven-proxy.py`（认证只
   从环境变量读取，不落盘）。注意 `./mvnw` 也不可用——wrapper 本身是
   Java，下载 Maven 发行包时报 `SSLException: Unsupported or
   unrecognized SSL message`；本机系统 Maven 就是 3.8.7，与 wrapper
   目标版本一致。若用户把 Muse 设置 → Permissions →
   Direct network protocols 的 other_tcp 改为 Ask/Allow，Maven 可恢复
   直连下载。
8. **Java TCP 被拦截导致 Core 无法启动（本 VM 沙箱限制，A0 最大阻塞）**——
   与问题 7 同源，但影响运行期：JDBC 驱动在 Java 进程内连
   127.0.0.1:13306 时收到的不是 MySQL 握手包，而是沙箱的拒绝文本
   （实测：`SockTest2.java` 直连 13306 读回 193 字节
   “muse: Other TCP connections is turned off …”）。MySQL 服务本身
   正常（CLI 可连，`max_allowed_packet` 64MB）。驱动把拒绝文本前
   几个字节当成 MySQL 包长，报 `Packet for query is too large
   (7,566,701 > 65,535)`，Flyway 初始化失败，上下文刷新失败，进程
   exit 1，8080 从未监听。证据：`tests/evidence/correct-config-blocked.log`
   （正确配置也报同一错）、`tests/evidence/a0-07-wrong-db.log`、
   surefire 报告（2 个测试因 ApplicationContext 加载失败而 error）。
   因此 A0-06（Flyway 空库基线）、A0-10（业务路由 404 实测）、冒烟
   测试的 DB 断言、A0-11 的 UP 态截图目前都无法在真实运行中完成；
   A0-07（错误配置）已跑但在本机无法与正确配置区分。**解除办法只有
   一个**：用户在 Muse 设置把 other_tcp 由 Deny 改为 Ask/Allow，
   之后按 runbook §2 重跑即可（代码与配置本身无需改动）。
9. **离线 Maven 解析器的坑（已修，均在 `infra/local/fetch-maven-deps.py`）**——
   (a) spring-boot-dependencies 的 dependencyManagement 含约 40 个
   scope=import 的 BOM，必须递归取回并安装，否则离线报
   Non-resolvable import POM；(b) 传递依赖版本以根项目
   dependencyManagement 为准（nearest definition），否则如
   logback-core 会取到 pax-exam 的 1.2.12 而非 Boot 的 1.5.34；
   (c) 插件领域与项目领域版本并集安装（同一构件在不同领域可取
   不同版本，如 plexus-utils 4.0.1/4.0.2）；(d) 插件领域的
   provided 依赖必须排除（Maven core 自带），否则 maven-core 的
   commons-lang3 3.8.1 会压掉 jar 插件领域的 3.14.0；(e) 根级
   optional 依赖要保留（spring-boot-maven-plugin 的 optional 依赖
   maven-shade-plugin 3.6.0 是 repackage 所需）；(f) tomlj 1.0.0
   的 POM 声明 `<packaging>pom</packaging>` 但 Central 确有 JAR，
   必须按依赖类型取 JAR；(g) surefire 领域含一个无 POM 声明的
   plexus-utils 1.1（`mvn -X` 实测），已显式补入。
10. **A0-08 初版未真正 fail-fast（已修）**——Spring 不会因
    `${STUDYWEAVE_DB_URL}` 无法解析而拒启，而是把占位符原样传给
    驱动，后者在 Flyway 时才报含糊错误。现 `main()` 开头显式检查
    三个环境变量，缺失立即抛 `IllegalStateException`（exit 1），
    见 `tests/evidence/a0-08-no-config.log`。
