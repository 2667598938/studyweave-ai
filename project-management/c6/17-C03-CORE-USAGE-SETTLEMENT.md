# C6-02 · Java Core 用量证据和平台成本结算

日期 2026-12-05（北京时间）。代码提交 `6dd1b420820e233ed022f9c56937e5da76ba2759`。依据 [OWNER-12 定价、预算和结算合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-12-R1/original/01-product-contract.md)、[OWNER-18 唯一 YC 权威合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-18-R1/original/01-product-contract.md)及 [C03/R11 独立审计](https://github.com/2667598938/studyweave-ai/blob/5e7d15a08ade635382c66fb897ef4801c3ccae56/reports/2026-12-05-C5-7e8dc62-gateway-integration-review.md)。

- 隔离 Java Core 在发送前核对模型和用量归一化版本，并锁定该许可的采购费率、币种、原预算周期范围与预占。Core 接收原许可、原尝试、原载荷摘要及可验证的文本用量证据，按封存费率核算原币金额。推理细项已含在输出 Token 内。供应商不透明引用以稳定摘要关联。
- 结算、释放原预占余量、更新原预算和写入回执同事务提交。相同证据返回原回执，冲突证据摘要保存在原回执下。已知超额成本全额入回执，超额部分单列并冻结受影响的新领取。缺失用量、超出归一化上限或无法核对原费率时，保留原预占及未知成本状态。
- FastAPI 可经专用回环服务身份接入同一个 Core 的发送和结算。SQLite outbox 仅保存待送达的证据及其状态。网关与 Core 重启后重提原证据，恢复流程不重新进入模型传输。正额 YC 仍在领取前拒绝。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21、隔离 MySQL 8.0.46 | 48 项通过 | 网关 13 项事务及 HTTP 检查，覆盖并发同证据、明确未知、证据冲突、原周期结算、费率变化、归一化上限、成本超额冻结和最后一级异常回滚。认证、计划和隔离回归通过。 |
| Python 网关及证据 outbox | 106 项通过、3 项跳过 | 原请求绑定、费用回执校验、未知与冲突处理、流式及恢复回归。 |
| 真实 Java Core、FastAPI 与 MySQL 回环 HTTP | 通过 | 普通请求及 SSE 由 Java Core 实际结算。主动截断一次已提交的 Core 回执，两进程重启后读回同一回执且持久化时间保持原值。四个原尝试只启动四次传输，截断流保留 `0.00001000` 预占，其余三笔合计结算 `0.00002100`。未启用的接口返回 404。 |

模型与费率输入为隔离夹具。唯一 YC 总账与用户计费、权威目录和费率发布、待确认案件的独立复核恢复、真实供应商成本以及独立验收仍待完成。
