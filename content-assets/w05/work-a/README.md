# W05-A：DS05 图资料研究与标准化

- 批次：W05
- 生产者：Doubao-Work-A
- 分支：`content/w05-a-ds05-research`
- 基准提交：`2df248cd822869c8d31557b1bef6d7b838ff5d02`（W04-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

接续 W01-A（OS01–OS03）、W02-A（OS04–OS06）、W03-A（DS01–DS03）、W04-A（DS04），本批生产 DS05 图：

| 章节 | 标题 | 03A 候选点 | 2027 叶子条目 |
|---|---|---:|---:|
| DS05 | 图 | 19 | 10 |
| 合计 | — | **19** | **10** |

2027 五（一）至五（四）4 共 10 个叶子条目；03A 19 个候选均可映射，`EXACT` 18、`PARTIAL` 1（“图算法复杂度”2027 未单列）。

## 交付物

- 来源与权利：`source-registry.csv`（15）、`rights-register.csv`（15）、`source-verification.jsonl`（15）
- 大纲与知识点：`syllabus-item-map.csv`（10）、`knowledge-catalog.csv`（19）
- 来源映射：`ds05-source-map.csv`（23 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（4，DIRECT 3、NO_CANDIDATE 1）、`exam-coverage.csv`（19）
- 交叉与术语：`taxonomy-crosswalk.csv`（19）、`terminology.csv`（26）、`formula-source-clues.csv`（4）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-ds05.md`、`ds05-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（11）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w05.py`

## 关键统计

- 来源深度：PRIMARY 13、PARTIAL 2、TOC_ONLY 2、NONE 2。
- 来源映射：PRIMARY_TEXT 15、ADJACENT_TEXT 3、SECTION_TOC_ONLY 1、NO_DIRECT_TEXT 4。
- 2027 条目：EXACT 9、PARTIAL 1、NO_CANDIDATE 0。
- 候选→条目：EXACT 18、PARTIAL 1、OUT_OF_SCOPE 0。
- 真题：DIRECT 3、NO_CANDIDATE 1、官方答案 0。
- taxonomy：ATOM_EXACT 17、ATOM_PARTIAL 2、ATOM_MISSING 0。
- 缺口：HIGH 4、MEDIUM 3、LOW 4。

## 不做什么

- 不写知识正文、公式推导、例题、题库、动画脚本、视频脚本、字幕、知识图谱或评测题。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”；不把 OpenDSA 节号伪造为印刷页码。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`。

## 已知最大风险

1. 2027 正式大纲原件未取得。
2. 严蔚敏《数据结构》第 2 版第 7 章图目录/正文未取得；十字链表、邻接多重表、AOE/关键路径无中文教材口径。
3. 十字链表/邻接多重表、AOE/关键路径只有范围或考试证据，没有直接正文。
4. “图算法复杂度”在 2027 无独立条目，03A 019 只能 PARTIAL。
5. 2019 Q6 表达式 DAG 无候选，保留 NO_CANDIDATE。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
