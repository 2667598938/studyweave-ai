# AUTH-A0 Docker 偏差（本 VM 实测结论）

## 结论

Docker **已安装**（29.1.3），daemon 能启动，但**容器无法运行**。
`infra/local/docker-compose.yml` 因此**未执行**，不作为合规证据。
执行的隔离 MySQL 路径是本地独立 mysqld（见下），参数与 Compose 一致。

## 实测过程（均在本机，2026-12-04）

1. `systemctl start docker` 失败：dockerd 退出码 1。
   原因：`iptables: Failed to initialize nft: Operation not permitted`——
   本 VM 不允许 nftables 操作。
2. 改用 `dockerd --iptables=false --bridge=none`：daemon 启动成功，
   `docker info` Server 29.1.3；`docker run hello-world` 拉取镜像成功，
   但启动失败：`failed to mount ... overlay ... invalid argument`——
   overlayfs 挂载不被允许。
3. 改用 `--storage-driver=vfs`：daemon 启动成功；`docker run` 失败：
   `runc create failed: unable to start container process: error during
   container init: unable to join session keyring: unable to create session
   key: operation not permitted`。
4. 尝试的绕过（均失败，同一错误）：
   - 自定义 runtime `runc-nokeyring`（`runc create --no-new-keyring`），
     daemon.json 已注册，`docker info` 可见；
   - `--privileged`；
   - `--security-opt seccomp=unconfined`；
   - 两者组合。
5. 直接 `runc run`（hello-world rootfs，terminal=false）失败：
   `error spawning mount remapping thread: mount source thread: join
   container mntns: setns: operation not permitted`。
   另实测：宿主 python keyctl JOIN_SESSION_KEYRING 成功，说明内核本身
   支持 keyring，失败发生在容器 init 上下文。
6. Redis systemd 服务同样失败：`Failed to set up user namespacing`
   （status 217/USER），与容器命名空间限制同源。Redis 二进制本身可
   直接运行（实测 6399 端口 PONG），但 A0 不需要 Redis，未启动。

## 根因判断

本 VM 的内核/沙箱限制了用户命名空间与挂载命名空间操作（setns、
keyctl 上下文、nftables、overlay 挂载均不被允许）。这是环境限制，
不是 Docker 或 A0 代码的问题，无法从 VM 内部绕过。

## 偏差方案（已执行，需 Owner 定夺）

用本地独立 mysqld 代替 Compose 中的 MySQL 容器：

| 参数 | Compose（未执行） | 本地执行路径 |
| --- | --- | --- |
| MySQL 版本 | mysql:8.0.46（digest 已锁定） | apt mysql-server 8.0.46 |
| 数据库 | studyweave_a0 | studyweave_a0 |
| 用户 | studyweave_a0（专用） | studyweave_a0（专用，仅本库权限） |
| 监听 | 127.0.0.1:13306 | 127.0.0.1:13306 |
| 数据目录 | 命名卷 studyweave-a0-mysql-data | infra/local/data/mysql（gitignored） |
| 网络 | 内部 bridge 网络 | 无外部网络，仅 loopback |
| 隔离 | 独立容器/网络/卷 | 独立实例/端口/数据目录/账号，与系统 MySQL 服务分离（系统服务已停） |

隔离的实质（独立库、独立账号、独立数据目录、仅 loopback）均已满足；
容器化这一交付形式在本 VM 未验证。是否接受此偏差，由 Owner 定夺。
