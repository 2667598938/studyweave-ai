# HANDOFF · W25 / OS02 第二批参考实现

## 1 读什么

1. `reference/pcb_memory.py`：PCB 内存/ PID / 占比。
2. `reference/fork_model.py`：fork 与僵尸 PID。
3. `reference/thread_memory.py`：线程地址空间/核上界/加速比。
4. `tests/test_reference_impl_2.py`：10 项测试。

## 2 验收

- `python3 -m unittest discover -s tests -v` 全绿。
- 8 MiB + 1 KiB + 7 KiB → 1024；16 位 PID 保留 2 → 65534；3 次 fork → 8/7。
- 100 线程、8 核 → 8。

## 3 不要做

不把教学模型当内核实现；不跳过代码评审；不改 main。
