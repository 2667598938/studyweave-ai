# W08-A 批次记录

- 批次编号：W08
- 生产者：Doubao-Work-A
- 基准提交：`12b9fbacd8ccd96e2651ba8b35dfe5eb9b286101`
- 分支：`content/w08-a-co01-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w08.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-co01.md`、`co01-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 来源映射 | `co01-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w08.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 11：CO01 11；范围内 9、范围外 2。
- 2027 叶子条目 5；全部 `EXACT`；大纲关联 9。
- 来源 20；来源映射 20 行。
- 真题来源 3；真题映射 2（1 DIRECT + 1 SUPPORTING）；真题覆盖 11 行。
- 术语 39；公式线索 6；taxonomy 11 行；缺口 12 行。
- 五态来源：EXCERPT_VERIFIED 13、BIBLIO_VERIFIED 4、TOC_ONLY 1、LOCATED 2。

## 已完成任务

- 确定 W08 范围：CO01 11 个候选、5 个 2027 叶子条目。
- 逐条读取 2027 一（一）至一（二）与 2013 一、计算机系统概述，完成 5 条对应与“发展历程删除/软件分类合并/性能前缀扩展”对比。
- 建立 20 个来源：2027 转载件/书目页、2013 存档、唐朔飞官方书目页/学习指导页/非官方样本、XUST 课程讲义、DLUTCI 习题、Cathy 课程讲义、Plantz 开放教材、Toronto 性能讲义、CS:APP 图题目录、NIST SI 前缀、三卷真题、真题目录页、No Starch 书目页、北交大/清华课程摘要。
- 核对冯·诺依曼、层次结构、软硬件接口、主频/CPI/MIPS/FLOPS/执行时间。
- 目检 2025 Q16/Q18，登记 1 DIRECT + 1 SUPPORTING；2024/2019 未发现 CO01 题。

## 未完成任务

- Work B 正文、冯·诺依曼五大部件展开、工作步骤、性能公式推导、例题、题库未完成。
- Work C 动画/实验/视频未开始。
- 唐朔飞第 1 章正文未取得。
- 层次结构级数、链接、FLOPS G~Z 定义待核。

## 待审核事项

1. 层次结构到底是六级还是七级（XUST vs Cathy）。
2. 冯·诺依曼五大部件与“五大功能”的教材口径。
3. 机器字长/加速比是否作为扩展保留。
4. 链接在 2027 中的边界。
5. FLOPS G~Z 的单位定义与读法。
6. 20 个来源的许可状态；唐朔飞样本非官方。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B CO01 正文 | PENDING | 概念/公式无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能据转载件 |
| 唐朔飞第 1 章 | 未取得 | 中文教材原文/页码不足 |
| 层次结构统一口径 | 冲突 | Work B 不能写死级数 |
| 官方真题答案 | 未取得 | 2 题 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`77c01170fb3d5c56f201a2d3139629fd263b2900`
- 记录提交：`6a9d7dfd51555a6188f936c7fd41e74e4d84de3b`

## 下一批任务

**W09**：CO02 数据的表示和运算（03A CO02 候选；2027 二、数据的表示和运算）。启动前读取 Work B/C 最新提交与交接资料。
