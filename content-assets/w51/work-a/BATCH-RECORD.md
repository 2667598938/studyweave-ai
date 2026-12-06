# W51-A 批次记录

- 批次编号：W51
- 生产者：StudyWeave Work A
- 基准提交：`c9f0e245c18217825ffe3f734e9da74339489269`
- 分支：`content/w51-a-po01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w51.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-po01.md`、`po01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `po01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w51.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 29；范围内 0；范围外 0。
- 2027 叶子条目 8；大纲关联 29。
- 来源 9；来源映射 29 行。
- 真题来源 3；真题映射 3；真题覆盖 29 行。
- 术语 30；公式线索 4；taxonomy 29 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PO01 29 个候选，按 2027 马原八节拆 8 组。
- 建立来源：2027 政治大纲（第三方转载）、2013 政治大纲官方第1-2页、2023 版马工程教材书目、HIT-OpenCS GitHub 扫描件、2025/2024/2023 政治统考真题、03A 目录。
- 校对 2027 马原（一）—（八）与 03A 29 项，范围内 29/29。
- 登记 2027 非正式原件、2013 仅两页、否定之否定/资本循环/平均利润/垄断缺口。
- 目检三套政治卷，登记 3 道 DIRECT。

## 未完成任务

- Work B 马原正文、否定之否定、资本循环周转、社会再生产、平均利润、垄断价格未完成。
- 2027 正式大纲原件、2013 其余页未取得。

## 待审核事项

1. 2027 正式大纲。
2. 2013 剩余页。
3. 否定之否定。
4. 资本循环/周转/再生产。
5. 平均利润/垄断价格。
6. 共产主义理想。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PO01 正文 | PENDING | 部分条目缺失 |
| 2027 正式大纲 | 未取得 | 第三方转载 |
| 2013 其余页 | 未取得 | 仅1-2页 |
| 路线表 | 未取得 | PO01定位待确认 |

## GitHub 提交 SHA

- 内容提交：`226ec900a794f3e65e2dd6caa09fc7bf9ca940c9`
- 记录提交：`cf7630fccd09cb2e0243ac8d79121a06c8df952b`

## 下一批任务

**W52**：PO02+PO03 毛中特与习近平新时代中国特色社会主义思想。启动前读取 Work B/C 最新提交与交接资料。
