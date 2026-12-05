# HANDOFF · W10b / DS04 010–018

## 1 输入

- `inventory/`：9 点台账、18 缺口、来源消耗。
- `animations/storyboards/` + `timelines/`：9 套。
- `experiments/guides/` + `reference-cases.json` + `validation-requirements.csv`。
- `videos/scripts/` + `subtitles/`。
- `questions/` + `assessment/`。
- `graph/` + `ai-teaching/`。

## 2 实现顺序

1. 冻结 `props.layers/state/interaction`。
2. 先实现树/数组共用渲染内核，再挂 9 个组件。
3. 先接参考用例，再接 UI。
4. 题目/测评按曝光规则锁定提示。

## 3 关键不变量

- 树 n 结点 → n−1 边；Σ度=n−1。
- 二叉树 n0=n2+1；满 h 层 2^h−1；完全 0 基 parent=⌊(i−1)/2⌋。
- 二叉链表空指针=n+1。
- 前序根最先；中序根在中间；BST 中序递增。

## 4 验收

- 9/9 分镜时间轴逐拍一致。
- 9/9 实验参考用例误差内。
- 36 题 rubric 总分=10。
- 9 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10 之前资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
