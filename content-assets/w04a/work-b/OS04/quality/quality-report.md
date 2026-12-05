# W04a 质量报告（自检）

## 范围

机器可判定项：编码、解析、编号、外键、计数、块/分片、公式/例题/术语/易错/卡片、先修/跨章、来源、媒体、映射、检查项、manifest、SHA256。**不含**教学正确性、版权合规、独立学科审稿。

## 本轮发现并修正

1. 首次 `build_blocks` 仍按 `K-OS03-*` 匹配，生成 0 块；已改为 `K-OS04-*`。
2. K-OS04-005-B17、003-B17、002-B17 过短（31/38/40 est token），低于分片 40 下限；已补交叉说明。
3. K-OS04-003-B21 达 901 est token，超过 900 上限；已删冗余验收句。
4. 校验器保留 W03b 的 `HISTORICAL_UNVERIFIED` 检查，误指向 K-OS03-010；已改为只查 K-OS04-001 的“已核 0”。

## 结论

结构自检完成后才写“通过”；最终以 `quality/format-validation.json` 的 `summary.status` 为准。当前状态 `DRAFT` / `NOT_REVIEWED` / `NOT_IMPORTABLE`。
