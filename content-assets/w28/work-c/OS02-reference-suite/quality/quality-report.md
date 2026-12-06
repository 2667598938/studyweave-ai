# W28 · OS02 15/15 参考实现统一包

**状态**：`UNIFIED_REFERENCE_SUITE_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

把 W22、W25、W26、W27 四批共 15 个模块合并成一个可运行包：

- 002/004：W22 状态机、有界缓冲。
- 001/003/005：W25 PCB、fork、线程。
- 006–010：W26 上下文切换、指标、FCFS、SJF、HRRN。
- 011–015：W27 优先级、RR、MLFQ、指标、多核。

统一测试 **52 项全部通过**（49 项原测试 + 3 项覆盖自检）。

## 2 测试

```
test_capacity_rejects (test_reference_impl_w22.BoundedBufferTest.test_capacity_rejects) ... ok
test_question_sequence (test_reference_impl_w22.BoundedBufferTest.test_question_sequence) ... ok
test_receive_empty (test_reference_impl_w22.BoundedBufferTest.test_receive_empty) ... ok
test_blocked_to_running_illegal (test_reference_impl_w22.StateMachineTest.test_blocked_to_running_illegal) ... ok
test_ready_to_terminated_illegal (test_reference_impl_w22.StateMachineTest.test_ready_to_terminated_illegal) ... ok
test_six_legal_transitions (test_reference_impl_w22.StateMachineTest.test_six_legal_transitions) ... ok
test_typical_timeline (test_reference_impl_w22.StateMachineTest.test_typical_timeline) ... ok
test_live_capacity (test_reference_impl_w25.ForkModelTest.test_live_capacity) ... ok
test_printf_calls (test_reference_impl_w25.ForkModelTest.test_printf_calls) ... ok
test_three_forks (test_reference_impl_w25.ForkModelTest.test_three_forks) ... ok
test_two_forks (test_reference_impl_w25.ForkModelTest.test_two_forks) ... ok
test_max_processes_8mib (test_reference_impl_w25.PcbMemoryTest.test_max_processes_8mib) ... ok
test_pcb_ratio (test_reference_impl_w25.PcbMemoryTest.test_pcb_ratio) ... ok
test_pid_capacity (test_reference_impl_w25.PcbMemoryTest.test_pid_capacity) ... ok
test_speedup_bound (test_reference_impl_w25.ThreadMemoryTest.test_speedup_bound) ... ok
test_thread_address_space (test_reference_impl_w25.ThreadMemoryTest.test_thread_address_space) ... ok
test_thread_capacity (test_reference_impl_w25.ThreadMemoryTest.test_thread_capacity) ... ok
test_frequency (test_reference_impl_w26.ContextSwitchTest.test_frequency) ... ok
test_min_quantum (test_reference_impl_w26.ContextSwitchTest.test_min_quantum) ... ok
test_utilization (test_reference_impl_w26.ContextSwitchTest.test_utilization) ... ok
test_head_bound (test_reference_impl_w26.FcfsTest.test_head_bound) ... ok
test_simultaneous (test_reference_impl_w26.FcfsTest.test_simultaneous) ... ok
test_staggered_d2 (test_reference_impl_w26.FcfsTest.test_staggered_d2) ... ok
test_bound (test_reference_impl_w26.HrrnTest.test_bound) ... ok
test_ratio (test_reference_impl_w26.HrrnTest.test_ratio) ... ok
test_select (test_reference_impl_w26.HrrnTest.test_select) ... ok
test_effective (test_reference_impl_w26.SchedMetricsTest.test_effective) ... ok
test_memory (test_reference_impl_w26.SchedMetricsTest.test_memory) ... ok
test_throughput_utilization (test_reference_impl_w26.SchedMetricsTest.test_throughput_utilization) ... ok
test_exponential (test_reference_impl_w26.SjfTest.test_exponential) ... ok
test_sjf (test_reference_impl_w26.SjfTest.test_sjf) ... ok
test_srtf (test_reference_impl_w26.SjfTest.test_srtf) ... ok
test_little (test_reference_impl_w27.MetricsTest.test_little) ... ok
test_response (test_reference_impl_w27.MetricsTest.test_response) ... ok
test_smith (test_reference_impl_w27.MetricsTest.test_smith) ... ok
test_turnaround_waiting (test_reference_impl_w27.MetricsTest.test_turnaround_waiting) ... ok
test_weighted (test_reference_impl_w27.MetricsTest.test_weighted) ... ok
test_boost_bound (test_reference_impl_w27.MlfqTest.test_boost_bound) ... ok
test_cumulative (test_reference_impl_w27.MlfqTest.test_cumulative) ... ok
test_demote (test_reference_impl_w27.MlfqTest.test_demote) ... ok
test_amdahl (test_reference_impl_w27.MulticoreTest.test_amdahl) ... ok
test_lpt (test_reference_impl_w27.MulticoreTest.test_lpt) ... ok
test_makespan (test_reference_impl_w27.MulticoreTest.test_makespan) ... ok
test_aging_bound (test_reference_impl_w27.PriorityTest.test_aging_bound) ... ok
test_effective_priority (test_reference_impl_w27.PriorityTest.test_effective_priority) ... ok
test_inherit (test_reference_impl_w27.PriorityTest.test_inherit) ... ok
test_degrade (test_reference_impl_w27.RrTest.test_degrade) ... ok
test_max_quantum (test_reference_impl_w27.RrTest.test_max_quantum) ... ok
test_response_bound (test_reference_impl_w27.RrTest.test_response_bound) ... ok
test_all_modules_import (test_suite_coverage.SuiteCoverageTest.test_all_modules_import) ... ok
test_fifteen_rows (test_suite_coverage.SuiteCoverageTest.test_fifteen_rows) ... ok
test_no_empty_module (test_suite_coverage.SuiteCoverageTest.test_no_empty_module) ... ok

----------------------------------------------------------------------
Ran 52 tests in 0.009s

OK
```

## 3 不能声称

统一包不等于验收。全部代码未双人评审，45 条公式仍 RESEARCH_ONLY，没有 CI 与导入契约。
