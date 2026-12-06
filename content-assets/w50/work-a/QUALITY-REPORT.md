# W50-A 质量报告

- 批次：W50
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 13 / `rights-register.csv` 13，source_id 闭合。
- `source-verification.jsonl` 13 行，引用闭合。
- `syllabus-item-map.csv` 10 行；`knowledge-catalog.csv` 27 行。
- `ct08+ct09-source-map.csv` 27 行，27 点全覆盖。
- `exam-question-mapping.csv` 3 行。
- `taxonomy-crosswalk.csv` 27 行。
- `exam-coverage.csv` 27 行；`terminology.csv` 27 行；`formula-source-clues.csv` 8 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 CT08+CT09 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 8 EXCERPT_VERIFIED + 0 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 离散/现代正文、Jury、数字控制器、最小实现、降维/分离、最优控制未完成。
- 2027 控制类官方考纲与统考真题未取得。
