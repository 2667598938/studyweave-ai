# W26 · OS02 006–010 参考实现

**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

新增五个模块：

- `context_switch.py`：利用率、开销占比、切换频率、最小时间片。
- `sched_metrics.py`：吞吐/利用率、有效利用率、内存增量。
- `fcfs.py`：同时到达/错峰到达、队首长等待下界。
- `sjf.py`：SJF 等待、指数平均、SRTF 剩余时间与选择。
- `hrrn.py`：响应比、时刻响应比、选择、等待上界。

15 项单元测试全部通过。OS02 参考实现覆盖从 5/15 提升到 **10/15**。

## 2 测试

```
test_frequency (test_reference_impl_3.ContextSwitchTest.test_frequency) ... ok
test_min_quantum (test_reference_impl_3.ContextSwitchTest.test_min_quantum) ... ok
test_utilization (test_reference_impl_3.ContextSwitchTest.test_utilization) ... ok
test_head_bound (test_reference_impl_3.FcfsTest.test_head_bound) ... ok
test_simultaneous (test_reference_impl_3.FcfsTest.test_simultaneous) ... ok
test_staggered_d2 (test_reference_impl_3.FcfsTest.test_staggered_d2) ... ok
test_bound (test_reference_impl_3.HrrnTest.test_bound) ... ok
test_ratio (test_reference_impl_3.HrrnTest.test_ratio) ... ok
test_select (test_reference_impl_3.HrrnTest.test_select) ... ok
test_effective (test_reference_impl_3.SchedMetricsTest.test_effective) ... ok
test_memory (test_reference_impl_3.SchedMetricsTest.test_memory) ... ok
test_throughput_utilization (test_reference_impl_3.SchedMetricsTest.test_throughput_utilization) ... ok
test_exponential (test_reference_impl_3.SjfTest.test_exponential) ... ok
test_sjf (test_reference_impl_3.SjfTest.test_sjf) ... ok
test_srtf (test_reference_impl_3.SjfTest.test_srtf) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.001s

OK
```

## 3 不能声称

代码未经双人评审；15 条相关公式仍 RESEARCH_ONLY；011–015 尚未补。
