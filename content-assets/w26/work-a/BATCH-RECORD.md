# W26-A 批次记录

- 批次编号：W26
- 生产者：StudyWeave Work A
- 基准提交：`ecf47b44cb8c4c2df6bf2f23b39f096c11215d8b`
- 分支：`content/w26-a-ma06-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w26.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ma06.md`、`ma06-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ma06-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w26.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 10；范围内 0；范围外 0。
- 2027 叶子条目 9；大纲关联 11。
- 来源 14；来源映射 13 行。
- 真题来源 3；真题映射 1；真题覆盖 10 行。
- 术语 12；公式线索 7；taxonomy 10 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 4、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 MA06 10 个候选。
- 建立 14 类来源：2027/2013 大纲、OpenStax Calculus Vol2/Vol3 6 节、Trench、GitHub 数学笔记、03A 目录、三卷真题。
- 核对基本概念/可分离/齐次/一阶线性/二阶齐次/非齐次/特征根/应用。
- 目检 2024 Q14，登记 1 道 DIRECT。

## 未完成任务

- Work B 正文、伯努利、全微分、可降阶、欧拉、高于二阶未完成。
- 线性解结构、变量代换候选不足；中文教材未取得。

## 待审核事项

1. B07 扩展一阶方程与可降阶补候选。
2. 变量代换是否单列。
3. 解结构定理补正文。
4. 2019 卷附件继续解析。
5. OpenStax/Trench NC-SA 许可边界。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B MA06 正文 | PENDING | B07整块缺失 |
| 2027 正式原件 | 未取得 | 只能据转载件 |
| 中文教材 | 未取得 | 仅OpenStax/Trench |
| 路线表 | 未取得 | MA06定位待确认 |

## GitHub 提交 SHA

- 内容提交：`4177e929170c2bc11aac381b4c78ed25fc53e05a`
- 记录提交：`1caeb8152f4e9e65131de641abf29c02007e94a6`

## 下一批任务

**W27**：MA07 向量代数与空间解析几何（03A 14 个候选）。启动前读取 Work B/C 最新提交与交接资料。
