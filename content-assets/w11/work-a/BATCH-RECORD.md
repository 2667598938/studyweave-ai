# W11-A 批次记录

- 批次编号：W11
- 生产者：StudyWeave Work A
- 基准提交：`da91760508f707b30b100141c3d2de7fc1b328ea`
- 分支：`content/w11-a-co04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w11.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-co04.md`、`co04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `co04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w11.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 15；范围内 15；范围外 0。
- 2027 叶子条目 6；大纲关联 16。
- 来源 12；来源映射 15 行。
- 真题来源 3；真题映射 5；真题覆盖 15 行。
- 术语 22；公式线索 2；taxonomy 15 行；缺口 8 行。
- 五态来源：EXCERPT_VERIFIED 11、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CO04 15 个候选、6 个 2027 叶子条目；B04 无候选。
- 建立 13 个来源：2027/2013、NJU17-20、唐朔飞书目、三卷真题、目录页。
- 核对指令格式/操作码扩展/7 种寻址/RISC/机器级表示。
- 目检 2025 Q15-Q17、2024 Q13、2019 Q15，登记 5 道 DIRECT。

## 未完成任务

- Work B 正文、有效地址计算、机器级表示示例、汇编/链接器未完成。
- B04 对齐/大小端缺候选，需转 W09 两点。
- 唐朔飞第5/6章正文、2027 正式原件未取得。

## 待审核事项

1. B04 是否接收 W09 的对齐/大小端两点。
2. 7 种寻址的有效地址口径。
3. 机器级表示是否覆盖 C/汇编/链接器。
4. 2024/2019 机器级题是否还有遗漏。
5. 13 个来源许可。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CO04 正文 | PENDING | 寻址/机器级表示无法对齐 |
| 2027 正式原件 | 未取得 | 范围只能据转载件 |
| 唐朔飞第5/6章 | 未取得 | 中文教材原文不足 |
| 官方真题答案 | 未取得 | 5 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`42e784dd249608618fcba6725ef43776cfe7b317`
- 记录提交：`6f1b60fee6435d672ec438fc0e11b0b82596ed77`

## 下一批任务

**W12**：CO05 中央处理器（03A CO05 候选；2027 五、中央处理器）。启动前读取 Work B/C 最新提交与交接资料。
