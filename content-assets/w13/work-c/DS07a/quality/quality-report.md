# W13a · DS07 001–006 质量报告

**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 结论

本包完成 DS07 001–006 共 6 个知识点的预设计资产：6 动画、6 实验、24 参考用例、36 验证要求、6 视频、24 题、6 节点。**没有 Work B 正文/公式，没有运行/渲染/视频，没有专家审核**。

## 2 结构校验

20/20 通过（`quality/format-validation-w13a.json`）。校验只覆盖计数、引用、rubric 总分、时间轴、章节与字幕 cue，不覆盖学科正确性。

## 3 关键口径

- 稳定性=相同关键字记录相对次序不变，看记录标签不能只看键值。
- 直接插入：有序前缀+后移插入；最好 Θ(n)、平均/最坏 Θ(n²)、稳定。
- 折半插入只降比较到 O(n log n)，移动仍 O(n²)。
- 希尔按 gap 分组插入，最后 gap=1；通常不稳定。
- 冒泡相邻交换、最大值沉底；带标志最好 Θ(n)、稳定。
- 快排 pivot 划分，平均 O(n log n)、最坏 O(n²)、通常不稳定。

## 4 未完成

- Work B DS07 正文/公式/block_id。
- 动画/实验/视频运行时。
- 24 题专家审核与心理测量。
- 跨章关系解析。
- 导入契约。

## 5 不能声称

不能称“DS07 已验收/已渲染/已运行/可导入”。

## 6 外部开源调研

- 已核验 6 个 GitHub 仓库（OpenDSA、algorithm-visualizer、algo-visualizers、visual-sorting、SortingAlgorithmAnimations、AlgorithmVisualizer）。
- 仅参考交互/布局/步骤语义，未复制代码。
- MIT/ISC 复用需保留版权；OpenDSA `NOASSERTION` 仅作来源对照。
