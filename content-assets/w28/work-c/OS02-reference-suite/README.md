# W28 · OS02 15/15 参考实现统一包

**批次**：W28；**范围**：K-OS02-001..015；**分支**：`content/w28-c-os02-reference-suite`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`UNIFIED_REFERENCE_SUITE_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 结构

```
reference/   15 个模块
tests/       4 份原测试 + 1 份覆盖自检
coverage/    reference-coverage.csv（15 点映射）
quality/     统一日志、校验、发现、backlog
```

## 运行

```bash
python3 -m unittest discover -s tests -v
```

预期：52 项 `OK`。

## 边界

- 代码覆盖 15/15，不等于学科验收。
- 公式仍 RESEARCH_ONLY；无 CI、无导入契约。
