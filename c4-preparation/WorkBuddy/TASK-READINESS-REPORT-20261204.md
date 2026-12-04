# WorkBuddy 32 项任务就绪度盘点（2026-12-04）

目的：把"32 项到底做到哪一步"变成可核查的数字，而不是进度描述。
本盘点只做两件事：**校验归档原件是否无损**、**清点验收条目真实状态**。
不解释为完成，不把 NOT_RUN 说成通过。

## 1. 方法（可复跑）

脚本：`c4-preparation/WorkBuddy/task-readiness-scan.py`
输出：`TASK-READINESS-MATRIX.csv` / `.json`

对每个任务：
1. 定位合同源（`research-archive/product-mainline/<ID>-R*/original/`
   或 `engineering-spec/product-freeze/reviews/`）；
2. 若存在 `SHA256SUMS.txt`，真实执行 `sha256sum -c`，逐文件计通过数；
3. 读取验收表（`03-acceptance.csv` / `05-acceptance.csv` / `*acceptance*.csv`），
   按 `actual*` 列统计真实状态分布；
4. 找不到源或表的，标记 `NO_SOURCE` / `SIGNOFF_ONLY`，不静默跳过。

## 2. 总账

| 指标 | 数值 |
|---|---|
| WorkBuddy 主导任务 | 32 |
| 找到合同源 | **32 / 32** |
| 归档文件完整性校验 | **215 / 215 通过，0 失败** |
| 可索引验收条目 | **2001 条** |
| 其中 NOT_RUN | **2001 条（100%）** |
| 已通过（PASS） | **0** |

结论一句话：**32 项的合同源齐全且无损，但没有一条验收被真正执行过。**
这不是遗漏，而是门禁使然（见第 4 节）。

## 3. 逐项分布

| 任务 | 状态 | 验收条目 | NOT_RUN | 源与完整性 |
|---|---|---:|---:|---|
| AUTH-A0 | READY | 12 | 12 | 冻结复核表（无 sidecar） |
| AUTH-A1 | CONDITIONAL | 22 | 22 | 冻结复核表（R9） |
| AUTH-A3 | CONDITIONAL | 0 | 0 | **无源，需升级** |
| PLAN-01 | CONDITIONAL | 48 | 48 | 复核表回退（R2） |
| PLAN-04 | CONDITIONAL | 72 | 72 | 复核表回退 |
| PLAN-05 | CONDITIONAL | 72 | 72 | 复核表回退 |
| PLAN-06 | CONDITIONAL | 0 | 0 | 仅签核，无验收表 |
| LEARN-06 | CONDITIONAL | 22 | 22 | reference-checks |
| PRACTICE-01 | CONDITIONAL | 38 | 38 | 归档 OK（5/5） |
| PRACTICE-02 | CONDITIONAL | 53 | 53 | 归档 OK（5/5） |
| KNOW-01 | CONDITIONAL | 74 | 74 | 归档 OK（8/8） |
| KNOW-02 | CONDITIONAL | 86 | 86 | 归档 OK（8/8） |
| KNOW-03 | CONDITIONAL | 85 | 85 | 归档 OK（8/8） |
| SERVICE-01 | CONDITIONAL | 72 | 72 | 归档 OK（11/11） |
| SERVICE-02 | CONDITIONAL | 76 | 76 | 归档 OK（11/11） |
| SERVICE-04 | CONDITIONAL | 75 | 75 | 归档 OK（10/10） |
| SERVICE-05 | CONDITIONAL | 90 | 90 | 归档 OK（11/11） |
| SERVICE-06 | CONDITIONAL | 94 | 94 | 归档 OK（11/11） |
| SERVICE-07 | CONDITIONAL | 35 | 35 | 归档 OK（11/11） |
| ACCOUNT-01 | CONDITIONAL | 43 | 43 | 复核表回退（trace） |
| ACCOUNT-06 | CONDITIONAL | 0 | 0 | 仅签核，无验收表 |
| OWNER-01 | CONDITIONAL | 46 | 46 | 归档 OK（11/11） |
| OWNER-02 | CONDITIONAL | 196 | 196 | 归档 OK（7/7，Q7 范围） |
| OWNER-03 | CONDITIONAL | 66 | 66 | 归档 OK（11/11） |
| OWNER-04 | CONDITIONAL | 53 | 53 | 归档 OK（11/11） |
| OWNER-05 | CONDITIONAL | 80 | 80 | 归档 OK（12/12） |
| OWNER-06 | CONDITIONAL | 94 | 94 | 归档 OK（13/13） |
| OWNER-09 | CONDITIONAL | 72 | 72 | 归档 OK（11/11） |
| OWNER-10 | CONDITIONAL | 72 | 72 | 归档 OK（11/11） |
| OWNER-11 | CONDITIONAL | 74 | 74 | 归档 OK（10/10） |
| OWNER-21 | CONDITIONAL | 87 | 87 | 归档 OK（10/10） |
| OWNER-24 | CONDITIONAL | 92 | 92 | 归档 OK（9/9） |

## 4. 为什么只有 0 条 PASS

`project-management/IMPLEMENTATION-QUEUE.json` 的 `selection_rule` 原文：

> "All CONDITIONAL implementation tasks are authorized for **contract convergence and
> test preparation**; code only when their slice's relevant contract and technical
> prerequisites are satisfied."

也就是说 CONDITIONAL 给我的是**准备权**，不是实施权。而 31 项全部是 CONDITIONAL，
共同卡在三个前置：

| 前置 | 当前状态 | 谁能解 |
|---|---|---|
| A0 独立复核（`AUTH-A0-REVIEW`） | `NOT_ACCEPTED` | ChatGPT（`05` 禁止自签） |
| A1 合同冻结（`A1_contract_freeze`） | `PENDING` | Owner 决定 + 双方核对 |
| 各切片合同与技术前置 | 未满足（无代码） | 冻结后由实施方 |

所以 2001 条验收全部 NOT_RUN 是**结构性结果**，不是执行遗漏。
把任何一条标成 PASS 都属伪造，违反 `05-CROSS-AUDIT` 与 `restrictions` 第 6 条。

## 5. 三类缺口与下一步

| 类别 | 任务 | 缺什么 | 下一步（可执行） |
|---|---|---|---|
| A 无源 | AUTH-A3 | 全仓无 AUTH-A3 合同/验收文件；前置 `identity_and_channel_qualification + contract_freeze` | 需 Owner/ChatGPT 指出权威源，否则保持 BLOCKED，不得自造 |
| B 仅签核 | PLAN-06、ACCOUNT-06 | 只有 final-signoff，无 acceptance 表 | 从 signoff 正文提取可测条目，形成候选验收表交复核 |
| C 有源可准备 | 其余 29 项 | 缺实施授权，不缺材料 | 按 `03-FILE-OWNERSHIP` 在 `c4-preparation/` 下做合同收敛与测试设计；A0 复核通过后按队列推进 |

## 6. 本轮已完成的实质工作（对应 32 项）

| 任务 | 已完成 | 证据 |
|---|---|---|
| AUTH-A0 | 12 项整改与复验、供应链 SHA-256 闭环、wrapper 正负向 | `tests/evidence/`、`DISTRIBUTION-CHECKSUMS.md` |
| AUTH-A1 | G01–G05 五个 gate 的准备探针与覆盖映射，87 断言 PASS | `A1-G0*-RESULT.md`、`a1-contract-probe/` |
| 其余 30 项 | 合同源完整性校验 + 2001 条验收基线清点 | 本文件、`TASK-READINESS-MATRIX.csv` |

## 7. 边界

- 本文件不改变任何任务状态，不解除任何门禁。
- `AUTH-A3` 的 `NO_SOURCE` 是需升级事项，不是我方遗漏。
- 归档校验只证明"原件未被篡改"，**不证明"合同正确"**；合同正确性仍由交叉审计判定。
