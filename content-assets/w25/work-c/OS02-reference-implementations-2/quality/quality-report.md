# W25 · OS02 001/003/005 参考实现

**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

新增三个可运行模块：

- `pcb_memory.py`：PCB/内核栈内存上界、PID 编号空间、PCB 占比。
- `fork_model.py`：连续 fork 总数/新建数、循环 printf 次数、僵尸占用下的可新建数。
- `thread_memory.py`：线程地址空间、一对一内核线程上界、完美并行加速比上界。

10 项单元测试全部通过。OS02 参考实现覆盖从 2/15 提升到 **5/15**。

## 2 关键结果

- 8 MiB、PCB 1 KiB + 栈 7 KiB → 1024 个进程上界。
- 16 位 PID、保留 2 → 65,534 个可用编号。
- 3 次 fork → 8 个进程、新建 7 个。
- 100 线程、栈 1 MiB + 保护页 4 KiB + 共享 4 MiB → 109,461,504 B。
- 100 线程、8 核 → 加速比上界 8。

## 3 测试

```
test_live_capacity (test_reference_impl_2.ForkModelTest.test_live_capacity) ... ok
test_printf_calls (test_reference_impl_2.ForkModelTest.test_printf_calls) ... ok
test_three_forks (test_reference_impl_2.ForkModelTest.test_three_forks) ... ok
test_two_forks (test_reference_impl_2.ForkModelTest.test_two_forks) ... ok
test_max_processes_8mib (test_reference_impl_2.PcbMemoryTest.test_max_processes_8mib) ... ok
test_pcb_ratio (test_reference_impl_2.PcbMemoryTest.test_pcb_ratio) ... ok
test_pid_capacity (test_reference_impl_2.PcbMemoryTest.test_pid_capacity) ... ok
test_speedup_bound (test_reference_impl_2.ThreadMemoryTest.test_speedup_bound) ... ok
test_thread_address_space (test_reference_impl_2.ThreadMemoryTest.test_thread_address_space) ... ok
test_thread_capacity (test_reference_impl_2.ThreadMemoryTest.test_thread_capacity) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.001s

OK
```

## 4 不能声称

代码未经双人评审；公式仍为 RESEARCH_ONLY；其余 10 点未补。
