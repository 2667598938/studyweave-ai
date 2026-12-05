# W13-A 批次记录

- 批次编号：W13
- 生产者：StudyWeave Work A
- 基准提交：`f510b8b88fbbf8fab6624e2b03d0f707061ce704`
- 分支：`content/w13-a-co06-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w13.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-co06.md`、`co06-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `co06-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w13.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 13；范围内 13；范围外 0。
- 2027 叶子条目 5；大纲关联 13。
- 来源 12；来源映射 21 行。
- 真题来源 3；真题映射 7；真题覆盖 13 行。
- 术语 16；公式线索 2；taxonomy 13 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 11、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CO06 13 个候选、5 个 2027 叶子条目。
- 建立 12 个来源：2027/2013、NJU27-29、GitHub 开源笔记（Apache-2.0）、唐朔飞书目、三卷真题、目录页。
- 核对总线分类/带宽/定时/事务、I/O接口/编址、查询/中断/嵌套/DMA。
- 目检 7 道真题并登记 DIRECT。

## 未完成任务

- Work B 正文、总线时序图、中断屏蔽字、DMA控制器结构未完成。
- 唐朔飞总线/IO章正文、2027 正式原件未取得。
- GitHub 笔记只作旁证。

## 待审核事项

1. 总线仲裁是否作为 2027 扩展。
2. 中断屏蔽/多重中断深度。
3. DMA 三种工作方式口径。
4. GitHub 笔记引用范围。
5. 12 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CO06 正文 | PENDING | 时序/结构图无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 唐朔飞总线/IO章 | 未取得 | 中文教材原文不足 |
| 官方真题答案 | 未取得 | 7 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`1bcc9c69cbd0a995a93d7943de93c1ee60b97cdf`
- 记录提交：`beae3d7a6631167df4f82ddbbf21755d2501bea8`

## 下一批任务

**W14**：NET01–NET03 网络体系/物理层/数据链路（03A 连续块）。启动前读取 Work B/C 最新提交与交接资料。
