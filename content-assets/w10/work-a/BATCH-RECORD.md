# W10-A 批次记录

- 批次编号：W10
- 生产者：StudyWeave Work A
- 基准提交：`c608ec389924d3fec295cb9f78e6741e6137e160`
- 分支：`content/w10-a-co03-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w10.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-co03.md`、`co03-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `co03-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w10.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 24；范围内 24；范围外 0。
- 2027 叶子条目 7；大纲关联 25。
- 来源 17；来源映射 25 行。
- 真题来源 3；真题映射 4；真题覆盖 24 行。
- 术语 26；公式线索 5；taxonomy 24 行；缺口 11 行。
- 五态来源：EXCERPT_VERIFIED 16、BIBLIO_VERIFIED 1、TOC_ONLY 0、LOCATED 0。

## 已完成任务

- 确定 CO03 24 个候选、7 个 2027 叶子条目。
- 建立 17 个来源：2027 转载/书目/2013 存档、NJU 9 份讲义、唐朔飞书目、三卷真题、真题目录。
- 核对层次/SRAM/DRAM/Flash/芯片扩展/交叉编址/磁盘/SSD/Cache/虚存/TLB。
- 目检 2024 Q16-Q18、2019 Q14，登记 4 道 DIRECT；2025 未发现 CO03 题。

## 未完成任务

- Work B 正文、容量/访问时间公式、地址划分图、例题题库未完成。
- 段式/段页式、SSD 细节、ROM 扩展未展开。
- 唐朔飞第4章正文、2027 正式原件未取得。

## 待审核事项

1. ROM 是否作为 2027 B03 扩展。
2. 磁盘容量/访问时间公式的教材口径。
3. SSD 磨损均衡/FTL 是否进大纲。
4. 段式/段页式深度。
5. Cache AMAT 与 CPI 口径。
6. 17 个来源的许可状态。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CO03 正文 | PENDING | 公式/地址划分无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能据转载件 |
| 唐朔飞第4章 | 未取得 | 中文教材原文/页码不足 |
| 官方真题答案 | 未取得 | 4 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`fc015429c50b6a62b32537092b76fd831c4214ab`
- 记录提交：`25b084d58d2f72939c41abfb7b82bec450444578`

## 下一批任务

**W11**：CO04 指令系统（03A CO04 候选；2027 四、指令系统）。启动前读取 Work B/C 最新提交与交接资料。
