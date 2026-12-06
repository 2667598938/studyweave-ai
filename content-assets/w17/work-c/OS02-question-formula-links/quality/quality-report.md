# W17 · OS02 题目-公式引用对账

**状态**：`LINKAGE_AUDIT_ONLY / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

60 道题全部没有 `formula_ref`/`formula_id` 字段，只有 `source_ref`。Work B 45 条公式按 15 点每点 3 条，60 题按 15 点每点 4 题，因此可以按知识点建立候选池，但题干没有公式标签，不能自动认定“题目已绑定公式”。

## 2 数量

- 题目：60 道，15 点，每点 4 题。
- 公式：45 条，15 点，每点 3 条。
- 显式公式引用：**0/60**。
- 候选池：60 行，全部 `UNLINKED_CANDIDATE_POOL`。
- 专家审核：60/60 `NOT_REVIEWED`。

## 3 校验

12/12 通过（`quality/question-formula-validation.json`）。

## 4 不能声称

不能称“60 题已绑定 45 公式”，也不能称“题目已验收”。
