# HANDOFF · W12b / DS06 008–014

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

- AVL：BF 取 −1/0/1；四类失衡用单/双旋恢复。
- 红黑树：根黑、NIL黑、红孩子黑、黑高一致；插入先红后修复。
- B 树：m 阶上限 m 孩子/m−1 关键字，插入分裂、删除借/合并。
- B+ 树：内部索引、数据叶、叶链范围查询。

## 4 验收

- 7/7 分镜时间轴逐拍一致。
- 7/7 实验参考用例误差内。
- 28 题 rubric 总分=10。
- 7 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10/W11/W12a 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
