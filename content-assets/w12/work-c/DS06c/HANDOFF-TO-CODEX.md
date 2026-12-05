# HANDOFF · W12c / DS06 015–021

## 1 输入

- `inventory/`：7 点台账、14 缺口、来源消耗。
- `animations/storyboards/` + `timelines/`：7 套。
- `experiments/guides/` + `reference-cases.json` + `validation-requirements.csv`。
- `videos/scripts/` + `subtitles/`。
- `questions/` + `assessment/`。
- `graph/` + `ai-teaching/`。

## 2 实现顺序

1. 冻结 `props.layers/state/interaction`。
2. 先实现图/矩阵/链表共用渲染内核，再挂 7 个组件。
3. 先接参考用例，再接 UI。
4. 题目/测评按曝光规则锁定提示。

## 3 关键不变量

- 散列：映射+冲突处理；开放定址表内探测，拉链挂链。
- 装填因子 α=N/M；开放定址 α<1，拉链可>1。
- 散列 ASL 成功/失败分开；线性探测失败≈1/(1−α)。
- KMP：π(q)=最长 proper 前缀=后缀；失配跳转不回主串。

## 4 验收

- 7/7 分镜时间轴逐拍一致。
- 7/7 实验参考用例误差内。
- 28 题 rubric 总分=10。
- 7 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10/W11/W12a/W12b 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
