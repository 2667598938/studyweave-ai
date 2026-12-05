# W05-A 质量报告

- 批次：W05
- 生产者：Doubao-Work-A
- 校验时间：2026-12-05
- 状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 机器校验

- 25 个必需文件存在（validator 的 REQUIRED；另有 `tools/validate_w05.py`，总计 26 个文件）。
- CSV/JSONL 全部可解析。
- `source-registry.csv` 15 / `rights-register.csv` 15，source_id 闭合。
- `source-verification.jsonl` 15 行，引用闭合。
- `syllabus-item-map.csv` 10 行；`knowledge-catalog.csv` 19 行。
- `ds05-source-map.csv` 23 行，19 点全覆盖。
- `exam-question-mapping.csv` 4 行，3 DIRECT + 1 NO_CANDIDATE。
- `taxonomy-crosswalk.csv` 19 行；0 个缺失原子、2 个 PARTIAL。
- `exam-coverage.csv` 19 行；`terminology.csv` 26 行；`formula-source-clues.csv` 4 行；`missing-evidence.csv` 11 行。
- `SHA256SUMS.txt` 覆盖 25 个文件（含 manifest，不含 SHA 自身）。

## 内容自检

- 2027/2013 图条目逐条读取；2027 新增存储条目已登记。
- 十字链表/邻接多重表、AOE/关键路径、图算法复杂度、2019 Q6 均登记缺口，不伪造完成。
- 所有真题 `VISUAL_INSPECTED + NOT_OFFICIAL_VERIFIED`，无官方答案。
- 来源状态 12 EXCERPT_VERIFIED + 3 BIBLIO_VERIFIED，无 RIGHTS_CLEARED。

## 未完成

- Work B/Work C 未开始；严蔚敏第 7 章、2027 正式原件、OpenDSA 许可条款待补。
