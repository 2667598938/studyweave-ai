# AUTH-A0 运行手册（启停 / 重建）

前置：Java 21.0.13.1、Maven 3.8.7、MySQL 8.0.46、Node v24.22.1 已安装
（见 version-lock.md）。Docker 29.1.3 已安装但本 VM 无法运行容器，
见 docker-deviation.md；以下步骤不依赖 Docker。
**注意**：本 VM 沙箱拦截 Java 进程的 TCP，Maven 不能直连 Maven
Central。首次构建前需先用 curl 预装依赖（见 §0），之后一律离线构建。

## 0. 预装 Maven 依赖（仅首次，curl 走 egress 代理）

```sh
python3 infra/local/fetch-maven-deps.py   # 解析 apps/core/pom.xml，装进 /root/.m2/repository
# 然后离线构建（用系统 Maven 3.8.7；不要用 ./mvnw —— wrapper 本身是 Java，
# 沙箱拦截其 TCP，下载 Maven 发行包会报 SSLException，见 known-issues.md 7）：
cd apps/core && mvn -o clean package
```

解析器已处理：BOM import（spring-boot-dependencies 导入约 40 个 BOM）、
插件领域（provided 依赖排除、根级 optional 依赖保留）、各领域版本并集
安装、tomlj 1.0.0 的 `<packaging>pom</packaging>` 仍有 JAR 的特例、
surefire 领域未声明的 plexus-utils 1.1（实测补入）。

## 1. 启动隔离 MySQL

```sh
STUDYWEAVE_DB_PASSWORD='<app-password>' \
STUDYWEAVE_DB_ROOT_PASSWORD='<root-password>' \
sh infra/local/run-isolated-mysql.sh
# 期望输出：isolated MySQL ready: 127.0.0.1:13306 / studyweave_a0
# 停止：sh infra/local/stop-isolated-mysql.sh
```

系统 MySQL 服务（3306）与本实例无关，A0 运行时保持停止。

## 2. 启动 Core

```sh
cd apps/core
export STUDYWEAVE_DB_URL='jdbc:mysql://127.0.0.1:13306/studyweave_a0?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC'
export STUDYWEAVE_DB_USER='studyweave_a0'
export STUDYWEAVE_DB_PASSWORD='<app-password>'
mvn -o clean package -DskipTests && java -jar target/studyweave-core-a0-0.1.0-A0.jar
```

检查：`curl http://127.0.0.1:8080/actuator/health/readiness` → `{"status":"UP"}`。

> **当前阻塞（2026-12-04 实测）**：本 VM 沙箱拦截 Java 进程的 TCP，
> JDBC 连不上 127.0.0.1:13306，Core 在 Flyway 初始化时启动失败
> （exit 1），readiness 端口从未监听。见 known-issues.md 8。
> 解除需用户在 Muse 设置 → Permissions → Direct network protocols
> 把 other_tcp 由 Deny 改为 Ask/Allow，之后按本节重跑即应成功。

## 3. 启动 Web

```sh
cd apps/web
npm install   # 首次，生成 package-lock.json
npm run build # 干净构建
npm run preview
# 打开 http://127.0.0.1:4173 ，应显示 Core 就绪状态（真实探针）。
```

## 4. 停止

- Web：Ctrl-C 停止 preview。
- Core：Ctrl-C 停止。
- MySQL：`sh infra/local/stop-isolated-mysql.sh`。

## 5. 清理重建（A0-12）

```sh
sh infra/local/stop-isolated-mysql.sh
rm -rf infra/local/data apps/core/target apps/web/node_modules apps/web/dist
# 然后按 §1–§3 重走：MySQL 初始化、Core 构建、Web 构建。
# 实测（2026-12-04）：清理后重建 npm install / npm run build / mvn -o clean
# package -DskipTests 全部 exit 0；MySQL 重新初始化后 SHOW TABLES 仍为空。
```

数据目录 `infra/local/data/` 已 gitignore，不会进入提交。

## 6. 负例（A0-07 / A0-08）

- 错误 DB 配置：`STUDYWEAVE_DB_URL` 指向错误端口/错误库启动 Core，
  Flyway 在上下文刷新时连接失败，进程 exit 1、从不进入就绪状态
  （无 readiness 端点可返回——这本身就是“readiness 真实失败”：
  服务不提供 UP，也不提供任何业务）。实测见
  `tests/evidence/a0-07-wrong-db.log`。注意：本 VM 沙箱拦截 Java
  TCP，正确配置目前也报同一错（见 known-issues.md 8），故该负例
  在本机暂无法与“正确配置”区分，需 other_tcp 放行后重测。
- 缺少配置：不设 `STUDYWEAVE_DB_*` 启动 Core，`main()` 开头的显式
  检查立即抛 `IllegalStateException: AUTH-A0: missing required
  configuration STUDYWEAVE_DB_URL (no default; refusing to start)`，
  exit 1，无回退、无默认库。实测见 `tests/evidence/a0-08-no-config.log`。
  注意：不能依赖 Spring 占位符失败——实测 `${STUDYWEAVE_DB_URL}`
  未解析时会原样传给驱动（报错含糊），故用显式检查先行拒启。

## 7. 运行带业务功能的候选版（a1 profile + Web）

A1 认证与 PLAN 业务只在 `a1` profile 下装载：默认启动不创建业务表、`/auth/*` 与
`/plan/*` 返回 404（`A0DefaultProfileTest` 覆盖）。

```sh
cd apps/core
export STUDYWEAVE_DB_URL='jdbc:mysql://127.0.0.1:13306/studyweave_a0?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC'
export STUDYWEAVE_DB_USER=studyweave_a0
export STUDYWEAVE_DB_PASSWORD='<app-password>'
mvn -o clean package -DskipTests
java -jar target/studyweave-core-a0-0.1.0-A0.jar --spring.profiles.active=a1
```

Flyway 会按 V1→V13 建 A1 与 PLAN 表；`IsolationGuard` 只允许本应用创建的表，
出现未知表即拒绝启动。

### 开发期模拟邮箱（默认关闭）

候选邮件渠道在进程内模拟，浏览器里读不到验证码就无法走通流程。本地开发可显式开启：

```sh
java -jar target/studyweave-core-a0-0.1.0-A0.jar \
  --spring.profiles.active=a1 \
  --studyweave.a1.simulated-mailbox-enabled=true \
  --studyweave.a1.resend-delay-seconds=5
```

`GET /auth/dev/mailbox?email=<地址>` 只在开启时存在，且只对 loopback 调用返回验证码；
任何其他 profile 都不会创建该 Bean（`A1FlowIntegrationTest.devMailboxIsAbsentByDefault`
断言默认 404，`A1DevMailboxTest` 断言非 loopback 403）。

### 启动 Web

```sh
cd apps/web
npm install            # 首次
npx vite --host 127.0.0.1 --port 5173
# 打开 http://127.0.0.1:5173
```

开发代理只转发具体 API 路径（`/auth/bootstrap`、`/plan/overview` 等），**不转发**
`/auth`、`/plan` 这类页面路由，否则页面导航会被 Core 的 404 JSON 覆盖。

### 一次真实浏览器走查

`node tests/evidence/browser-20261204/browser-smoke.mjs`（需先启动 Chromium
`--remote-debugging-port=9222`）会驱动真实 UI 走完：游客首页 → 邮箱 → 验证码 →
注册 → 重新验证 → 登录 → 建目标 → 建任务 → 记录完成 → 会话页，逐步读取 DOM 断言。

> 数据库边界：本轮在 **MariaDB 10.11.14** 兼容环境执行，MySQL 8.0.46 正式复验仍未完成，
> 不得将 MariaDB 结果当作 MySQL 8 验收（见 known-issues.md）。
