# W53-A 批次记录

- 批次编号：W53
- 生产者：StudyWeave Work A
- 基准提交：`4de7a1e6603220371f42b7a71977571f0899cfce`
- 分支：`content/w53-a-po04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w53.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-po04.md`、`po04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `po04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w53.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 19；范围内 0；范围外 0。
- 2027 叶子条目 9；大纲关联 19。
- 来源 9；来源映射 19 行。
- 真题来源 3；真题映射 3；真题覆盖 19 行。
- 术语 19；公式线索 4；taxonomy 19 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 3、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PO04 19 个候选。
- 建立来源：2027 政治大纲、2013 政治大纲官方第4页、教育部马工程教材目录（史纲 ISBN 978-7-04-059901-5）、2023 史纲教材 428 页全文（湘南学院马院公开 PDF）、高教社商品页、2025/2024/2023 政治统考真题、03A 目录。
- 校对 2027 史纲十讲，19/19 范围内。
- 登记 2027 非正式原件、社会性质/辛亥革命意义/五四传播/遵义/中流砥柱缺口。
- 目检三套政治卷，登记 3 道 DIRECT。

## 未完成任务

- Work B 史纲正文、社会性质、辛亥革命意义、五四传播、遵义会议、中流砥柱未完成。
- 2027 正式大纲原件未取得。

## 待审核事项

1. 2027 正式大纲。
2. 社会性质/主要矛盾。
3. 辛亥革命意义与局限。
4. 五四与马克思主义传播。
5. 遵义会议。
6. 抗战中流砥柱。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PO04 正文 | PENDING | 部分条目缺失 |
| 2027 正式大纲 | 未取得 | 第三方转载 |
| 2023 史纲教材 | 已取得 | 428页 |
| 路线表 | 未取得 | 待确认 |

## GitHub 提交 SHA

- 内容提交：`e6a76649f57c8b2b9266c9d71e59114c3a1f7abd`
- 记录提交：`e19191457dc29d1f384274eaf08e6d40b6e733aa`

## 下一批任务

**W54**：PO05 思想道德与法治。启动前读取 Work B/C 最新提交与交接资料。
