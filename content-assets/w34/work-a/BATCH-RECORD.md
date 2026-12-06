# W34-A 批次记录

- 批次编号：W34
- 生产者：StudyWeave Work A
- 基准提交：`d30bae6e9f3ba4b02af245745f43c3deb765a289`
- 分支：`content/w34-a-la05-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w34.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-la05.md`、`la05-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `la05-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w34.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 8；范围内 0；范围外 0。
- 2027 叶子条目 4；大纲关联 8。
- 来源 11；来源映射 8 行。
- 真题来源 3；真题映射 1；真题覆盖 8 行。
- 术语 8；公式线索 7；taxonomy 8 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 LA05 8 个候选。
- 建立 11 类来源：2027/2013 大纲、MIT OCW 4 讲、GitHub 线代笔记、03A 目录、三卷真题。
- 核对特征多项式/特征值/特征向量/相似/对角化/实对称/正交对角化/矩阵幂。
- 目检 2024 Q21，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、重数、正定衔接未完成。
- 2019 卷未解析。

## 待审核事项

1. 几何/代数重数补正文。
2. 矩阵幂归属。
3. 正定与二次型衔接。
4. 2019 卷附件继续解析。
5. MIT OCW 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B LA05 正文 | PENDING | 重数缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅MIT/GitHub |
| 路线表 | 未取得 | LA05定位待确认 |

## GitHub 提交 SHA

- 内容提交：`4b43882b1c0e9a8712dca9d35d0ff07281cdc936`
- 记录提交：`91b261e70206eb2b2119564412d6c1e29693980f`

## 下一批任务

**W35**：LA06 二次型（03A 9 个候选）。启动前读取 Work B/C 最新提交与交接资料。
