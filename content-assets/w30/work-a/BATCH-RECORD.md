# W30-A 批次记录

- 批次编号：W30
- 生产者：StudyWeave Work A
- 基准提交：`4a9f2268ddb8681e0220b18b3140f197cb7a39d5`
- 分支：`content/w30-a-la01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w30.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-la01.md`、`la01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `la01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w30.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 7；范围内 0；范围外 0。
- 2027 叶子条目 3；大纲关联 7。
- 来源 11；来源映射 7 行。
- 真题来源 3；真题映射 0；真题覆盖 7 行。
- 术语 7；公式线索 6；taxonomy 7 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 LA01 7 个候选。
- 建立 10 类来源：2027/2013 大纲、MIT OCW 4 页、GitHub 线代笔记、03A 目录、三卷真题。
- 核对排列/逆序/定义/性质/展开/余子式/Cramer。
- 2024/2025 未检出 LA01 题，未伪造题。

## 未完成任务

- Work B 正文、Vandermonde/特殊行列式、几何意义未完成。
- 2019 卷未解析。

## 待审核事项

1. Cramer 归属。
2. Vandermonde/特殊行列式补候选。
3. 几何意义补正文。
4. 2019 卷附件继续解析。
5. MIT OCW 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B LA01 正文 | PENDING | 特殊行列式缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅MIT/GitHub |
| 路线表 | 未取得 | LA01定位待确认 |

## GitHub 提交 SHA

- 内容提交：`f3153a4515d8bb7f56b06263207e00608b99a40e`
- 记录提交：`431452aff2b01043537437a2b1055885bc77ccd2`

## 下一批任务

**W31**：LA02 矩阵（03A 9 个候选）。启动前读取 Work B/C 最新提交与交接资料。
