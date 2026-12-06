# W27 · OS02 011–015 参考实现收口

**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

新增五个模块，OS02 参考实现覆盖达到 **15/15**：

- `priority_sched.py`：老化等待上界、有效优先级、优先级继承。
- `rr_sched.py`：RR 响应上界、退化为 FCFS、时间片上界。
- `mlfq_sched.py`：提升等待上界、累计时间片、配额降级。
- `metrics.py`：周转/等待/响应/带权周转、Little 定律、Smith 顺序。
- `multicore.py`：Amdahl 加速比与上限、makespan 下界、LPT 最坏比。

17 项单元测试全部通过。

## 2 测试

```
test_little (test_reference_impl_4.MetricsTest.test_little) ... ok
test_response (test_reference_impl_4.MetricsTest.test_response) ... ok
test_smith (test_reference_impl_4.MetricsTest.test_smith) ... ok
test_turnaround_waiting (test_reference_impl_4.MetricsTest.test_turnaround_waiting) ... ok
test_weighted (test_reference_impl_4.MetricsTest.test_weighted) ... ok
test_boost_bound (test_reference_impl_4.MlfqTest.test_boost_bound) ... ok
test_cumulative (test_reference_impl_4.MlfqTest.test_cumulative) ... ok
test_demote (test_reference_impl_4.MlfqTest.test_demote) ... ok
test_amdahl (test_reference_impl_4.MulticoreTest.test_amdahl) ... ok
test_lpt (test_reference_impl_4.MulticoreTest.test_lpt) ... ok
test_makespan (test_reference_impl_4.MulticoreTest.test_makespan) ... ok
test_aging_bound (test_reference_impl_4.PriorityTest.test_aging_bound) ... ok
test_effective_priority (test_reference_impl_4.PriorityTest.test_effective_priority) ... ok
test_inherit (test_reference_impl_4.PriorityTest.test_inherit) ... ok
test_degrade (test_reference_impl_4.RrTest.test_degrade) ... ok
test_max_quantum (test_reference_impl_4.RrTest.test_max_quantum) ... ok
test_response_bound (test_reference_impl_4.RrTest.test_response_bound) ... ok

----------------------------------------------------------------------
Ran 17 tests in 0.001s

OK
```

## 3 不能声称

代码覆盖 15/15 不等于“已验收”；全部代码未双人评审，45 条公式仍 RESEARCH_ONLY。
