# infra/local — AUTH-A0 隔离环境

## 文件

- `docker-compose.yml`： intended 拓扑（MySQL 8.0.46，digest 锁定）。
  **本 VM 未执行**，原因见 `docs/implementation/docker-deviation.md`。
- `mysql-isolated.cnf` + `run-isolated-mysql.sh` / `stop-isolated-mysql.sh`：
  执行路径——本地独立 mysqld，参数与 Compose 一致（8.0.46、
  studyweave_a0、专用用户、127.0.0.1:13306、独立数据目录）。
- `data/`：隔离 MySQL 数据目录（gitignored，永不提交）。

## 隔离属性

独立数据库、独立账号、独立数据目录、仅 loopback、端口 13306，
与系统 MySQL 服务（3306，已停）分离。无生产数据、无真实邮件、
无外部 AI、无收费。
