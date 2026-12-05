# W03-A：DS01–DS03 资料研究与标准化

- 批次：W03
- 生产者：Doubao-Work-A
- 分支：`content/w03-a-ds01-03-research`
- 基准提交：`44fcc41f701a3b0a195280efd63e5641346814f0`（W02-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

本批按 03A 章节顺序，接续 W01-A（OS01–OS03）与 W02-A（OS04–OS06），生产数据结构前三个章节：

| 章节 | 标题 | 03A 候选点 | 2027 条目 |
|---|---|---:|---:|
| DS01 | 数据结构·基础 | 7 | 2 |
| DS02 | 线性表 | 12 | 4 |
| DS03 | 栈队列数组 | 17 | 6 |
| 合计 | — | **36** | **12** |

2027 数据结构条目共 12 条；本批 36 个候选点全部落在 2027 DS01–DS03 范围内，其中 `EXACT` 26、`PARTIAL` 10、`OUT_OF_SCOPE` 0。

## 交付物

- 来源与权利：`source-registry.csv`（11）、`rights-register.csv`（11）、`source-verification.jsonl`（11）
- 大纲与知识点：`syllabus-item-map.csv`（12）、`knowledge-catalog.csv`（36）
- 分章来源映射：`ds01-source-map.csv`、`ds02-source-map.csv`、`ds03-source-map.csv`（合计 56 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（5）、`exam-coverage.csv`（36）
- 交叉与术语：`taxonomy-crosswalk.csv`（36）、`terminology.csv`（51）、`formula-source-clues.csv`（6）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-ds01-03.md`、`ds01-03-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（14）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w03.py`

## 关键统计

- 来源深度：PRIMARY 12、PARTIAL 11、TOC_ONLY 11、NONE 2。
- 来源映射层级：SECTION_TOC_ONLY 31、PRIMARY_TEXT 12、ADJACENT_TEXT 9、EXAM_QUESTION 2、NO_DIRECT_TEXT 2。
- 2027 条目映射：EXACT 6、PARTIAL 6、NO_CANDIDATE 0。
- 真题：DIRECT 5、SUPPORTING 0、LEGACY 0、官方答案 0。
- taxonomy：ATOM_EXACT 29、ATOM_PARTIAL 4、ATOM_MISSING 3。
- 缺口：HIGH 6、MEDIUM 5、LOW 3。

## 不做什么

- 不写知识正文、公式推导、例题、题库、动画脚本、视频脚本、字幕、知识图谱或评测题；这些属于 Work B / Work C。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”；不把版本未匹配的样张写成“2025 第 2 版正文”。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`，等待 55 批完成后的统一审计。

## 已知最大风险

1. 2027 正式大纲原件未取得，只有第三方转载件与正式书目页。
2. 严蔚敏《数据结构》第 2 版正文未取得；DS01/DS02 多个定义与算法只能定位到目录。
3. 第 5 章样张与 2025 第 2 版目录的章节编号/页码不一致，只能作公式旁证。
4. 静态链表、有序表合并、快慢指针、栈队列互相实现、三对角矩阵公式存在直接来源缺口。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
