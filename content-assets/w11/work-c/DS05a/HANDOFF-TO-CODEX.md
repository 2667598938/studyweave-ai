# HANDOFF · W11a / DS05 001–007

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

- 无向图 Σdeg=2E；有向图 Σout=Σin=E。
- 邻接矩阵 V^2；邻接表 O(V+E)；无向边结点 2E。
- 十字链表一弧一结点；hlink 同头，tlink 同尾。
- 强连通=双向可达；连通分量=极大连通子图。

## 4 验收

- 7/7 分镜时间轴逐拍一致。
- 7/7 实验参考用例误差内。
- 28 题 rubric 总分=10。
- 7 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10 之前资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
