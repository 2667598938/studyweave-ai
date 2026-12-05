# W09-A 质量报告

- 批次：W09
- 生产者：Doubao-Work-A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 25 个必需文件存在（另有 `tools/validate_w09.py`，总计 26 个文件）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 19 / `rights-register.csv` 19，source_id 闭合。
- `source-verification.jsonl` 19 行，引用闭合。
- `syllabus-item-map.csv` 9 行；`knowledge-catalog.csv` 21 行。
- `co02-source-map.csv` 38 行，21 点全覆盖。
- `exam-question-mapping.csv` 6 行（全部 DIRECT）。
- `taxonomy-crosswalk.csv` 21 行；2 个缺失原子、3 个 PARTIAL。
- `exam-coverage.csv` 21 行；`terminology.csv` 44 行；`formula-source-clues.csv` 7 行；`missing-evidence.csv` 14 行。
- `SHA256SUMS.txt` 覆盖 25 个文件（含 manifest，不含 SHA 自身）。

## 内容自检

- 2027/2013 CO02 条目逐条读取；删除 BCD/字符/校验、ALU 并入、整数表示新增、大小端移出已登记。
- 移位、舍入标 `PARTIAL`，不写成 2027 明确条目。
- 大小端/边界对齐/字符编码标 `OUT_OF_SCOPE`。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 13 EXCERPT_VERIFIED + 3 BIBLIO_VERIFIED + 1 TOC_ONLY + 2 LOCATED，无 RIGHTS_CLEARED。

## 未完成

- Work B/Work C 未开始；2027 正式原件、唐朔飞第6章、IEEE754 全文、课程许可待补。
