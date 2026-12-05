# HANDOFF · W12a / DS06 001–007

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

- 顺序查找 O(n)；折半查找 O(log n) 且只用于有序顺序表。
- 判定树深度=比较次数；ASL=Σp_i c_i。
- 分块查找=索引表+块内顺序；块间有序、块内可无序。
- BST 左小右大；插入挂叶；删除双孩子用前驱/后继替换。

## 4 验收

- 7/7 分镜时间轴逐拍一致。
- 7/7 实验参考用例误差内。
- 28 题 rubric 总分=10。
- 7 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10/W11 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
