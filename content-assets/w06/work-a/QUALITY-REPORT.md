# W06-A 质量报告

- 批次：W06
- 生产者：Doubao-Work-A
- 校验时间：2026-12-05
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 25 个必需文件存在（另有 `tools/validate_w06.py`，总计 26 个文件）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 22 / `rights-register.csv` 22，source_id 闭合。
- `source-verification.jsonl` 22 行，引用闭合。
- `syllabus-item-map.csv` 11 行；`knowledge-catalog.csv` 21 行。
- `ds06-source-map.csv` 29 行，21 点全覆盖。
- `exam-question-mapping.csv` 9 行，全部 DIRECT。
- `taxonomy-crosswalk.csv` 21 行；0 个缺失原子、8 个 PARTIAL。
- `exam-coverage.csv` 21 行；`terminology.csv` 30 行；`formula-source-clues.csv` 4 行；`missing-evidence.csv` 12 行。
- `SHA256SUMS.txt` 覆盖 25 个文件（含 manifest，不含 SHA 自身）。

## 内容自检

- 2027/2013 查找条目逐条读取；BST/AVL 迁移、分块/红黑/串匹配新增已登记。
- 红黑树、分块查找、B 树计数、KMP next 口径均登记缺口，不伪造完成。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 18 EXCERPT_VERIFIED + 4 BIBLIO_VERIFIED，无 RIGHTS_CLEARED。

## 未完成

- Work B/Work C 未开始；严蔚敏第 7 章、2027 正式原件、OpenDSA 许可条款待补。
