# AUTH-A1 候选约束真实验证（G02 准备证据，非冻结实施）

日期：2026-12-04。执行者：WorkBuddy（C4 任务 AUTH-A1 主导方）。
定位：**候选约束的可行性验证**，为 G02「物理 DDL 及约束」门禁准备真实验据。
**不代表合同已冻结、不代表 A1 业务代码可实施、不冒充正式验收。**

## 边界（严格遵守）

- 目标库：`studyweave_a1_contract_probe`，专用隔离验证库；
  **绝不触碰** A0 的 `studyweave_a0`，绝不触碰生产。
- 源：AUTH-A1-R6-constraint-matrix.csv（A6-06 / A6-09 / A6-12）、
  AUTH-A1-R9-acceptance.csv（A1R9-05）。源文件在任务 A1 contract.refs
  中已核验 blob 匹配（见 AUTH-A1-CONTRACT-CONVERGENCE.md）。
- 验证内容：候选 UNIQUE / FK / CHECK / BIGINT UNSIGNED(U64) 在真实
  MySQL 8.0.46 上是否确实按契约声明生效（正例 + 负例）。
- 数据库身份、枚举、事件语义、S7 全局合并**均未验证**，仍 NOT_RUN。

## 验证项与结果（真实执行，22/22 PASS）

| 契约条目 | 验证 | 结果 |
| --- | --- | --- |
| A6-06 login_identities | namespace UNIQUE(environment,provider,key_digest) 正例通过、重复被拒 | PASS |
| A6-06 auth_sessions | FK 指向 identity 正例通过、FK 违约被拒 | PASS |
| A6-06 auth_sessions | secret_digest UNIQUE 重复被拒 | PASS |
| A6-06 auth_sessions | CHECK idle<=absolute 违约被拒 | PASS |
| A6-09 auth_limit_buckets | 复合 PK 正例通过、重复 PK 被拒 | PASS |
| A6-09 auth_limit_buckets | CHECK window_end>window_start 违约被拒 | PASS |
| A1R9-05 U64 | BIGINT UNSIGNED 最大值 18446744073709551615 写入并正确读出 | PASS |
| A1R9-05 U64 | 超最大值 18446744073709551616 被拒 | PASS |
| A6-12 outbox | 保留 event_key UNIQUE，重复被拒 | PASS |
| A6-12 outbox | 候选 aggregate_version UNIQUE 重复被拒 | PASS |

脚本：`schema.sql`（候选 DDL）、`run.sh`（正负例 runner + 真实退出码）。
重新执行：`STUDYWEAVE_DB_ROOT_PASSWORD=... bash run.sh`（runner 会 DROP 并重建
隔离验证表，数据不残留、不外泄，SQL 中全部为合成值）。

## 过程真实性说明

首轮运行 10 PASS / 7 FAIL，暴露的不是契约问题而是 runner 自身两个缺陷：
1. `docker exec` 缺 `-i`，stdin 中的 DDL 未真正送达 mysqld，退出码假 0；
2. mysql 命令参数在函数中位置错误，`-N -e` 查询返回空值。
修复后重跑 22/22 PASS，并增加「正例数据确实落库」断言，防止空表导致
负例假通过。上述失败与修复过程保留在此说明，**不掩盖、不粉饰**。

## 仍开放（未验证，不得视为通过）

- A1R9-01/03/04：历史 outbox 映射、bucket 双预占、环境回填——需 S7 全局合并；
- A1R9-06~11、15~16：API/命令语义——合同未冻结，未实施；
- A1R9-12~14：事务并发/全局锁双连接/死锁重试（G03）——下一步准备；
- A1R9-17~22：事件/消费者/渠道资格/全仓冲突（G04/G05）——未实施。

**结论**：G02 的部分候选约束已具备真实可行性证据，但 G02 整体仍 OPEN，
需 S7 全局 schema/锁图合并、兼容旧表权威后才可关闭。本产物是准备工作，
供 Owner 冻结合同与 ChatGPT 独立审计参考。
