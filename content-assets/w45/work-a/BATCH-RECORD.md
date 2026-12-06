# W45-A 批次记录

- 批次编号：W45
- 生产者：StudyWeave Work A
- 基准提交：`f8c15459f14e8df73f07540de97afedcab03c863`
- 分支：`content/w45-a-en05-06-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w45.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-en05+en06.md`、`en05+en06-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `en05+en06-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w45.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 15；范围内 0；范围外 0。
- 2027 叶子条目 8；大纲关联 15。
- 来源 8；来源映射 15 行。
- 真题来源 3；真题映射 3；真题覆盖 15 行。
- 术语 15；公式线索 3；taxonomy 15 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 2、BIBLIO_VERIFIED 2、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 EN05 8 + EN06 7 共 15 个候选。
- 建立 8 类来源：2013英语一/二官方存档、2027英语一书页、2027英语二专题页、03A目录、2025英语一/二真题、2024英语一真题。
- 核对英语一新题型/翻译/写作/套卷与英语二新题型/翻译/图表作文。
- 登记 2027全文、备选题型组合、评分标准缺口。
- 目检三卷，登记 3 道 DIRECT。

## 未完成任务

- Work B 英语一新题型/翻译/写作、英语二新题型/翻译/图表作文正文未完成。
- 2027英语一/二全文未取得。

## 待审核事项

1. 2027英语一/二全文。
2. 新题型备选题型组合。
3. 翻译/写作评分标准。
4. 图表作文教材。
5. 真题许可。
6. 套卷任务化。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B EN05/EN06 正文 | PENDING | 评分不足 |
| 2027英语一/二全文 | 未取得 | 书页/专题页 |
| 路线表 | 未取得 | 合并待确认 |

## GitHub 提交 SHA

- 内容提交：`e9dc3300cd3f3295cb5ce5c9b622322e95b1b078`
- 记录提交：`841259c1fd9e4b521f6faa9ea824cdeda6cb1274`

## 下一批任务

**W46**：CT01+CT02 计算机基础与数据表示。启动前读取 Work B/C 最新提交与交接资料。
