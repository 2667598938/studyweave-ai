# W11-A 质量报告

- 批次：W11
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 12 / `rights-register.csv` 12，source_id 闭合。
- `source-verification.jsonl` 12 行，引用闭合。
- `syllabus-item-map.csv` 6 行；`knowledge-catalog.csv` 15 行。
- `co04-source-map.csv` 15 行，15 点全覆盖。
- `exam-question-mapping.csv` 5 行。
- `taxonomy-crosswalk.csv` 15 行。
- `exam-coverage.csv` 15 行；`terminology.csv` 22 行；`formula-source-clues.csv` 2 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 CO04 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 11 EXCERPT_VERIFIED + 1 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 正文、有效地址计算、机器级表示示例、汇编/链接器未完成。
- B04 对齐/大小端缺候选，需转 W09 两点。
- 唐朔飞第5/6章正文、2027 正式原件未取得。
