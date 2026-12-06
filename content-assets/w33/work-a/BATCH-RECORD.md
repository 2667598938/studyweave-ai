# W33-A 批次记录

- 批次编号：W33
- 生产者：StudyWeave Work A
- 基准提交：`302752be33f9403713deae5c2b86bc0bab5b3a91`
- 分支：`content/w33-a-la04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w33.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-la04.md`、`la04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `la04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w33.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 8；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 8。
- 来源 11；来源映射 8 行。
- 真题来源 3；真题映射 2；真题覆盖 8 行。
- 术语 8；公式线索 7；taxonomy 8 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 LA04 8 个候选。
- 建立 12 类来源：2027/2013 大纲、MIT OCW 4 讲、GitHub 线代笔记、03A 目录、三卷真题。
- 核对齐次/非齐次/判定/基础解系/解空间/通解/消元/参数。
- 目检 2025 Q6、2024 Q5，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、Cramer、参数方程组、解空间维数未完成。
- MIT L7 bytes 未核；2019 卷未解析。

## 待审核事项

1. Cramer补候选。
2. 参数方程组归属。
3. 解空间维数补正文。
4. 2019 卷附件继续解析。
5. MIT OCW 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B LA04 正文 | PENDING | Cramer缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅MIT/GitHub |
| 路线表 | 未取得 | LA04定位待确认 |

## GitHub 提交 SHA

- 内容提交：`4577fdf957b156140673580c6d8033d6cb879b06`
- 记录提交：`c0592e6abb4e597567f602667fb85550f45d1724`

## 下一批任务

**W34**：LA05 特征值（03A 8 个候选）。启动前读取 Work B/C 最新提交与交接资料。
