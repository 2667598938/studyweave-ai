# W04-A：DS04 树与二叉树资料研究与标准化

- 批次：W04
- 生产者：Doubao-Work-A
- 分支：`content/w04-a-ds04-research`
- 基准提交：`f3d846465ddf8cdc247167a3a21eac6a621c08a9`（W03-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

本批按 03A 章节顺序，接续 W01-A（OS01–OS03）、W02-A（OS04–OS06）、W03-A（DS01–DS03），生产 DS04 树与二叉树：

| 章节 | 标题 | 03A 候选点 | 2027 叶子条目 |
|---|---|---:|---:|
| DS04 | 树与二叉树 | 26 | 11 |
| 合计 | — | **26** | **11** |

2027 四（一）至四（四）共 11 个叶子条目。03A 的 26 个候选均可映射到其中 10 个条目（`EXACT` 26）；但 2027 四（四）3“堆及其应用”在 03A 无候选，单列为 `NO_CANDIDATE`，不强行绑定。

## 交付物

- 来源与权利：`source-registry.csv`（16）、`rights-register.csv`（16）、`source-verification.jsonl`（16）
- 大纲与知识点：`syllabus-item-map.csv`（11）、`knowledge-catalog.csv`（26）
- 分章来源映射：`ds04-source-map.csv`（29 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（7）、`exam-coverage.csv`（26）
- 交叉与术语：`taxonomy-crosswalk.csv`（26）、`terminology.csv`（30）、`formula-source-clues.csv`（3）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-ds04.md`、`ds04-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（13）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w04.py`

## 关键统计

- 来源深度：PRIMARY 18、PARTIAL 3、TOC_ONLY 1、NONE 4。
- 来源映射层级：PRIMARY_TEXT 18、ADJACENT_TEXT 3、SECTION_TOC_ONLY 4、NO_DIRECT_TEXT 4。
- 2027 条目映射：EXACT 10、NO_CANDIDATE 1。
- 候选→条目：EXACT 26、PARTIAL 0、OUT_OF_SCOPE 0。
- 真题：DIRECT 6、NO_CANDIDATE 1、官方答案 0。
- taxonomy：ATOM_EXACT 21、ATOM_PARTIAL 3、ATOM_MISSING 2。
- 缺口：HIGH 4、MEDIUM 6、LOW 3。

## 不做什么

- 不写知识正文、公式推导、例题、题库、动画脚本、视频脚本、字幕、知识图谱或评测题；这些属于 Work B / Work C。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”；不把 OpenDSA 模块节号伪造为印刷页码。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`，等待 55 批完成后的统一审计。

## 已知最大风险

1. 2027 正式大纲原件未取得；只有第三方转载件与正式书目页。
2. 严蔚敏《数据结构》第 2 版第 6 章目录/正文未取得；树、线索、森林、Huffman 的中文教材定义无法逐条核对。
3. 线索二叉树、遍历序列重建、树/森林转换、二叉树性质只取得部分或无直接文本。
4. 2027 四（四）3“堆及其应用”在 03A 无候选；2024 Q9 堆题不能映射。
5. taxonomy 缺“遍历序列重建”“WPL”“堆”“按秩合并”“路径压缩”原子，只提议未建正式 ID。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
