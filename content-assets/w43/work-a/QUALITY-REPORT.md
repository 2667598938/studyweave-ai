# W43-A 质量报告

- 批次：W43
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 6 / `rights-register.csv` 6，source_id 闭合。
- `source-verification.jsonl` 6 行，引用闭合。
- `syllabus-item-map.csv` 3 行；`knowledge-catalog.csv` 17 行。
- `en03-source-map.csv` 17 行，17 点全覆盖。
- `exam-question-mapping.csv` 3 行。
- `taxonomy-crosswalk.csv` 17 行。
- `exam-coverage.csv` 17 行；`terminology.csv` 14 行；`formula-source-clues.csv` 3 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 EN03 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 1 EXCERPT_VERIFIED + 1 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 阅读题型正文、逐题证据、干扰项分类未完成。
- 2027 大纲全文未取得。
