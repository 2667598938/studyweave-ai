# W32-A 质量报告

- 批次：W32
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 12 / `rights-register.csv` 12，source_id 闭合。
- `source-verification.jsonl` 12 行，引用闭合。
- `syllabus-item-map.csv` 5 行；`knowledge-catalog.csv` 10 行。
- `la03-source-map.csv` 10 行，10 点全覆盖。
- `exam-question-mapping.csv` 2 行。
- `taxonomy-crosswalk.csv` 10 行。
- `exam-coverage.csv` 10 行；`terminology.csv` 10 行；`formula-source-clues.csv` 8 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 LA03 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 4 EXCERPT_VERIFIED + 0 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 正文、等价向量组、秩关系、过渡矩阵未完成。
- 2019 卷未解析。
