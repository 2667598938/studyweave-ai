# HANDOFF-TO-WORK-B · W04 / DS04

**From**：Doubao-Work-A
**To**：Work B（知识正文/公式/例题/术语/检索分片）
**Branch**：`content/w04-a-ds04-research`
**状态**：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 1. 本批可用资产

- `knowledge-catalog.csv`：26 个 K-DS04 点、条目映射、来源状态。
- `ds04-source-map.csv`：29 行来源定位，含 ODS 页码与 OpenDSA 节号。
- `exam-question-mapping.csv`：7 道真题（6 DIRECT + 1 NO_CANDIDATE）。
- `terminology.csv`：30 条术语候选。
- `formula-source-clues.csv`：3 条公式线索。
- `syllabus-diff-ds04.md`：2013→2027 应用条目变化。

## 2. Work B 必须补的正文缺口

| 点 | 缺口 | 建议 |
|---|---|---|
| K-DS04-001/002 | 中文“结点的度/树的度/层次”定义 | 以严蔚敏第 6 章或权威教材补；不要只译 ODS |
| K-DS04-003 | n0=n2+1、第 i 层至多 2^2 等性质 | 逐条给条件与证明；不得把 ODS n+1 外部结点定理冒充 |
| K-DS04-013 | 前序+中序/后序+中序唯一重建 | 补唯一性条件、反例、构造步骤 |
| K-DS04-014/015 | 线索二叉树定义、线索化、前驱/后继 | 补结点结构、标志域、构造算法 |
| K-DS04-019 | 树/森林→二叉树转换 | 补“左孩子右兄弟”规则与图示 |
| K-DS04-022 | WPL 公式与 Huffman 最优性 | 用 OpenDSA §11.18 定义，补中文教材口径 |
| K-DS04-025/026 | 按秩/加权合并、路径压缩 | 说明“秩”和“weighted union”的对应；补复杂度 |
| 堆 | 无正式候选 | 等 `PROPOSED-DS-HEAP` 批准后再写，勿硬塞进 Huffman/并查集 |

## 3. 不要做什么

- 不要把 ODS/OpenDSA 的英文定义直接当作中文教材原文。
- 不要给 2024 Q9 硬编一个 K-DS04 主引用；它目前是 NO_CANDIDATE。
- 不要引用未取得的严蔚敏第 6 章页码。
- 不要把 2013 的 BST/AVL 写进 DS04；它们属于 DS06。

## 4. 回读入口

- 来源：`source-registry.csv`、`source-verification.jsonl`
- 映射：`ds04-source-map.csv`
- 真题：`exam-question-mapping.csv`、`exam-coverage.csv`
- 缺口：`missing-evidence.csv`、`catalog-issues.md`
