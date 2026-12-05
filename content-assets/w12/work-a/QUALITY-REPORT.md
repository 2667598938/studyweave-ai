# W12-A 质量报告

- 批次：W12
- 生产者：StudyWeave Work A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 26 个文件存在（25 顶层 + 1 工具）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 14 / `rights-register.csv` 14，source_id 闭合。
- `source-verification.jsonl` 14 行，引用闭合。
- `syllabus-item-map.csv` 7 行；`knowledge-catalog.csv` 17 行。
- `co05-source-map.csv` 17 行，17 点全覆盖。
- `exam-question-mapping.csv` 4 行。
- `taxonomy-crosswalk.csv` 17 行。
- `exam-coverage.csv` 17 行；`terminology.csv` 22 行；`formula-source-clues.csv` 2 行；`missing-evidence.csv` 8 行。
- `SHA256SUMS.txt` 覆盖 25 个文件。

## 内容自检

- 2027/2013 CO05 条目逐条读取并登记差异。
- PARTIAL/OUT_OF_SCOPE 均有原因。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 13 EXCERPT_VERIFIED + 1 BIBLIO_VERIFIED + 0 TOC_ONLY + 0 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B 正文、数据通路图、微程序示例、流水线时空图未完成。
- 异常分类/响应、硬件多线程/向量处理器未建点。
- 唐朔飞CPU章正文、2027 正式原件未取得。
