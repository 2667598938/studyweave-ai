# HANDOFF · W14c / OS01 全章索引

## 1 读什么

1. `chapter-index.csv` 定位 10 点所在包与提交。
2. `pack-coverage.csv` 核对两包数量。
3. `inventory/chapter-coverage.csv` 看每点资产类型。
4. `graph/chapter-nodes.csv` + `chapter-edges.csv` 看 10 节点/9 边。

## 2 实现顺序

1. 先做 OS01 共用的系统层次图、时间轴与 trap 门禁组件。
2. 再做五类功能、三类系统、双态、中断、系统调用组件。
3. 最后接内核结构、引导、虚拟机、链接装入、进程映像与章节导航。

## 3 验收

- 10 点全部能定位到具体包/分支/提交。
- 两包格式校验均 19/19。
- 40 题 rubric 总分=10。
- 所有状态保持未审核/不可导入。

## 4 不要做

不改 main；不复制/覆盖两包资产；不把索引标成已验收；不伪造 Work B 正文。
