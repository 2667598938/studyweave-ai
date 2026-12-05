# HANDOFF · W10d / DS04 全章索引

## 1 读什么

1. `chapter-index.csv` 定位 26 点所在包与提交。
2. `pack-coverage.csv` 核对三包数量。
3. `inventory/chapter-coverage.csv` 看每点资产类型。
4. `graph/chapter-nodes.csv` + `chapter-edges.csv` 看顺序先修。

## 2 实现顺序

1. 先按 W10a→W10b→W10c 实现共用树/数组渲染内核。
2. 再做遍历、线索、表示法、哈夫曼、并查集组件。
3. 最后接章节级导航与跨包链接。

## 3 验收

- 26 点全部能定位到具体包/分支/提交。
- 三包格式校验分别 23/23、23/23、22/22。
- 104 题 rubric 总分=10。
- 所有状态保持未审核/不可导入。

## 4 不要做

不改 main；不复制/覆盖三包资产；不把索引标成已验收；不伪造 Work B 正文。
