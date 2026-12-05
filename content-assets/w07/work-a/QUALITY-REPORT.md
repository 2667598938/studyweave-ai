# W07-A 质量报告

- 批次：W07
- 生产者：Doubao-Work-A
- 校验时间：2026-12-06
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 25 个必需文件存在（另有 `tools/validate_w07.py`，总计 26 个文件）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 21 / `rights-register.csv` 21，source_id 闭合。
- `source-verification.jsonl` 21 行，引用闭合。
- `syllabus-item-map.csv` 12 行；`knowledge-catalog.csv` 17 行。
- `ds07-source-map.csv` 29 行，17 点全覆盖。
- `exam-question-mapping.csv` 9 行，全部 DIRECT。
- `taxonomy-crosswalk.csv` 17 行；1 个缺失原子、3 个 PARTIAL。
- `exam-coverage.csv` 17 行；`terminology.csv` 30 行；`formula-source-clues.csv` 4 行；`missing-evidence.csv` 12 行。
- `SHA256SUMS.txt` 覆盖 25 个文件（含 manifest，不含 SHA 自身）。

## 内容自检

- 2027/2013 排序条目逐条读取；条目重组/名称变化/比较应用合并已登记。
- 败者树、折半插入、虚段公式、希尔证明均登记缺口。
- 计数排序标 `OUT_OF_SCOPE`，不强行映射到 2027。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 17 EXCERPT_VERIFIED + 4 BIBLIO_VERIFIED，无 RIGHTS_CLEARED。

## 未完成

- Work B/Work C 未开始；严蔚敏第 8 章、2027 正式原件、OpenDSA 许可、GitHub LICENSE 待补。
