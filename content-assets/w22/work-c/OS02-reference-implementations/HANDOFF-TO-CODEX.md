# HANDOFF · W22 / OS02 参考实现

## 1 读什么

1. `reference/state_machine.py`：五态迁移集合与 `run_timeline`。
2. `reference/bounded_buffer.py`：`simulate_sequence`。
3. `tests/test_reference_impl.py`：7 项测试。
4. `media/*-pilot.md`：动画/实验试点规格。

## 2 验收

- `python3 -m unittest discover -s tests -v` 必须全绿。
- `S,S,S,S,R,R,S,S` 必须得到 final_count=3、first_blocked_send=4。
- READY→TERMINATED、BLOCKED→RUNNING 必须抛 `IllegalTransition`。

## 3 不要做

不把教学模型当内核实现；不把试点规格当已实现；不改 main。
