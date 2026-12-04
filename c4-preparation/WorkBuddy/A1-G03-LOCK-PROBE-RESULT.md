# AUTH-A1 G03 全局锁双连接真实验证（准备证据，非冻结实施）

日期：2026-12-04。执行者：WorkBuddy。定位：G03「全局锁与双连接」门禁的
**候选可行性验证**，不是正式业务代码、不关闭门禁、不冒充正式验收。

## 环境
- 隔离库 `studyweave_a1_contract_probe`（与 A0 库、生产物理隔离），MySQL 8.0.46。
- 双真实连接：pymysql 经 loopback 127.0.0.1:13306 转发，事务隔离级别默认 REPEATABLE READ。
- 数据全部为合成值，无真实用户信息，不外联。
- 脚本：`g03-lock-probe.py`（可重复运行，自动清理测试数据）。

## 验证项与结果（4/4 PASS，真实执行）

| 验收项 | 验证方法 | 结果 |
| --- | --- | --- |
| A1R9-12 同一主体 cap 不能超卖 | 两个连接并发对 cap=1 的 bucket 执行 `SELECT…FOR UPDATE` → 检查 used<cap → 占用 → 提交 | PASS：仅1个连接成功(used=1)，另一个被行锁阻塞后读到 used=1 拒绝 |
| A1R9-13 FK 隐式锁 | 连接1 插入子 session 引用父 identity 但不提交；连接2 删除父行 | PASS：父行删除被阻塞，直到子事务提交才可执行 |
| A1R9-14 死锁检测 | 两连接以相反顺序锁定两 bucket 行 | PASS：InnoDB 检测到死锁并回滚其中一个事务 |
| A1R9-14 回滚后重试 | 对回滚方用规范顺序重试同一键 | PASS：重试成功，无部分写入 |

## 过程真实性
首轮运行 0 PASS/0 FAIL——根因是脚本定义了测试函数但忘记在 `__main__` 中调用。
补上调用后 4/4 PASS。未掩盖该过程。

## 边界与未决（仍 OPEN）
- 本验证是 **A1 局部锁序候选**（issue C>T>I>B>R 等）的可行性，S7 全局锁图、
  跨环境 FK、其他并发路径未验证。
- `auth_budget_reservations`（A6-10 跨期占用/UNKNOWN）、事务事件原子性
  （G04/A1R9-17）、回执权限（A1R9-11）等仍未实施。
- G03 整体仍 OPEN；需 S7 全局合并 + ChatGPT 独立审计后才可关闭。
- pymysql 仅为测试工具依赖（测试环境），不改生产技术栈；生产代码未引入新依赖。

## 累计 A1 准备证据
- G02 候选约束：22/22 PASS（见 A1-CONTRACT-PROBE-RESULT.md）
- G03 双连接锁：4/4 PASS（本文件）
- 审计整改 A0-SC-01/02：21/21 + 11/11 PASS（见 AUDIT-A0-SC-REMEDIATION.md）
- 所有产物均为准备工作，A1 正式验收项仍 NOT_RUN。
