# W26 · OS02 006–010 参考实现

**批次**：W26；**范围**：K-OS02-006..010；**分支**：`content/w26-c-os02-reference-implementations-3`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 模块

| 文件 | 内容 |
|---|---|
| `reference/context_switch.py` | 利用率、开销、频率、最小 q |
| `reference/sched_metrics.py` | 吞吐/利用率、有效利用率、内存增量 |
| `reference/fcfs.py` | FCFS 同时/错峰、等待下界 |
| `reference/sjf.py` | SJF、指数平均、SRTF |
| `reference/hrrn.py` | 响应比、选择、等待上界 |

## 运行

```bash
python3 -m unittest discover -s tests -v
```

## 边界

- 教学模型，不是内核实现。
- 未独立评审，不能导入。
- 覆盖 10/15，不是全章完成。
