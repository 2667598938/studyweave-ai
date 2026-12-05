# W13-A 质量报告

- 批次：W13
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 12 / `rights-register.csv` 12，source_id 闭合。
- `source-verification.jsonl` 12 行，引用闭合。
- `syllabus-item-map.csv` 5 行；`knowledge-catalog.csv` 13 行。
- `co06-source-map.csv` 21 行，13 点全覆盖。
- `exam-question-mapping.csv` 7 行。
- `taxonomy-crosswalk.csv` 13 行。
- `exam-coverage.csv` 13 行；`terminology.csv` 16 行；`formula-source-clues.csv` 2 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 CO06 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 11 EXCERPT_VERIFIED + 1 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 正文、总线时序图、中断屏蔽字、DMA控制器结构未完成。
- 唐朔飞总线/IO章正文、2027 正式原件未取得。
- GitHub 笔记只作旁证。
