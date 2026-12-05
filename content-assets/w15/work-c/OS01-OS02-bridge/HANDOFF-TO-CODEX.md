# HANDOFF · W15 / OS01→OS02 跨章索引

## 1 读什么

1. `chapter-index.csv` 定位 OS01 10 点与 OS02 15 点。
2. `cross-chapter-links.csv` 看 17 条跨章边。
3. `graph/` 看 25 节点/17 边。
4. `pack-coverage.csv` 核对两包状态。

## 2 实现顺序

1. 先按 OS01 的五类功能/双态/中断/系统调用做入口组件。
2. 再接 OS02 的 PCB、状态转换、创建终止、通信、线程、上下文切换。
3. 最后接调度算法与指标组件。

## 3 验收

- 25 点均可定位；17 条链接两端可解析。
- OS01 保持 NOT_REVIEWED；OS02 保持 NOT_SUBJECT_ACCEPTED。
- 不把跨章索引当作已接入运行时。

## 4 不要做

不复制资产；不改 main；不伪造 OS02 验收。
