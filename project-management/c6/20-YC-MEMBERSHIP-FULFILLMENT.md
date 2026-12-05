# C6 · 隔离会员月额履约与 YC 账本

日期 2026-12-05（北京时间）。开发提交 `b22bfaada6883927688e412f2ff6013c90ecb424`。依据 [MEM-06 月额度与周期义务](https://github.com/2667598938/studyweave-ai/blob/d6b256c5e1abf688c99378def9e182da1c255b13/engineering-spec/product-freeze/reviews/MEM-06.md)、[PAY-08 履约与原回执](https://github.com/2667598938/studyweave-ai/blob/d6b256c5e1abf688c99378def9e182da1c255b13/engineering-spec/product-freeze/reviews/PAY-08.md)及 [OWNER-18 唯一 YC 账本](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-18-R1/original/01-product-contract.md)。

- V26 只消费已核验的会员条款。条款保存原付款分配或完整赠送的证据引用、会员账户、额度、价格路径和版本。履约入口仅在 `a1 & yc-issuance` 启用，使用专用服务身份，无权创建或编辑条款。数据库测试使用合成付款及赠送证据。
- 服务按账户、合同、钱包的顺序加锁。在同一事务内保存首次激活时刻、唯一账本原批次与回执。后续期使用北京时间原始日期锚点直接加月，以数据库 UTC 时间判断半开区间。履约按合同、期号、`BASE` 去重。迟到但仍在期内时保留原到期时间，已过期的义务记录 `RESOLUTION_REQUIRED` 并保留原承诺。已提交的回执可重读。
- 范围限已核验条款的月、季、年整月基础 `LOCAL_MODEL` 额度。新批次可直接供现有网关预占和扣减，且保留原现金、采购成本与用户 YC 边界。正式会员权威和自动扫描尚未接入，隔离入口使用受控服务请求触发。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21、隔离 MySQL 8.0.46 | 64 项通过 | 5 项会员测试及 24 项网关测试，覆盖并发发放、重复请求回读、月末和闰年、逾期、授权与账户环境、重叠合同、后段写入失败回滚，及余额超 JavaScript 安全整数时的字符串回执。 |
| 真实 Core HTTP、MySQL V25 → V26 | 通过 | 原购包保留 4 YC。无履约配置时入口返回 404。启用后故意丢弃首次发放响应，重启 Core 回读原时间与批次，确认 6 YC 只发放一次。 |
| 唯一钱包与网关实测 | 通过 | 会员发放 10 YC，网关原子预占 7 YC，按授权独立质量证据实扣 3 YC。回读原发放回执后，钱包仍为可用 7、已消费 3、预占 0。 |

正式合同和支付生产者、定时履约与缺口工单、退款和赠送发布、用户及 Owner 界面仍开放。真实支付、真实发放、生产验证及独立验收均为 `NOT_RUN`。
