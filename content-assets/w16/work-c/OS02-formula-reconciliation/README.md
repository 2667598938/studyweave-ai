# W16 · OS02 公式来源桥接与旧包对账

**批次**：W16；**范围**：K-OS02-001..015 的公式口径；**分支**：`content/w16-c-os02-formula-reconciliation`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`RECONCILIATION_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 结论

- W01c 旧包：124 文件、906,069 B，README 声称 18 条公式，**包内无 `formula/formulas.json`**。
- Work B：W02 + W02b + W02c 共 **45 条公式**，覆盖 15 点。
- 旧审计 18 条全部 `NO_SOURCE_FIELD`；18/18 有 Work B 同名 label，但旧包不等于覆盖 45 条。
- 本包只做对账：`inventory/legacy-audit-formulas.csv`、`inventory/workb-formula-inventory.csv`、`inventory/point-coverage.csv`。

## 边界

- 不重写公式，不把 `ORIGINAL_DERIVATION` 当外部来源。
- 不覆盖 W01c 旧包；不修改 main。
- 45 条仍未独立审核，不能导入。
