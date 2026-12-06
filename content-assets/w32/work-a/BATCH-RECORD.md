# W32-A 批次记录

- 批次编号：W32
- 生产者：StudyWeave Work A
- 基准提交：`24ecd594d2376257630a8bb9ed184c24b40592b4`
- 分支：`content/w32-a-la03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w32.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-la03.md`、`la03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `la03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w32.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 10；范围内 0；范围外 0。
- 2027 叶子条目 5；大纲关联 10。
- 来源 12；来源映射 10 行。
- 真题来源 3；真题映射 2；真题覆盖 10 行。
- 术语 10；公式线索 8；taxonomy 10 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 LA03 10 个候选。
- 建立 11 类来源：2027/2013 大纲、MIT OCW 5 讲、GitHub 线代笔记、03A 目录、三卷真题。
- 核对组合/相关/无关/极大/秩/空间/基/内积/正交化。
- 目检 2025 Q6、2024 Q6，登记 2 道 DIRECT。

## 未完成任务

- Work B 正文、等价向量组、秩关系、过渡矩阵未完成。
- 2019 卷未解析。

## 待审核事项

1. 等价向量组补候选。
2. 秩关系补正文。
3. 过渡矩阵补候选。
4. 2019 卷附件继续解析。
5. MIT OCW 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B LA03 正文 | PENDING | 等价/过渡矩阵缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅MIT/GitHub |
| 路线表 | 未取得 | LA03定位待确认 |

## GitHub 提交 SHA

- 内容提交：`30ec4124f391b576b1b9bd1ddff858c89ac3606f`
- 记录提交：`2d44559962ffad5288758706c9a1ae7e3bf5882d`

## 下一批任务

**W33**：LA04 线性方程组（03A 8 个候选）。启动前读取 Work B/C 最新提交与交接资料。
