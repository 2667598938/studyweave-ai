# W37-A 批次记录

- 批次编号：W37
- 生产者：StudyWeave Work A
- 基准提交：`acb8f6e35f616dc6d29cf99c6487dc6b3a49635b`
- 分支：`content/w37-a-pr02-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w37.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-pr02.md`、`pr02-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `pr02-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w37.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 11；范围内 0；范围外 0。
- 2027 叶子条目 4；大纲关联 11。
- 来源 16；来源映射 11 行。
- 真题来源 3；真题映射 2；真题覆盖 11 行。
- 术语 11；公式线索 9；taxonomy 11 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 PR02 11 个候选。
- 建立 15 类来源：2027/2013 大纲、OpenStax 9 节、MIT 18.05、03A 目录、三卷真题。
- 核对分布函数/离散/连续/0-1/二项/泊松/几何/均匀/指数/正态/函数分布。
- 补记超几何分布术语缺口。
- 目检 2025 Q9、2024 Q10，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、超几何候选、0-1单独条目、泊松定理、函数分布公式法未完成。
- 2019 卷未解析。

## 待审核事项

1. 超几何分布应补候选。
2. 0-1分布是否独立立条。
3. 泊松定理条件。
4. 函数分布公式法。
5. 2019 卷附件继续解析。
6. OpenStax 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B PR02 正文 | PENDING | 超几何/函数分布不足 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax/MIT |
| 路线表 | 未取得 | PR02定位待确认 |

## GitHub 提交 SHA

- 内容提交：`3bb10cd17122825b018820d90181673a3d7c09ab`
- 记录提交：`13bbdeed75f93740d8db5d7260c0b1f567a99e26`

## 下一批任务

**W38**：PR03 多维随机变量（03A 候选待读取）。启动前读取 Work B/C 最新提交与交接资料。
