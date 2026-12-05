# W04-A 批次记录

- 批次编号：W04
- 生产者：Doubao-Work-A
- 基准提交：`f3d846465ddf8cdc247167a3a21eac6a621c08a9`
- 分支：`content/w04-a-ds04-research`
- 批次状态：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 交付文件

本批共 26 个文件（25 个顶层文件 + `tools/validate_w04.py`；`manifest.json` 的 `file_count` 为 24，不含 manifest 与 SHA 自身）。

| 类别 | 文件 | 实际数量 |
|---|---|---:|
| 说明 | `README.md`、`SCOPE-DECISION.md`、`BATCH-RECORD.md`、`syllabus-diff-ds04.md`、`ds04-research-outline.md`、`catalog-issues.md`、`QUALITY-REPORT.md` | 7 |
| 来源/权利 | `source-registry.csv`、`rights-register.csv`、`source-verification.jsonl` | 3 |
| 大纲/知识 | `syllabus-item-map.csv`、`knowledge-catalog.csv` | 2 |
| 分章来源映射 | `ds04-source-map.csv` | 1 |
| 真题 | `exam-source-register.csv`、`exam-question-mapping.csv`、`exam-coverage.csv` | 3 |
| 交叉/术语/公式 | `taxonomy-crosswalk.csv`、`terminology.csv`、`formula-source-clues.csv` | 3 |
| 缺口/交接 | `missing-evidence.csv`、`HANDOFF-TO-WORK-B.md`、`HANDOFF-TO-WORK-C.md` | 3 |
| 完整性 | `coverage-report.json`、`manifest.json`、`SHA256SUMS.txt` | 3 |
| 工具 | `tools/validate_w04.py` | 1 |
| 合计 | — | 26 |

## 实际数量

- 知识点 26：DS04 26。
- 2027 叶子条目 11；`EXACT` 10、`NO_CANDIDATE` 1（堆）。
- 来源 16；来源验证 16；来源映射 29 行。
- 真题来源 3；真题映射 7（DIRECT 6、NO_CANDIDATE 1）；真题覆盖 26 行。
- 术语 30；公式线索 3；taxonomy 26 行；缺口 13 行。
- 五态来源：EXCERPT_VERIFIED 12、BIBLIO_VERIFIED 4、LOCATED 0、RIGHTS_CLEARED 0。

## 已完成任务

- 确定 W04 范围：DS04 树与二叉树，26 个候选点、11 个 2027 叶子条目。
- 逐条读取 2027 四（一）至四（四）3，并建立候选→条目映射。
- 读取 2013 三、树与二叉树，完成应用条目差异对比（BST/AVL → 并查集/堆）。
- 登记 2027 转载件“并查集机器应用”错字，不静默改写。
- 建立 16 个来源记录，含 ODS、OpenDSA 7 个模块、三卷真题、真题目录页、2027/2013 大纲与书目页。
- 链式读取 OpenDSA §11.4/11.5/11.6/11.16/11.18/17.1/17.2 正文，补足全二叉树、遍历、完全二叉树数组实现、Huffman、并查集。
- 目检 2025 Q3–Q5、2024 Q3/Q9、2019 Q2–Q3，登记 7 道真题。
- 生成全部 CSV/JSONL/Markdown/JSON 与 validator。

## 未完成任务

- Work B 正文、公式、例题、术语定稿未完成；本批只给来源、范围、目录、映射。
- Work C 动画/实验/视频/题库未开始；本批不生产。
- 堆的正式知识 ID 未批准；2024 Q9 只能 NO_CANDIDATE。
- 线索二叉树、遍历重建、树/森林转换、二叉树性质的直接文本未取得。
- 严蔚敏第 6 章目录/正文未取得。

## 待审核事项

1. `K-DS04-001..003` 的中文术语/性质与 ODS 英文口径对齐。
2. 线索二叉树（014/015）、遍历重建（013）、树森林转换（019）是否由 Work B 补写。
3. 2027 “堆及其应用”是否新建候选/正式 ID；2024 Q9 如何映射。
4. 2025 Q3–Q5、2024 Q3/Q9、2019 Q2–Q3 的题面转录与答案（官方答案未取得）。
5. 16 个来源的权利状态：尤其 OpenDSA 模块的许可条款与转载件版权。
6. taxonomy 5 个提议原子（遍历重建、WPL、堆、按秩合并、路径压缩）是否批准。

## 依赖缺口

| 依赖 | 状态 | 影响 |
|---|---|---|
| Work B DS04 正文 | PENDING | 定义、公式、例题无法对齐 |
| 2027 正式大纲原件 | 未取得 | 范围只能标据转载件 |
| 严蔚敏第 6 章 | 未取得 | 中文教材定义/页码不足 |
| 堆候选/正式 ID | 未批准 | 2024 Q9 不能正式映射 |
| OpenDSA 许可条款 | 未核实 | 只能短引，不能批量复制 |
| 官方真题答案 | 未取得 | 全部 NOT_OFFICIAL_VERIFIED |

## GitHub 提交 SHA

- 内容提交：`eeec7a22b18ebe540142ce8696cefff40b9e9091`
- 记录提交：`fdc4ff40be52b5eee1774664a900d97d4725283b`

## 下一批任务

**W05**：DS05 图（19 个 03A 候选点；2027 五（一）至五（四））。启动前读取 Work B/C 最新提交与交接资料，并复用本批 2027/2013 大纲来源。
