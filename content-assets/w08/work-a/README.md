# W08-A：CO01 计算机系统概述资料研究与标准化

- 批次：W08
- 生产者：Doubao-Work-A
- 分支：`content/w08-a-co01-research`
- 基准提交：`12b9fbacd8ccd96e2651ba8b35dfe5eb9b286101`（W07-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

接续 W07，本批进入计算机组成原理 CO01：

| 章节 | 标题 | 03A 候选点 | 2027 叶子条目 |
|---|---|---:|---:|
| CO01 | 计算机系统概述 | 11 | 5 |
| 合计 | — | **11** | **5** |

11 个候选中 9 个在 2027 范围内，2 个 `OUT_OF_SCOPE`（机器字长、加速比）。2027 一（一）4 条 + 一（二）1 条，共 5 个叶子条目，全部 `EXACT`。

## 交付物

- 来源与权利：`source-registry.csv`（20）、`rights-register.csv`（20）、`source-verification.jsonl`（20）
- 大纲与知识点：`syllabus-item-map.csv`（5）、`knowledge-catalog.csv`（11）
- 来源映射：`co01-source-map.csv`（20 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（2，1 DIRECT + 1 SUPPORTING）、`exam-coverage.csv`（11）
- 交叉与术语：`taxonomy-crosswalk.csv`（11）、`terminology.csv`（39）、`formula-source-clues.csv`（6）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-co01.md`、`co01-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（12）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w08.py`

## 关键统计

- 来源深度：PRIMARY 9、PARTIAL 0、TOC_ONLY 2、NONE 0。
- 来源映射：PRIMARY_TEXT 12、ADJACENT_TEXT 5、BIBLIO_TOC 1、SYLLABUS_TEXT 1、STANDARD_TEXT 1。
- 2027 条目：EXACT 5、PARTIAL 0、NO_CANDIDATE 0。
- 候选→条目：EXACT 9、OUT_OF_SCOPE 2。
- 真题：DIRECT 1、SUPPORTING 1、官方答案 0。
- taxonomy：ATOM_EXACT 5、ATOM_PARTIAL 2、ATOM_MISSING 4。
- 缺口：HIGH 2、MEDIUM 5、LOW 5。

## 不做什么

- 不写冯·诺依曼五大部件的展开、工作步骤、公式推导、例题、题库、动画/视频脚本。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”。
- 不把课程讲义当教材原文；不把层次结构级数写死。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`。

## 已知最大风险

1. 2027 正式大纲原件未取得。
2. 唐朔飞第 1 章正文未取得（样本仅前言/目录 17 页）。
3. 层次结构级数：XUST 六级 vs Cathy 七级，口径冲突。
4. 机器字长、加速比不在 2027/2013 考纲，03A 候选只能 `OUT_OF_SCOPE`。
5. 链接、FLOPS G~Z 无计算机性能语境正文。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
