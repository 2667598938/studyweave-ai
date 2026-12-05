# HANDOFF · W13c / DS07 013–017

## 1 输入

- `inventory/`：5 点台账、10 缺口、来源消耗。
- `animations/storyboards/` + `timelines/`：5 套。
- `experiments/guides/` + `reference-cases.json` + `validation-requirements.csv`。
- `videos/scripts/` + `subtitles/`。
- `questions/` + `assessment/`。
- `graph/` + `ai-teaching/`。

## 2 实现顺序

1. 冻结 `props.layers/state/interaction`。
2. 先实现图/矩阵/链表共用渲染内核，再挂 5 个组件。
3. 先接参考用例，再接 UI。
4. 题目/测评按曝光规则锁定提示。

## 3 关键不变量

- 比较排序下界 Ω(n log n)；快排最坏 n²，归并/堆 nlogn。
- 外部排序：初始 run + 多趟归并，I/O 主导。
- k 路归并：k 段首选最小，选择树 O(nlogk)。
- 败者树：记败者，路径重赛 O(logk)。
- 置换选择：段长可 >m，平均 2m。

## 4 验收

- 5/5 分镜时间轴逐拍一致。
- 5/5 实验参考用例误差内。
- 20 题 rubric 总分=10。
- 5 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10–W12/W13a 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
