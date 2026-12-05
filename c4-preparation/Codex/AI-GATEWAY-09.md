# AI-02 / OWNER-12 / OWNER-18 隔离 FastAPI 网关和 Core 计量契约

日期 2026-12-05（北京时间）。Codex 父提交为 `8202f5e37b1cf4e9cf024fefc3e4fcef9bd7da34`，集成分支代码对账基线为 `3198be480ff88a03a66111b033f9d046f56cae63`，独立审计基线为 `fe769f21fa53aa02c5238313b5845696078d19e6`。所有改动位于 `apps/ai` 及 Codex 证据目录。

## 行为和权威

- FastAPI 隔离工厂提供 `GET /v1/models` 和 `POST /v1/chat/completions`。目录受鉴权范围约束，Chat 支持单路文本完整响应或逐帧 SSE。请求需持有网关 Bearer 凭据和 `Idempotency-Key`。服务端绑定请求任务范围、主体、规范请求内容、适配器版本和编译字节指纹。隔离入口拒绝非测试主体或外部部署，实际运行使用进程内合成传输。
- 转发前由 Core 端口消费一次性许可。隔离 Core 仿真在同一 SQLite 事务中检查执行指纹、新领资格、所有适用平台预算和 YC 预占，再记录发送已消费。失败整体回滚。检验通过后才启动传输，Gateway 不单独改账。事件只公开逻辑模型和规范字段。
- SSE 在上游仍主动等待后续字节时可以送达 UTF-8 首帧。截断、断连、未知用量或超出预占的报价进入待对账，并保留平台和 YC 占用。收到肯定结算回执后才给出成功终态和 `[DONE]`。Owner 使用平台预算，个人 YC 扣除为 0。
- 接线沿用 02B `/internal/model-dispatch/permits/{id}/claim`、02C `/internal/billing/reserve`、`/internal/billing/usage-evidence` 和结算合同语义。基线运行 Core 查到的是 A0/A1/PLAN Java 实现和认证/计划迁移，未发现上述可调用服务或现有 YC 总账实现。SQLite 夹具只在 `tests` 中，验证单一权威和原子边界，实际 Core API 和现有总账接线为 NOT_RUN。没有新增生产表、生产账本或第二个目录权威。

## 执行证据

Windows Python 3.13.9、FastAPI 0.165.1、Starlette 1.10.0、Uvicorn 0.40.0。在 `apps/ai` 的独立虚拟环境安装 `requirements-http-test.txt` 后执行以下命令。

```powershell
python -B -m unittest discover -s tests
python -B -m unittest discover -s tests -p 'test_gateway*.py' -v
python -B -m unittest discover -s tests -p 'test_isolated_core.py' -v
python -m pip check
```

| 验证 | 结果 |
|---|---|
| Windows 全集 | 100 项发现，97 通过，3 项按 Redis socket 依赖跳过 |
| 网关及网络协议 | 17 项通过，使用 `127.0.0.1` 临时套接字及原始 ASGI 断连消息 |
| 隔离 Core 库 | 8 项 SQL 事务测试通过，使用独立连接和文件数据库 |
| Redis 隔离回归 | WSL 私有 Redis 6.2.14 的全部 Redis 测试及 AOF 重启演练通过。该 WSL 环境未安装 HTTP 套件 |
| 实际外部模型、生产 Core/MySQL、实际 YC 计费、正式交叉验收 | NOT_RUN |

独立子代理在最后一项隔离外发边界检查添加前复跑了 16 项网关测试并核对了结算和断连路径。正式集成需由当前 C5 集成责任人接入 Core 权威许可、真实 YC 结算及认证，并证明真实传输的读取上限、取消和进程丢失时的补偿。同步迭代器的断连清理依赖适配器有限的阻塞读取时间，上线前必须在真实批准适配器上验证。

## 交接回读

实现提交 `05ae1db730f2329b61550a0752037d6d48ebf094` 已回读，GitHub 文件树与本地一致。集成分支更新至 `bc666a598cbe6c830ebf8b635852d45a65bf2d6c`，增量仅涉及 PLAN 时区及其交接，未触及本切片。审计分支 `3cc8e0c17c47e80b6c022515edda41da60e85a02` 的最新增量复核以父提交 `8202f5e` 为 Codex 对象，C03 的 Core 原子预算预占仍开放。本切片新增 SQLite 契约演练的证据，C03 的真实权威接线和正式交叉验收状态继续开放，C01/C06 的 Executor 和可恢复部署要求也保持开放。
