# HANDOFF · W28 / OS02 参考实现统一包

## 1 读什么

1. `coverage/reference-coverage.csv`：15 点→模块→来源批次。
2. `reference/`：15 个模块。
3. `tests/`：四批原测试 + 覆盖自检。
4. `quality/unified-run-log.txt`：52 项测试记录。

## 2 验收

- 统一入口 52 项全绿。
- 15 个模块都能 `import reference.<module>`。
- 001→1024；003→8；005→109,461,504；006→10/10.2；008→8.5；009→2.75；015→2.5。

## 3 不要做

不把统一包当验收；不跳过代码评审与公式复核；不改 main。
