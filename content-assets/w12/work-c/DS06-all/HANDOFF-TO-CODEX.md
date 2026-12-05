# HANDOFF · W12d / DS06 全章索引

## 1 读什么

1. `chapter-index.csv` 定位 21 点所在包与提交。
2. `pack-coverage.csv` 核对三包数量。
3. `inventory/chapter-coverage.csv` 看每点资产类型。
4. `graph/chapter-nodes.csv` + `chapter-edges.csv` 看顺序先修。

## 2 实现顺序

1. 先按 W12a→W12b→W12c 实现共用图/矩阵/链表渲染内核。
2. 再做邻接结构、BFS/DFS、MST、最短路、拓扑/AOE 组件。
3. 最后接章节级导航与跨包链接。

## 3 验收

- 21 点全部能定位到具体包/分支/提交。
- 三包格式校验分别 21/21、21/21、21/21。
- 84 题 rubric 总分=10。
- 所有状态保持未审核/不可导入。

## 4 不要做

不改 main；不复制/覆盖三包资产；不把索引标成已验收；不伪造 Work B 正文。
