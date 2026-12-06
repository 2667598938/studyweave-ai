# W43-A 批次记录

- 批次编号：W43
- 生产者：StudyWeave Work A
- 基准提交：`5572069ae4c63749d0fe025857da9870454544bd`
- 分支：`content/w43-a-en03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w43.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-en03.md`、`en03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `en03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w43.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 17；范围内 0；范围外 0。
- 2027 叶子条目 3；大纲关联 17。
- 来源 6；来源映射 17 行。
- 真题来源 3；真题映射 3；真题覆盖 17 行。
- 术语 14；公式线索 3；taxonomy 17 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 1、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 EN03 17 个候选（16 考试 + 1 任务）。
- 建立 6 类来源：2013 官方大纲、2027 官方书页、03A 目录、2025/2024/2023 英语一真题。
- 核对主旨/段落/细节/推理/态度/词义/例证/观点事实/逻辑/转折/因果/同义/排除/偷换/范围/定位/限时。
- 登记阅读教材、逐题定位、干扰项分类缺口。
- 目检三卷 Part A，登记 3 道 DIRECT（块题）。

## 未完成任务

- Work B 阅读题型正文、逐题证据、干扰项分类未完成。
- 2027 大纲全文未取得。

## 待审核事项

1. 限时训练转 Work C。
2. 逐题证据定位。
3. 干扰项分类。
4. 阅读教材。
5. 2025-2023 阅读文本版权。
6. 2027 大纲全文。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B EN03 阅读正文 | PENDING | 逐题证据不足 |
| 2027 英语一大纲全文 | 未取得 | 仅书页 |
| 阅读教材 | 未取得 | 仅真题 |
| 路线表 | 未取得 | EN03定位待确认 |

## GitHub 提交 SHA

- 内容提交：`b88a39ec74160b47b90898efb786bb0f15c414a1`
- 记录提交：`15a6d575d527ed8b5109dadfd655ab93a1c4739a`

## 下一批任务

**W44**：EN04 完形与写作基础。启动前读取 Work B/C 最新提交与交接资料。
