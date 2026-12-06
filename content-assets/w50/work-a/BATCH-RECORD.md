# W50-A 批次记录

- 批次编号：W50
- 生产者：StudyWeave Work A
- 基准提交：`cf19d37bee38198cb66ef0bbde18b6f33fe4c050`
- 分支：`content/w50-a-ct08-09-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w50.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ct08+ct09.md`、`ct08+ct09-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `ct08+ct09-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w50.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 27；范围内 0；范围外 0。
- 2027 叶子条目 10；大纲关联 27。
- 来源 13；来源映射 27 行。
- 真题来源 3；真题映射 3；真题覆盖 27 行。
- 术语 27；公式线索 8；taxonomy 27 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 8、BIBLIO_VERIFIED 0、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CT08 10 + CT09 17 共 27 个候选，拆 10 组。
- 建立 12 类来源：03A目录、TUP 自动控制原理第3版第8章、AMC 数字控制开放课、东南大学采样讲义、MCT 现代控制第2-6章（GitHub Pages）、TUP 现代控制技术样章、3份公开课程期末卷。
- 核对采样/保持/Z变换/脉冲传递/离散稳定/数字控制器、状态空间/状态转移/可控可观/标准型/反馈/观测器/李雅普诺夫。
- 登记无官方考纲、无统考真题、Jury/数字控制器/最小实现/降维/最优缺口。
- 目检三份课程卷，登记 3 道 DIRECT/ENRICHMENT_ONLY。

## 未完成任务

- Work B 离散/现代正文、Jury、数字控制器、最小实现、降维/分离、最优控制未完成。
- 2027 控制类官方考纲与统考真题未取得。

## 待审核事项

1. 控制类官方考纲。
2. 统考真题。
3. Jury 判据。
4. 数字控制器设计。
5. 最小实现。
6. 降维/分离与 LQR。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CT08/CT09 正文 | PENDING | 考纲/真题不足 |
| 2027 控制类考纲 | 未取得 | 科目待确认 |
| 统考真题 | 未取得 | 仅课程卷 |
| 路线表 | 未取得 | 合并待确认 |

## GitHub 提交 SHA

- 内容提交：`77c9d16f74eaddfe6dea69d2ac0183d3ec63b03c`
- 记录提交：`af908bc2637d27718ae376cbaf4244e1045bf3da`

## 下一批任务

**W51**：PO01 马克思主义基本原理。启动前读取 Work B/C 最新提交与交接资料。
