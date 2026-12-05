# W08-A 质量报告

- 批次：W08
- 生产者：Doubao-Work-A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 25 个必需文件存在（另有 `tools/validate_w08.py`，总计 26 个文件）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 20 / `rights-register.csv` 20，source_id 闭合。
- `source-verification.jsonl` 20 行，引用闭合。
- `syllabus-item-map.csv` 5 行；`knowledge-catalog.csv` 11 行。
- `co01-source-map.csv` 20 行，11 点全覆盖。
- `exam-question-mapping.csv` 2 行（1 DIRECT + 1 SUPPORTING）。
- `taxonomy-crosswalk.csv` 11 行；4 个缺失原子、2 个 PARTIAL。
- `exam-coverage.csv` 11 行；`terminology.csv` 39 行；`formula-source-clues.csv` 6 行；`missing-evidence.csv` 12 行。
- `SHA256SUMS.txt` 覆盖 25 个文件（含 manifest，不含 SHA 自身）。

## 内容自检

- 2027/2013 CO01 条目逐条读取；删除发展历程/软件分类合并/性能前缀扩展已登记。
- 层次结构级数冲突已登记，不写死。
- 机器字长、加速比标 `OUT_OF_SCOPE`，不强行映射到 2027。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 13 EXCERPT_VERIFIED + 4 BIBLIO_VERIFIED + 1 TOC_ONLY + 2 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B/Work C 未开始；2027 正式原件、唐朔飞第 1 章、层次口径、课程许可待补。
