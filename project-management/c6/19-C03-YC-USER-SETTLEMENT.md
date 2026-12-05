# C6-02 · 隔离网关的用户 YC 最终结算

日期 2026-12-05（北京时间）。开发提交 `96fe7b4a70db6b7cd2baad03a61d0e38a3809ff8`。依据 [OWNER-18 YC 账本合同](https://github.com/2667598938/studyweave-ai/blob/bc666a598cbe6c830ebf8b635852d45a65bf2d6c/research-archive/product-mainline/OWNER-18-R1/original/01-product-contract.md)、[BILL-03 预占与结算](https://github.com/2667598938/studyweave-ai/blob/d6b256c5e1abf688c99378def9e182da1c255b13/engineering-spec/product-freeze/reviews/BILL-03.md)及 [BILL-05 质量扣费边界](https://github.com/2667598938/studyweave-ai/blob/d6b256c5e1abf688c99378def9e182da1c255b13/engineering-spec/product-freeze/reviews/BILL-05.md)。

- 正额 YC 发送预占在原事务中封存用户费率版本和摘要。Core 只接受同时匹配该摘要、原用量摘要、稳定执行及有效授权时段的质量裁决。结算入口仅在隔离配置下启用，并要求不同于网关的服务凭据。测试中的资格、费率和质量裁决来自隔离夹具。
- 本切片覆盖 `UNADJUSTED_TEXT_R1`。按可核验的输入、缓存和输出 Token 计算整数 YC，只做一次向上取整，再按预占上限裁决。平台采购成本单独入账。已证实平台故障且无可用交付时免扣，网关以交付不可用结束且不发 SSE 成功终帧。流中已生成的增量可能先于最终裁决到达。
- 在唯一钱包事务内，按原预占顺序实扣，余量按原批次和原到期时间归还或计入到期，同时提交分录与结算回执。相同裁决和用量可重读原回执，冲突裁决拒绝。网关恢复重读已有用量回执，避免再次发送模型请求。

| 开发者验证 | 结果 | 覆盖 |
|---|---|---|
| Java 21、隔离 MySQL 8.0.46 | 58 项通过 | 网关 23 项，含原批次顺序、整数取整、上限、到期分流、同执行并发重放、变更或冲突证据拒绝、后段余额校验失败整笔回滚。 |
| Python 网关及证据 outbox | 107 项通过，3 项跳过 | 用量确认、原回执恢复、独立质量结果映射及免扣 SSE 收尾。 |
| Java Core、FastAPI、MySQL 回环 HTTP | 通过 | 默认配置的内部路径隔离、模型列表、请求与 SSE、原子预占、结算与回复丢失。故障代理在 YC 结算提交后丢弃响应，重启 Core 和网关后重读原回执，实扣仅一次共 3 YC。另一请求免扣 0 YC 并报告交付不可用，两笔预占按原账本释放，恢复期间未再次调用合成模型传输。 |

待接入正式资格和发行权威、质量裁决生产者、未知结果对账与通知、费率调节和申诉退款。真实供应商、真实消费、生产验证及独立验收均为 `NOT_RUN`。
