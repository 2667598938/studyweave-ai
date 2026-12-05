# C6-01 · R11-01 结算回执未知恢复

日期 2026-12-05（北京时间）。依据独立审计 `5e7d15a08ade635382c66fb897ef4801c3ccae56` 中的 [R11 网关复核](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-05-C5-7e8dc62-gateway-integration-review.md)。

网关在进入传输前持久化已消费许可，在发送给 Core 前保存不可变计量证据。收到肯定回执才标记已确认。响应丢失进入未知，Core 拒绝、尚无证据及证据冲突分别保留状态。隔离 FastAPI 启动时运行一次有界恢复，重提同一证据，恢复端口没有模型传输依赖。未获取有效计量证据的尝试保留待权威核对状态。

本地 SQLite outbox 记录许可、计量证据及回执状态，内容无请求正文、模型输出、供应商凭据或余额。预算、YC 和结算仍由 Core 端口负责。

## 实测

- 统一分支执行 `python -B -m unittest discover -s tests -p 'test_gateway*.py'`，22 项通过。真实回环 HTTP 验证隔离网关重启后补发结算证据，重复读取仍保持一次模拟计费、一次模型传输。
- 隔离 Core 的 8 项事务测试和 Chat SSE 解析 7 项通过。子进程在 Core 夹具已经提交、还未返回肯定回执时退出的测试通过，重启读取持久化 outbox 并提交同一证据，未重复预占或扣除。
- 生产 Java Core、正式 YC 账本、真实模型调用、跨主机 outbox 恢复与独立验收均为 NOT_RUN。该切片保留 C03 生产接线及正式跨服务复验。
