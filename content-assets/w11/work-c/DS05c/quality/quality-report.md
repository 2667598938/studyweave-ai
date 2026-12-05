# W11c · DS05 014–019 质量报告

**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

本包完成 DS05 014–019 共 6 个知识点的预设计资产：6 动画、6 实验、24 参考用例、36 验证要求、6 视频、24 题、6 节点。**没有 Work B 正文/公式，没有运行/渲染/视频，没有专家审核**。

## 2 结构校验

20/20 通过（`quality/format-validation-w11c.json`）。校验只覆盖计数、引用、rubric 总分、时间轴、章节与字幕 cue，不覆盖学科正确性。

## 3 关键口径

- Dijkstra 每次选未确定 dist 最小点并松弛出边，边权必须非负。
- Floyd 以 k 为中间点做区间 DP，三重循环 O(V^3)，允许负权但禁负环。
- 拓扑排序用入度 0 队列；输出点数小于 V 即存在有向环。
- AOE 边=活动、点=事件；ve 正推取 max，vl 逆推取 min。
- 关键活动 slack=l-e=0；关键路径是 AOE 最长路径，长度=工期。
- 矩阵 O(V^2)、表 O(V+E)；Floyd O(V^3)、Kruskal O(E logE)。

## 4 未完成

- Work B DS05 正文/公式/block_id。
- 动画/实验/视频运行时。
- 24 题专家审核与心理测量。
- 跨章关系解析。
- 导入契约。

## 5 不能声称

不能称“DS05 已验收/已渲染/已运行/可导入”。
