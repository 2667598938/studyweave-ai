# HANDOFF · W11c / DS05 014–019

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

- Dijkstra：非负权、选最小 dist、松弛出边。
- Floyd：k 最外层，D[i][j]=min(D[i][j],D[i][k]+D[k][j])。
- 拓扑：入度 0 队列；输出数<V 判环。
- AOE：ve 正推 max、vl 逆推 min；关键活动 slack=0。
- 复杂度按存储选：矩阵 O(V^2)，表 O(V+E)。

## 4 验收

- 6/6 分镜时间轴逐拍一致。
- 6/6 实验参考用例误差内。
- 24 题 rubric 总分=10。
- 6 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10/W11a/W11b 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
