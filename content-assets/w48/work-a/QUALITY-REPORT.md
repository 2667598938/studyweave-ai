# W48-A 质量报告

- 批次：W48
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 9 / `rights-register.csv` 9，source_id 闭合。
- `source-verification.jsonl` 9 行，引用闭合。
- `syllabus-item-map.csv` 6 行；`knowledge-catalog.csv` 23 行。
- `ct04+ct05-source-map.csv` 23 行，23 点全覆盖。
- `exam-question-mapping.csv` 3 行。
- `taxonomy-crosswalk.csv` 23 行。
- `exam-coverage.csv` 23 行；`terminology.csv` 23 行；`formula-source-clues.csv` 6 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 CT04+CT05 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 4 EXCERPT_VERIFIED + 0 BIBLIO_VERIFIED + 0 TOC_ONLY + 1 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 根轨迹/频域正文、起止角、广义根轨迹、绕点、闭环频响未完成。
- 2027 控制类官方考纲与统考真题未取得。
