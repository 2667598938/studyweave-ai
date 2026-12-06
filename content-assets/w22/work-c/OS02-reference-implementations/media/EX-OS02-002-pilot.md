# EX-OS02-002 试点实验 · 五态迁移判定器

**用途**：K-OS02-002 交互实验试点。**状态**：`PILOT_SPEC_ONLY / NOT_IMPLEMENTED / NOT_REVIEWED`

## 1 目标

用 `reference/state_machine.py` 验证五态迁移集合，观察非法迁移报错，并解释“唤醒只回就绪”。

## 2 步骤

1. 运行 `python3 -m unittest tests.test_reference_impl.StateMachineTest -v`，记录 4 项通过。
2. 构造 `Process`，依次执行 `create, dispatch, preempt, dispatch, block, wake, dispatch, exit`，导出状态序列。
3. 故意执行 `READY->TERMINATED` 与 `BLOCKED->RUNNING`，记录异常文本。
4. 把 `RUNNING->READY` 与 `BLOCKED->READY` 画成两条不同边，说明触发源不同。

## 3 预期输出

`READY,RUNNING,READY,RUNNING,BLOCKED,READY,RUNNING,TERMINATED`

## 4 实验报告

- 六条合法迁移逐条截图。
- 两条非法迁移的异常文本。
- 100 字解释：为什么“唤醒”不能直接把进程送进 RUNNING。
