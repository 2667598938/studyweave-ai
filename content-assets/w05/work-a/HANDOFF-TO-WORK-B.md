# HANDOFF-TO-WORK-B · W05 / DS05

**From**：Doubao-Work-A
**To**：Work B
**Branch**：`content/w05-a-ds05-research`
**状态**：DRAFT / NOT_REVIEWED / NOT_IMPORTABLE

## 可用资产

- `knowledge-catalog.csv`：19 个 K-DS05 点。
- `ds05-source-map.csv`：23 行定位，OpenDSA 节号 + 2027 条目。
- `exam-question-mapping.csv`：4 题（3 DIRECT + 1 NO_CANDIDATE）。
- `formula-source-clues.csv`：4 条公式线索。
- `terminology.csv`：26 条术语。

## Work B 必须补

| 点 | 缺口 | 建议 |
|---|---|---|
| K-DS05-007/008 | 十字链表/邻接多重表结构 | 补顶点/边表结点、指向关系；不要用邻接表替代 |
| K-DS05-011 | 一般生成树/生成森林定义 | 补“极小连通子图”条件；MCST 只是带权版本 |
| K-DS05-017/018 | AOE、ve/vl/e/l、关键路径 | 补事件/活动网络、最早/最迟时间、关键活动 |
| K-DS05-019 | 图算法复杂度 | 明确 2027 未单列；按综合应用处理 |
| 2019 Q6 | 表达式 DAG | 无正式候选，勿硬塞拓扑排序 |

## 不要做

- 不把 OpenDSA 节号当页码；不把英文定义直接当严蔚敏原文。
- 不把 2019 Q6 映射到拓扑排序或最短路径。
- 不把 2013 只有的邻接矩阵/邻接表范围当作 2027 全范围。
