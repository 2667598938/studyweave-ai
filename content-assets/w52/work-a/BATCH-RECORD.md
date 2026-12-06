# W52-A 批次记录

- 批次编号：W52
- 生产者：StudyWeave Work A
- 基准提交：`952407100797278a6b102ad7f7218b064cf9abc1`
- 分支：`content/w52-a-po02-03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w52.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-po02+po03.md`、`po02+po03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `po02+po03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w52.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 25；范围内 0；范围外 0。
- 2027 叶子条目 9；大纲关联 25。
- 来源 8；来源映射 25 行。
- 真题来源 3；真题映射 3；真题覆盖 25 行。
- 术语 24；公式线索 4；taxonomy 25 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PO02 8 + PO03 17 共 25 个候选。
- 建立来源：2027 政治大纲（第三方转载）、2013 政治大纲官方第3-4页、教育部已出版马工程教材目录（毛中特 ISBN 978-7-04-059903-9、习思想 ISBN 978-7-04-061053-6）、2025/2024/2023 政治统考真题、03A 目录。
- 校对 2027 毛中特（一）—（九）与习思想（一）—（十八），25/25 范围内。
- 登记 2027 非正式原件、毛中特（六）无候选、主要矛盾/中国式现代化/科教/生态缺口。
- 目检三套政治卷，登记 3 道 DIRECT。

## 未完成任务

- Work B 毛中特/习思想正文、理论体系形成、主要矛盾、中国式现代化、科教、生态未完成。
- 2027 正式大纲原件、两本教材全文未取得。

## 待审核事项

1. 2027 正式大纲。
2. 2013 剩余页。
3. 毛中特（六）理论体系形成。
4. 新时代主要矛盾。
5. 中国式现代化五特征。
6. 教育科技人才/双碳。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PO02/PO03 正文 | PENDING | 部分条目缺失 |
| 2027 正式大纲 | 未取得 | 第三方转载 |
| 毛中特/习思想教材 | 仅目录/ISBN | 未取全文 |
| 路线表 | 未取得 | 合并待确认 |

## GitHub 提交 SHA

- 内容提交：`8459ca60d21225f8a2c43dffdd3b2e8bf30422f4`
- 记录提交：`23f734a359066fa9a6795b2b043861bc7e6f347b`

## 下一批任务

**W53**：PO04 中国近现代史纲要。启动前读取 Work B/C 最新提交与交接资料。
