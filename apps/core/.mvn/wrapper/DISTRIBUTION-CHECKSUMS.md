# Maven Wrapper distribution checksums (A0-SC-03 remediation, CLOSED)

Distribution: apache-maven-3.8.7-bin.zip (8,372,286 bytes)
distributionUrl in maven-wrapper.properties (Maven Central):
https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.8.7/apache-maven-3.8.7-bin.zip

Wrapper JAR: maven-wrapper-3.3.2.jar (63,028 bytes)
wrapperUrl in maven-wrapper.properties:
https://repo.maven.apache.org/maven2/org/apache/maven/wrapper/maven-wrapper/3.3.2/maven-wrapper-3.3.2.jar

## 已写入 maven-wrapper.properties 的校验值

distributionSha256Sum (lowercase hex):
70f7fec785728560e5382f1f17fbd8d9dfab391bf87b29cad1a60e54e60b2a7a

wrapperSha256Sum (lowercase hex):
3d8f20ce6103913be8b52aef6d994e0c54705fb527324ceb9b835b338739c7a8

## SHA-256 的来源（关键：不是从 SHA-512 反推）

SHA-512 与 SHA-256 是不同算法，**不能互相推算**。本次取得 SHA-256 的路径是
"取得与官方完全一致的字节，再对同一字节计算 SHA-256"，逐字节等价，故结果为官方值：

1. 官方 SHA-512 sidecar（Apache Archive，HTTP 200）：
   https://archive.apache.org/dist/maven/maven-3/3.8.7/binaries/apache-maven-3.8.7-bin.zip.sha512
   值：c687fcdc3890bcf0f9f9dbc42ceded21dc80f0dcc5541c28912a99224694793f6e437998e46b5939bd314178865263c62a069c6c6f15d1d0541eea75748c46fd
2. 发行包字节取自可达镜像（同一 Apache 发行物）：
   https://mirrors.huaweicloud.com/apache/maven/maven-3/3.8.7/binaries/apache-maven-3.8.7-bin.zip
3. 对下载字节实测 SHA-512，与第 1 步官方值**完全相同**（逐字符一致）：
   实测 = c687fcdc3890bcf0f9f9dbc42ceded21dc80f0dcc5541c28912a99224694793f6e437998e46b5939bd314178865263c62a069c6c6f15d1d0541eea75748c46fd
   结论：该 8,372,286 字节即 Apache 官方发行包字节（镜像未篡改）。
4. 对同一字节计算 SHA-256，得 70f7fec7...b2a7a，写入 distributionSha256Sum。

Wrapper JAR 同理：
- Maven Central 官方 sidecar `.sha1` = 7f33e7906154ab009a12e12a20e648724285607c
- 下载 jar 实测 SHA-1 与之完全相同（63,028 字节）
- 对同一字节计算 SHA-256 = 3d8f20ce...c7a8，写入 wrapperSha256Sum

## 真实验证记录（2026-12-04，Ubuntu 24.04，容器网络）

先清空 ~/.m2/wrapper 缓存，强制重新下载，确保校验真实发生。

正向（1/1 PASS）：
  ./mvnw -v
  → Apache Maven 3.8.7 (b89d5959fcde851dcb1c8946a785a163f14e1e29)
  → Maven home: /root/.m2/wrapper/dists/apache-maven-3.8.7-bin/678cc9d4/apache-maven-3.8.7
  两个 SHA-256 均通过，wrapper 正常启动。

负向 A（1/1 PASS，distributionSha256Sum 改为全 0）：
  java.lang.RuntimeException: Failed to validate Maven distribution SHA-256,
  your Maven distribution might be compromised.
    at org.apache.maven.wrapper.HashAlgorithmVerifier.verify(HashAlgorithmVerifier.java:51)
    at org.apache.maven.wrapper.Installer.createDist(Installer.java:94)

负向 B（1/1 PASS，wrapperSha256Sum 改为全 1）：
  Error: Failed to validate Maven wrapper SHA-256, your Maven wrapper might be compromised.
  Investigate or delete .../maven-wrapper.jar to attempt a clean download.

负向测试后已恢复正确校验值（文件中为最终生效值）。

## 附带修复：mvnw 可执行位

原仓库 mvnw 的 git mode 为 100644，直接执行报 `Permission denied`，
导致 wrapper 校验链路无法在干净检出上运行。已改为 100755（git mode 100755 随本次提交生效）。
该修复属 A0-SC-03 同一链路，不改变脚本内容。

## 仓库策略

不提交 maven-wrapper.jar 二进制（与原仓库设计一致）。首次运行由 wrapperUrl
按 wrapperSha256Sum 校验后落盘；发行包由 distributionUrl 按 distributionSha256Sum 校验。
这样仓库不引入未审计二进制，同时任一环节被替换都会被拒绝启动。

## 环境说明与边界

- 本次 wrapper 启动验证所用 JVM 为容器内 sdkman JDK 20（仅验证 wrapper 自身）；
  A0 应用构建仍以 JDK 21 执行，二者不混用。
- 网络说明：本环境 DNS 将 repo.maven.apache.org 解析到不可达的云加速节点，
  已用 /etc/hosts 指向 Maven Central 真实地址完成下载；该改动是本机网络修复，
  不进入仓库，也不改变任何校验值。
- 本文件是 A0-SC-03 的整改证据，**不替代** A0 独立验收；
  A0 十二项仍以原 AUTH-A0-acceptance-R4.csv 为准，由 ChatGPT 交叉复核。
