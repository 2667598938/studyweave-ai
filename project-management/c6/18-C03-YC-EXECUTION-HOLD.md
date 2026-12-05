# C6-02 · 唯一 YC 批次账本与发送前预占

日期 2026-12-05（北京时间）。代码提交 `0a50cd13a2a2484474f54d049463f8fa4dc9e7fe`。依据 [OWNER-18 唯一 YC 账本、合格批次及预占合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-18-R1/original/01-product-contract.md)、[OWNER-12 平台预算和发送许可合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-12-R1/original/01-product-contract.md)及 [ACCOUNT-03 产品签核](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/engineering-spec/product-freeze/reviews/ACCOUNT-03-final-signoff.md)。

- V24 在隔离 Java Core/MySQL 建立每环境、每账户唯一钱包。钱包余额来自批次。账本保存原发行义务、来源、批次额度、按次分配与预占分录。每个批次受数据库状态守恒约束，发送前还复核所用账户的发行守恒。
- 本地模型的正额执行要求预先登记的学生身份、账户、资格时段及价格路径。Core 按稳定 ID 加锁，筛除未生效、已到期、冻结、用途不符和价格路径不符的批次。合格批次按到期优先顺序分配，无期限批次排在最后。路径内不足时整体拒绝。零额执行跳过钱包预占。
- YC 批次预占、分配、分录、平台预算预占和 `SEND_STARTED` 同事务提交。Core 在提交发送前再次检查资格期限及已分配批次的原到期时间。平台成本结算可独立完成，用户 YC 仍以 `HELD` 表示待结算。网关在该状态下不会发出付费成功终帧。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21、隔离 MySQL 8.0.46 | 53 项通过 | 网关 18 项，含 YC 用途和价格路径过滤、FEFO、同钱包竞争、跨账户授权拒绝、守恒校验、末级预算拒绝整体回滚及未知结果保留预占。 |
| Python 网关及证据 outbox | 106 项通过、3 项跳过 | 平台回执和用户预占状态分别处理，待结算不会被确认成收费成功。 |
| 真实 Java Core、FastAPI 与 MySQL 回环 HTTP | 通过 | 合格有限期及无期限批次分别预占 4 和 3 YC，传输启动前已读到提交记录。平台成本已结算后，用户账本仍为可用 3、预占 7、实扣 0。重启后原许可重放被拒，未再次传输或重复预占。 |

资格、额度批次和费率来自隔离夹具。用户最终收费裁决、原分配的实扣与余量释放、正式发行和退款、真实供应商和资金、独立复核及生产门仍待完成。
