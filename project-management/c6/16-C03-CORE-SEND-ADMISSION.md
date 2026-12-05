# C6-02 · Java Core 一次性发送许可与预算预占

日期 2026-12-05（北京时间）。代码提交 `e6c949c13255e0218fe8325339eb356e8a8055f9`。依据 [AI-02 模型网关合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/AI-02-R1/original/01-product-contract.md)、[OWNER-12 预算与计量合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-12-R1/original/01-product-contract.md)、[OWNER-18 唯一 YC 账本合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-18-R1/original/01-product-contract.md)和 [C03/R11 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-05-C5-7e8dc62-gateway-integration-review.md)。

- 隔离 Java Core 以专用服务凭据接收原许可领取。校验预授权主体、执行标识、路由及报价摘要、规范请求与编译载荷摘要，重新检查许可、授权预算及周期。预算映射和采购上限来自 Core 持久记录。预占使用 MySQL 精确小数。
- 同一事务按稳定顺序校验并占用许可关联的全部预算，提交唯一尝试及 `SEND_STARTED` 后才允许传输。任何预算拒绝都会回滚所有预占。同键重放没有发送资格。Core 超时与停机时网关拒绝新发送，保留已提交的占用。已提交的 `SEND_STARTED` 表示可能已发送，无法凭进程退出推定从未发送。
- V22 随既有隔离 A1 迁移纳管。发送许可接口额外要求 `gateway-admission` 和独立服务密钥。Python 通过显式注入的回环适配器接线。预授权及预算配置在本轮由隔离测试夹具准备，正额 YC 在真实账本可用前拒绝。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21、真实隔离 MySQL 8.0.46 | 41 项通过 | 6 项新增 HTTP 事务测试，以及启动隔离、认证和计划回归。覆盖同许可单胜、两许可争抢共享预算、后级失败回滚、尝试键重复、身份与载荷不匹配、冻结及过期、币种不符和正额 YC 拒绝。 |
| Python 网关与 Core HTTP 适配器 | 105 项通过、3 项跳过 | 许可响应绑定、未知结果、路由、流式证据与已有隔离测试。 |
| 真实 Java Core 进程、FastAPI、MySQL 回环 HTTP | 通过 | 未启用网关接口时返回 404；启用后验证模型列表、普通请求及 SSE。两个模型尝试各在传输前确认真实预占，重复、预算不足和载荷不符均被拒绝。停机时拒新，重启后原许可仍不可复用。模型目录、上游传输和结算确认来自测试夹具。 |

C03、AI-02、OWNER-12 和 OWNER-18 保持部分实现。Java Core 真实使用证据接收与持久结算、唯一 YC 总账、真实目录/报价授权、平台实际成本和生产独立验收仍待完成。未调用外部模型或发生真实收费。
