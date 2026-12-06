# W25 · OS02 001/003/005 参考实现

**批次**：W25；**范围**：K-OS02-001、K-OS02-003、K-OS02-005；**分支**：`content/w25-c-os02-reference-implementations-2`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 模块

| 文件 | 内容 |
|---|---|
| `reference/pcb_memory.py` | `max_processes`、`pid_capacity`、`pcb_ratio` |
| `reference/fork_model.py` | `process_count`、`new_processes`、`printf_calls`、`live_capacity` |
| `reference/thread_memory.py` | `thread_address_space`、`thread_capacity`、`speedup_bound` |

## 运行

```bash
python3 -m unittest discover -s tests -v
```

## 边界

- 教学模型，不是内核实现。
- 未独立评审，不能导入。
- OS02 参考实现覆盖 5/15，不是全章完成。
