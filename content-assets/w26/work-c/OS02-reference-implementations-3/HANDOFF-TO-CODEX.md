# HANDOFF · W26 / OS02 006–010

## 1 读什么

1. `reference/context_switch.py`：006 的四个函数。
2. `reference/sched_metrics.py`：007 的四个函数。
3. `reference/fcfs.py`：008 的同时/错峰/下界。
4. `reference/sjf.py`：009 的 SJF/指数平均/SRTF。
5. `reference/hrrn.py`：010 的响应比/选择/上界。
6. `tests/test_reference_impl_3.py`：15 项测试。

## 2 验收

- 测试全绿。
- q=10,c=0.2 → U=10/10.2；c=0.15,α=2% → qmin=8。
- S=8,4,2,1：FCFS 平均等待 8.5，SJF 2.75。
- D2 错峰 FCFS 平均等待 4.75。

## 3 不要做

不把教学模型当内核实现；不跳过代码评审；不改 main。
