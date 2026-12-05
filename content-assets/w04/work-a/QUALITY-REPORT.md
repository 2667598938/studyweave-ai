# W04-A 质量报告

- 批次：W04
- 生产者：Doubao-Work-A
- 校验时间：2026-12-05
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 25 个必需文件存在（validator 的 REQUIRED 列表；另有 `tools/validate_w04.py`，总计 26 个文件）。
- CSV 全部可解析；JSONL 全部可解析；JSON 可解析。
- `source-registry.csv` 16 行 / `rights-register.csv` 16 行，source_id 闭合。
- `source-verification.jsonl` 16 行，引用闭合。
- `syllabus-item-map.csv` 11 行，11 个唯一条目；`knowledge-catalog.csv` 26 行，26 个唯一 ID。
- `ds04-source-map.csv` 29 行，26 点全覆盖。
- `exam-question-mapping.csv` 7 行，6 DIRECT + 1 NO_CANDIDATE；空主引用只允许 NO_CANDIDATE。
- `taxonomy-crosswalk.csv` 26 行；2 个 `ATOM_MISSING`、3 个 `ATOM_PARTIAL`。
- `exam-coverage.csv` 26 行；`terminology.csv` 30 行；`formula-source-clues.csv` 3 行；`missing-evidence.csv` 13 行。
- `SHA256SUMS.txt` 覆盖 25 个文件（含 manifest，不含 SHA 自身）。

## 内容自检

- 2027 条目逐条读取；2013 条目逐条对照；应用条目变化已登记。
- 2027 转载件错字“并查集机器应用”保留原文并登记，不静默改写。
- 堆无候选、2024 Q9 无映射、线索/重建/转换无直接文本，均登记为缺口，不伪造完成。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 所有来源 `source_state_5` 为 BIBLIO_VERIFIED 或 EXCERPT_VERIFIED；无 RIGHTS_CLEARED。

## 未完成/待审

- Work B 正文、公式、例题、术语定稿；Work C 教学资产均未开始。
- 堆正式 ID、taxonomy 5 个提议原子待批准。
- 2027 正式原件、严蔚敏第 6 章、OpenDSA 许可条款待补。
