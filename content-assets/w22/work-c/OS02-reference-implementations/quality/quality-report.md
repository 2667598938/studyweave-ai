# W22 · OS02 参考实现补齐与媒体试点

**状态**：`REFERENCE_IMPLEMENTATION_TESTED / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

补齐 W21 查出的两个缺失参考实现：

- `K-OS02-002` 五态进程状态机：六条合法迁移、两条非法迁移、典型时间线。
- `K-OS02-004` 有界缓冲：容量 3、`S,S,S,S,R,R,S,S` 得到最终 3 条消息、首次阻塞在第 4 次发送。

7 项单元测试全部通过。动画与实验各出 1 份试点规格，但都还没实现。

## 2 测试

```
test_capacity_rejects (test_reference_impl.BoundedBufferTest.test_capacity_rejects) ... ok
test_question_sequence (test_reference_impl.BoundedBufferTest.test_question_sequence) ... ok
test_receive_empty (test_reference_impl.BoundedBufferTest.test_receive_empty) ... ok
test_blocked_to_running_illegal (test_reference_impl.StateMachineTest.test_blocked_to_running_illegal) ... ok
test_ready_to_terminated_illegal (test_reference_impl.StateMachineTest.test_ready_to_terminated_illegal) ... ok
test_six_legal_transitions (test_reference_impl.StateMachineTest.test_six_legal_transitions) ... ok
test_typical_timeline (test_reference_impl.StateMachineTest.test_typical_timeline) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.001s

OK
```

完整输出见 `quality/run-log.txt`。

## 3 边界

- 参考实现是教学模型，不是内核实现。
- 动画/实验只到规格，未渲染、未运行。
- 代码未经独立评审，不能导入。
