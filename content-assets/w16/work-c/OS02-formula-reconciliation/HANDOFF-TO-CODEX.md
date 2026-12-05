# HANDOFF · W16 / OS02 公式对账

## 1 读什么

1. `inventory/legacy-audit-formulas.csv`：18 条旧审计公式与 Work B 同名映射。
2. `inventory/workb-formula-inventory.csv`：45 条 Work B 公式与 `source_refs`。
3. `inventory/point-coverage.csv`：15 点公式覆盖。
4. `quality/finding-register.csv`：4 条 P0/P1 发现。

## 2 实现顺序

1. 先按 Work B 45 条建立公式注册表，不沿用旧 18 条编号。
2. 再补 source_refs 与独立复核状态。
3. 最后做题-公式、动画-公式引用核对。

## 3 不要做

不重写公式；不覆盖 W01c；不把 `ORIGINAL_DERIVATION` 当教材原文；不修改 main。
