# W17 · OS02 题目-公式引用对账

**批次**：W17；**范围**：OS02 60 题 × Work B 45 公式；**分支**：`content/w17-c-os02-question-formula-links`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`LINKAGE_AUDIT_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 结论

- 60 道题全部没有 `formula_ref`/`formula_id`，只有 `source_ref`。
- Work B 45 条公式，15 点每点 3 条；60 题 15 点每点 4 题。
- 已建 60 行候选池，全部 `UNLINKED_CANDIDATE_POOL`；没有一题被标成已链接。
- 60/60 题 `expert_review=NOT_REVIEWED`。

## 文件

| 文件 | 内容 |
|---|---|
| `inventory/question-inventory.csv` | 60 题元数据、显式公式引用、审核状态 |
| `inventory/question-formula-candidates.csv` | 60 题 × 3 条候选公式（仅按知识点归并） |
| `inventory/point-coverage.csv` | 15 点题目/公式覆盖 |
| `quality/finding-register.csv` | 4 条发现 |
| `quality/question-formula-validation.json` | 12 项校验 |

## 边界

- 只对账，不改题干、不重写答案、不覆盖 OS02 旧包。
- 候选池不是已绑定；公式复核未完成前不能导入。
