# HANDOFF · W17 / OS02 题目-公式引用

## 1 读什么

1. `inventory/question-formula-candidates.csv`：60 题各自的 3 条候选公式。
2. `inventory/question-inventory.csv`：题目元数据与 `explicit_formula_ref`。
3. `inventory/point-coverage.csv`：15 点题目/公式覆盖。
4. `quality/finding-register.csv`：4 条发现。

## 2 实现顺序

1. 先做 45 条公式复核，确保 `source_refs` 与公式本身可追溯。
2. 再逐题人工确认 `formula_refs`，不能按知识点批量硬绑。
3. 最后接入题目-公式引用与错题诊断。

## 3 不要做

不改题干；不覆盖旧包；不把候选池写成已链接；不修改 main。
