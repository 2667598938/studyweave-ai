# W27 · OS02 011–015 参考实现收口

**批次**：W27；**范围**：K-OS02-011..015；**分支**：`content/w27-c-os02-reference-implementations-4`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 模块

| 文件 | 内容 |
|---|---|
| `reference/priority_sched.py` | 老化、有效优先级、继承 |
| `reference/rr_sched.py` | RR 响应上界、FCFS 退化、q 上界 |
| `reference/mlfq_sched.py` | B 上界、累计片、配额降级 |
| `reference/metrics.py` | 四指标、Little、Smith |
| `reference/multicore.py` | Amdahl、makespan、LPT |

## 运行

```bash
python3 -m unittest discover -s tests -v
```

## 覆盖

OS02 参考实现 15/15；但代码未评审、公式仍 RESEARCH_ONLY，不能导入。
