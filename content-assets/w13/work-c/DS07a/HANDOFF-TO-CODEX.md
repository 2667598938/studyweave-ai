# HANDOFF · W13a / DS07 001–006

## 1 输入

- `inventory/`：6 点台账、12 缺口、来源消耗。
- `animations/storyboards/` + `timelines/`：6 套。
- `experiments/guides/` + `reference-cases.json` + `validation-requirements.csv`。
- `videos/scripts/` + `subtitles/`。
- `questions/` + `assessment/`。
- `graph/` + `ai-teaching/`。

## 2 实现顺序

1. 冻结 `props.layers/state/interaction`。
2. 先实现图/矩阵/链表共用渲染内核，再挂 6 个组件。
3. 先接参考用例，再接 UI。
4. 题目/测评按曝光规则锁定提示。

## 3 关键不变量

- 稳定性看相同 key 记录的原相对次序。
- 插入/冒泡稳定；选择/希尔/快排/堆排通常不稳定。
- 直接插入最好 Θ(n)、最坏 Θ(n²)；折半插入只省比较。
- 希尔最后 gap=1；快排平均 O(n log n)、最坏 O(n²)。

## 4 验收

- 6/6 分镜时间轴逐拍一致。
- 6/6 实验参考用例误差内。
- 24 题 rubric 总分=10。
- 6 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10–W12 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
