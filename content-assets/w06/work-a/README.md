# W06-A：DS06 查找资料研究与标准化

- 批次：W06
- 生产者：Doubao-Work-A
- 分支：`content/w06-a-ds06-research`
- 基准提交：`145547805d07152278b9d1fb42c02dfacfb2a893`（W05-A 远端 HEAD）
- 状态：**DRAFT / NOT_REVIEWED / NOT_IMPORTABLE**

## 范围

接续 W01-A（OS01–OS03）、W02-A（OS04–OS06）、W03-A（DS01–DS03）、W04-A（DS04）、W05-A（DS05），本批生产 DS06 查找：

| 章节 | 标题 | 03A 候选点 | 2027 叶子条目 |
|---|---|---:|---:|
| DS06 | 查找 | 21 | 11 |
| 合计 | — | **21** | **11** |

2027 六（一）至六（九）展开 11 个叶子条目；21 个候选全部映射，`EXACT` 21。大纲映射 22 条关联，因为 `K-DS06-005` 同时挂 B01 与 A01。

## 交付物

- 来源与权利：`source-registry.csv`（22）、`rights-register.csv`（22）、`source-verification.jsonl`（22）
- 大纲与知识点：`syllabus-item-map.csv`（11）、`knowledge-catalog.csv`（21）
- 来源映射：`ds06-source-map.csv`（29 行）
- 真题：`exam-source-register.csv`（3）、`exam-question-mapping.csv`（9，全部 DIRECT）、`exam-coverage.csv`（21）
- 交叉与术语：`taxonomy-crosswalk.csv`（21）、`terminology.csv`（30）、`formula-source-clues.csv`（4）
- 说明与台账：`SCOPE-DECISION.md`、`syllabus-diff-ds06.md`、`ds06-research-outline.md`、`catalog-issues.md`、`missing-evidence.csv`（12）、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md`、`QUALITY-REPORT.md`
- 完整性：`coverage-report.json`、`manifest.json`、`SHA256SUMS.txt`、`tools/validate_w06.py`

## 关键统计

- 来源深度：PRIMARY 16、PARTIAL 2、TOC_ONLY 3、NONE 0。
- 来源映射：PRIMARY_TEXT 23、ADJACENT_TEXT 2、SECTION_TOC_ONLY 0、NO_DIRECT_TEXT 4。
- 2027 条目：EXACT 11、PARTIAL 0、NO_CANDIDATE 0。
- 候选→条目：EXACT 21、PARTIAL 0、OUT_OF_SCOPE 0。
- 真题：DIRECT 9、NO_CANDIDATE 0、官方答案 0。
- taxonomy：ATOM_EXACT 13、ATOM_PARTIAL 8、ATOM_MISSING 0。
- 缺口：HIGH 3、MEDIUM 4、LOW 5。

## 不做什么

- 不写知识正文、算法步骤、公式推导、例题、题库、动画脚本、视频脚本、字幕或评测题。
- 不修改 `main`，不覆盖其他 Work 资产，不删除历史成果。
- 不把 2027 转载件写成“官方确认”；不把扫描真题写成“官方原卷/官方答案”；不把 OpenDSA 节号伪造为印刷页码。
- 所有资产保持 `DRAFT / NOT_REVIEWED / NOT_IMPORTABLE`。

## 已知最大风险

1. 2027 正式大纲原件未取得。
2. 严蔚敏《数据结构》第 2 版第 7 章查找未取得；B 树阶/关键字数、红黑树、next/nextval 无中文教材口径。
3. 红黑树无直接正文；分块查找无直接正文。
4. AVL 平衡因子/LL-RR-LR-RL 命名、KMP next/nextval 口径需 Work B 补。
5. 2025 Q8 的 4 阶 B 树计数无公式旁证。

详见 `missing-evidence.csv` 与 `catalog-issues.md`。
