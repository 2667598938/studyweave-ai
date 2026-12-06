# W31-A 批次记录

- 批次编号：W31
- 生产者：StudyWeave Work A
- 基准提交：`534b8c46909d1d6441bc1af91fe34e1d84bae8f2`
- 分支：`content/w31-a-la02-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w31.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-la02.md`、`la02-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `la02-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w31.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 9；范围内 0；范围外 0。
- 2027 叶子条目 6；大纲关联 9。
- 来源 12；来源映射 9 行。
- 真题来源 3；真题映射 2；真题覆盖 9 行。
- 术语 9；公式线索 8；taxonomy 9 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 LA02 9 个候选。
- 建立 12 类来源：2027/2013 大纲、MIT OCW 5 讲、GitHub 线代笔记、03A 目录、三卷真题。
- 核对运算/转置/逆/伴随/分块/初等/秩/方程。
- 目检 2025 Q6、2024 Q7，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、矩阵等价、特殊矩阵未完成。
- 2019 卷未解析；MIT 第5讲未取得。

## 待审核事项

1. 矩阵等价补候选。
2. 特殊矩阵补候选。
3. 矩阵方程归属。
4. 2019 卷附件继续解析。
5. MIT OCW 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B LA02 正文 | PENDING | 等价/特殊矩阵缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅MIT/GitHub |
| 路线表 | 未取得 | LA02定位待确认 |

## GitHub 提交 SHA

- 内容提交：`d131b5a94c99e25e9ef3167a8079c6d36fae74dd`
- 记录提交：`30272252c2534ddca3149434a56b9e95ef04eacf`

## 下一批任务

**W32**：LA03 向量（03A 10 个候选）。启动前读取 Work B/C 最新提交与交接资料。
