# W07-A：DS07 排序资料研究与标准化

- 批次：W07
- 生产者：Doubao-Work-A
- 分支：`content/w07-a-ds07-research`
- 基准提交：`fadc5e9e504c934e28766619c6814dbe8cbb5435`（W06-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

接续 W03–W06 的数据结构章，本批生产 DS07 排序：

| 章节 | 标题 | 03A 候选点 | 2027 叶子条目 |
|---|---|---:|---:|
| DS07 | 排序 | 17 | 12 |
| 合计 | — | **17** | **12** |

17 个候选中 16 个在 2027 范围内，1 个 `OUT_OF_SCOPE`（计数排序扩展）。2027 七（一）至七（十二）共 12 个叶子条目，全部 `EXACT`。

## 交付物

- 来源与权利：`source-registry.csv`（21）、`rights-register.csv`（21）、`source-verification.jsonl`（21）
- 大纲与知识点：`syllabus-item-map.csv`（12）、`knowledge-catalog.csv`（17）
- 来源映射：`ds07-source-map.csv`（29 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（9，全部 DIRECT）、`exam-coverage.csv`（17）
- 交叉与术语：`taxonomy-crosswalk.csv`（17）、`terminology.csv`（30）、`formula-source-clues.csv`（4）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-ds07.md`、`ds07-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（12）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w07.py`

## 关键统计

- 来源深度：PRIMARY 14、PARTIAL 2、TOC_ONLY 1、NONE 0。
- 来源映射：PRIMARY_TEXT 23、ADJACENT_TEXT 5、NO_DIRECT_TEXT 1。
- 2027 条目：EXACT 12、PARTIAL 0、NO_CANDIDATE 0。
- 候选→条目：EXACT 16、PARTIAL 0、OUT_OF_SCOPE 1。
- 真题：DIRECT 9、NO_CANDIDATE 0、官方答案 0。
- taxonomy：ATOM_EXACT 13、ATOM_PARTIAL 3、ATOM_MISSING 1。
- 缺口：HIGH 3、MEDIUM 4、LOW 5。

## 不做什么

- 不写排序算法步骤、伪代码、推导、例题、题库、动画/视频脚本。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”。
- 不把 GitHub 社区实现当教材正文；不把 OpenDSA 节号伪造为印刷页码。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`。

## 已知最大风险

1. 2027 正式大纲原件未取得。
2. 严蔚敏《数据结构》第 2 版第 8 章排序未取得；折半插入、希尔增量、外部排序/败者树无中文教材口径。
3. 败者树无直接算法正文；GitHub README 仅一句实现说明。
4. 计数排序在 2027 无条目，03A 候选只能 `OUT_OF_SCOPE`。
5. k 路归并虚段/最佳归并公式、希尔平均复杂度证明无直接正文。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
