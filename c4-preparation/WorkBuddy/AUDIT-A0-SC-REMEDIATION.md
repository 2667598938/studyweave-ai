# 独立审计 A0-SC 整改登记（WorkBuddy，2026-12-04）

审计来源：`audit/e01-e03-20261204` 分支 `reports/2026-12-04-A0-48ed28b-supply-chain.md`
审计报告提交：`3455a37`（git show 只读核对）
审计基线：`48ed28b`；核对时当前 HEAD `aa5caa8` 中三个问题文件与基线 **blob 完全一致**（问题真实存在，未改动过）。

| 项 | 级别 | 文件 | 状态 |
| --- | --- | --- | --- |
| A0-SC-01 | P1 | infra/local/maven-proxy.py | 已整改 + 21/21 真实测试 |
| A0-SC-02 | P1 | infra/local/fetch-maven-deps.py | 已整改 + 11/11 真实测试 |
| A0-SC-03 | P2 | apps/core/.mvn/wrapper/ | 部分整改（真实SHA-512已核实记录；SHA-256 sidecar不可得，如实留缺口，未伪造） |

## A0-SC-01 整改（CONNECT 代理供应链风险）

问题：本地 CONNECT 代理无目标白名单/认证/资源限制，可被用作任意主机中继，转发上游凭据。
整改（maven-proxy.py）：
- `ALLOWED_TARGETS` 白名单：仅 repo.maven.apache.org / repo1.maven.org / mirrors.tencent.com 的 443/80；
  `parse_target()` 拒绝 userinfo、path、IPv6、畸形 authority；`is_allowed()` 纯函数判定。
- 资源限制：`MAX_HEADER_BYTES=16KB`、`MAX_CONNECTIONS=8`、`CONNECT_TIMEOUT=15s`、`RELAY_TIMEOUT=60s`，仅 loopback 绑定。
- 凭据仅从 `HTTPS_PROXY` 环境变量读取，仅在内存，不落盘。
证据：`infra/local/test-maven-proxy.py`，21 PASS / 0 FAIL，含真实 loopback CONNECT 非白名单目标 → 403（无外联）。
过程真实性：首轮 18/1，一条测试断言把"合法格式但非白名单"误当成 parse 应拒绝；修正为 parse 只管格式、is_allowed 管白名单后 21/21，未掩盖。

## A0-SC-02 整改（依赖下载完整性）

问题：非空缓存直接信任；HTTP200+文件大小当成功；无构件哈希校验；路径硬编码。
整改（fetch-maven-deps.py）：
- `sha512_of()` / `fetch_checksum()` / `verify_artifact()`：下载后核对 Apache/Maven 发布的
  `.sha512`（回退 `.sha1`）sidecar；不匹配 **fail closed**（返回 -1，删除坏文件）；无 sidecar 标记
  `UNVERIFIED` 而非静默信任；缓存文件同样需校验，失败直接拒绝。
- `MAVEN_REPO_BASE` / `MAVEN_LOCAL_REPO` / `STUDYWEAVE_CORE_POM` 环境变量替代硬编码 `/home/hatch/...`、
  `/root/.m2/...`；`MAVEN_ALLOW_UNVERIFIED=1` 可显式放宽但需登记。
证据：`infra/local/test-fetch-maven-deps.py`，11 PASS / 0 FAIL（已知哈希向量、非hex拒绝、匹配/不匹配/无sidecar、缓存fail-closed、无硬编码路径）。
过程真实性：首轮 10/1，缓存校验失败时代码删缓存后重试下载；改为直接返回 -1（更严格 fail closed）后 11/11。

## A0-SC-03 整改（wrapper 校验，部分）

问题：缺发行包及 wrapper SHA-256 锁定。
已做：从 Apache Archive（HTTP 200，128-hex 验证通过）取得 apache-maven-3.8.7-bin.zip 官方 SHA-512，
写入 `apps/core/.mvn/wrapper/DISTRIBUTION-CHECKSUMS.md`，含验证命令与来源 URL。
缺口（未伪造）：wrapper 3.3.2 的 `distributionSha256Sum` 只认 SHA-256；Apache Archive 的 .sha256
路径 404、Maven Central 无 sidecar，当前网络下无法取得可信 SHA-256，**禁止用 SHA-512 冒充**，故未填属性；
maven-wrapper-3.3.2.jar 的摘要同样不可得。此项登记为 OPEN，待网络/来源可用时补，不冒充关闭。

## 边界与未决

- 三项均为 infra/工具链整改，未改任何业务代码、未动 main、未碰 ChatGPT 核心文件。
- 整改不关闭 A0 任何验收门禁；12项独立正式 PASS 仍由 ChatGPT 审计决定。
- 未自行标记任何需独立审核项为"最终通过"。
- 修改前开发提交：`48ed28b`（问题文件 blob）→ 修改后：本整改提交（见下一条 git log）。
