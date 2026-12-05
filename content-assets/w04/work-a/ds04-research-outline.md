# DS04 树与二叉树资料研究提纲

## 0. 范围与结论

- 2027 条目 11 个；03A 候选 26 个；`EXACT` 26。
- 2027 四（四）3“堆及其应用”无候选。
- 树应用条目从 2013 的 BST/AVL/Huffman 改为 Huffman/并查集/堆。

## 1. 树的基本概念（DS04-T01，2 点）

- `K-DS04-001 树的术语`：ODS §6.1 p.99–100 的 parent/child/ancestor/descendant/subtree/height/leaf；中文 degree/层次需教材补。
- `K-DS04-002 树的度与结点关系`：OpenDSA §17.1 out degree；结点数、边数、度关系无直接公式。
- 缺口：中文教材第 6 章未取得（GAP-002）。

## 2. 二叉树（DS04-B01..B04，17 点）

- 定义/特征：`K-DS04-003..005`。OpenDSA §11.4 full binary tree theorem；§11.16 complete binary tree；ODS §6.1 p.99 external nodes n+1。n0=n2+1 等未逐条取得。
- 存储：`K-DS04-006..007`。§11.16 数组实现完全二叉树；ODS §6.1 p.100 left/right 指针。
- 遍历：`K-DS04-008..013`。§11.5 前/中/后/层序；§11.6 递归实现；非递归、序列重建无直接文本。
- 线索：`K-DS04-014..015`。2027 明确列“基本概念和构造”，但 OpenDSA/ODS 未覆盖，严蔚敏第 6 章未取得；只登记范围，不写算法。

## 3. 树、森林（DS04-F01..F03，5 点）

- 存储：`K-DS04-016..018`。OpenDSA §17.1 一般树、parent pointer、leftmostChild/rightSibling。
- 转换：`K-DS04-019`。2027 明确列森林与二叉树转换；无直接正文，不能写转换步骤。
- 遍历：`K-DS04-020`。OpenDSA §17.1.1.3 General Tree Traversals。

## 4. 树与二叉树的应用（DS04-A01..A03，4 点 + 1 无候选）

- Huffman：`K-DS04-021..023`。OpenDSA §11.18：Huffman tree 为 full binary tree，WPL 为叶权×深度，目标最小化总和。
- 并查集：`K-DS04-024..026`。OpenDSA §17.2：Union/Find、§17.2.1.3 Weighted Union、§17.2.1.4 Path Compression。
- 堆：2027 四（四）3；03A 无候选；2024 Q9 堆题不能映射；提议 `PROPOSED-DS-HEAP`，不建正式 ID。

## 5. 真题

- 2025 Q3 顺序存储，Q4 二叉树/森林叙述，Q5 Huffman 编码长度。
- 2024 Q3 中序遍历与孩子关系；Q9 大根堆删除（NO_CANDIDATE）。
- 2019 Q2 树→二叉树遍历对应，Q3 Huffman 结点数。
- 全部 `VISUAL_INSPECTED`、`NOT_OFFICIAL_VERIFIED`；不写答案。

## 6. 来源优先级

1. 2027 转载件（范围）+ 正式书目页（版本）。
2. 2013 官方存档（历史差异）。
3. ODS Edition 0.1（CC BY，英文教材，页码可核）。
4. OpenDSA 模块（开放课程，节号可核，无印刷页码）。
5. 三卷真题（扫描件，非官方原卷/答案）。
