# W18 · OS02 题目-公式绑定提案

**批次**：W18；**范围**：OS02 60 题 × Work B 45 公式；**分支**：`content/w18-c-os02-formula-binding-proposal`；**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`
**状态**：`BINDING_PROPOSAL_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 结论

- 60 题中 49 题给出单公式提案，11 题判为无直接公式。
- 全部提案为 `PROPOSED_PENDING_EXPERT`，没有 `CONFIRMED`。
- 提案覆盖 39/45 条公式；其余 6 条未被引用。
- 60/60 题 `expert_review=NOT_REVIEWED`，绑定不能先于题目审核生效。

## 文件

| 文件 | 内容 |
|---|---|
| `inventory/question-formula-bindings-proposed.csv` | 60 题逐题提案、理由、置信度、状态 |
| `inventory/point-coverage.csv` | 15 点题目/提案/公式覆盖 |
| `quality/finding-register.csv` | 4 条发现 |
| `quality/binding-validation.json` | 10 项校验 |

## 边界

- 不改题干、不改答案、不覆盖旧包。
- `PROPOSED_PENDING_EXPERT` 不是已绑定；不能导入。
