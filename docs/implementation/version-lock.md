# AUTH-A0 版本锁（第 0 步，实测解析版本）

核实日期：2026-12-04。以下版本均为本机实测输出，非虚构；CVE 证据为
OSV（https://api.osv.dev/v1/query）当日查询结果。

## 工具链（apt，Ubuntu 24.04 noble）

| 组件 | 实测版本 | 来源 |
| --- | --- | --- |
| Java | openjdk 21.0.13.1 (21.0.13.1+2-1~24.04.1) | `java -version` |
| Maven | 3.8.7-2 | `mvn -version` |
| Docker | 29.1.3-0ubuntu3~24.04.2 | `docker --version`，daemon `docker info` Server 29.1.3 |
| MySQL | 8.0.46-0ubuntu0.24.04.5 | `mysql --version`；服务 `SELECT VERSION()` 8.0.46 |
| Redis | 7.0.15-1ubuntu0.24.04.5 | `redis-server --version` |
| Node | v24.22.1 / npm 10.9.4 | `node --version`（本机已有，非新装） |

## 应用依赖（锁实际解析版本）

| 组件 | 锁定版本 | 依据 |
| --- | --- | --- |
| Spring Boot | 3.5.16 | 构建日志；repackaged jar 内 BOOT-INF/lib 实测 |
| Spring Framework | 6.2.19 | 同上（spring-core/beans/context/web/webmvc 均为 6.2.19） |
| Tomcat（embedded） | 10.1.55 | 同上 |
| Jackson | 2.21.4 | 同上（core/databind/annotations 2.21/2.21.4） |
| Flyway | **11.7.2**（Spring Boot 3.5.16 依赖管理） | 同上（flyway-core/flyway-mysql 均为 11.7.2）；此前表内写的 11.20.3 是 Central 最新版，**不是** Boot 管理的版本，已纠正 |
| mysql-connector-j | 9.7.0 | 同上 |
| HikariCP | 6.3.3 | 同上 |
| logback / slf4j / log4j | 1.5.34 / 2.0.18 / 2.24.3 | 同上 |
| Maven 插件（Boot 管理版） | clean 3.4.1、resources 3.3.1、compiler 3.14.1、surefire 3.5.6、jar 3.4.2、spring-boot-maven-plugin 3.5.16 | 构建日志（`mvn -o clean package` 实测解析） |
| MySQL 镜像 | mysql:8.0.46@sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b | Docker Hub registry manifest digest 实测 |
| Vue | 3.5.47 | npm registry |
| Vite | 7.3.8 | npm registry（8.x 太新不用） |
| Pinia | 4.1.0 | npm registry |
| TypeScript | 5.9.3 | npm registry（7.x 不用） |
| @vitejs/plugin-vue | 6.1.1 | npm registry |
| vue-tsc | 3.3.14 | npm registry |

完整锁文件：`apps/core` 的 Maven 依赖锁见 `tests/evidence/dependency-list.txt`
（从真实 repackaged jar 的 BOOT-INF/lib 提取的 44 个运行时 jar +
解析器闭包；`mvn dependency:list` 未用——该插件未装进离线仓库）；
`apps/web/package-lock.json` 由 `npm install` 生成。

## CVE 证据（OSV，2026-12-04）

| 组件 | OSV 返回记录数 | 说明 |
| --- | --- | --- |
| openjdk-21-jdk 21.0.13.1 | 0 | 无已知漏洞记录 |
| maven 3.8.7-2 | 0 | 无已知漏洞记录 |
| mysql-server 8.0.46 | 0 | 无已知漏洞记录 |
| redis-server 7.0.15 | 0 | 无已知漏洞记录 |
| spring-boot-starter-parent 3.5.16 | 0 | 无已知漏洞记录 |
| vue 3.5.47 / vite 7.3.8 / pinia 4.1.0 | 0 | 无已知漏洞记录 |
| docker.io 29.1.3 | 37 | 见下：其中 5 条已有修复版本 ≤ 29.1.3（本版已含修复，如 UBUNTU-CVE-2026-33747/33748 修复于 29.1.3-0ubuntu3~24.04.2 本身）；其余在 OSV 中无已记录修复版本。Docker 在本 A0 中**不运行容器**（见 docker-deviation.md），暴露面仅限已安装的 daemon 二进制，不承载业务。 |

## 许可证

- OpenJDK 21：GPLv2 + Classpath Exception
- Maven：Apache License 2.0
- Docker (docker.io)：Apache License 2.0
- MySQL Community Server 8.0：GPLv2
- Redis 7.0：BSD 3-Clause（Redis Source Available License 不适用 7.0）
- Spring Boot / Spring Framework：Apache License 2.0
- Flyway Community：Apache License 2.0
- Vue / Vite / Pinia / TypeScript：MIT
