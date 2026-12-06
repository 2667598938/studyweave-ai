# W20-A 质量报告

- 批次：W20
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 12 / `rights-register.csv` 12，source_id 闭合。
- `source-verification.jsonl` 12 行，引用闭合。
- `syllabus-item-map.csv` 10 行；`knowledge-catalog.csv` 10 行。
- `ma00-source-map.csv` 10 行，10 点全覆盖。
- `exam-question-mapping.csv` 0 行。
- `taxonomy-crosswalk.csv` 10 行。
- `exam-coverage.csv` 10 行；`terminology.csv` 12 行；`formula-source-clues.csv` 9 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 MA00 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 4 EXCERPT_VERIFIED + 0 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 正文、平面几何补全未完成。
- 2027 正式原件、中文教材未取得；GitHub 数学来源未纳。
