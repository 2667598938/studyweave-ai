# HANDOFF · W14a / OS01 001–005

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

- OS 五类功能；功能/服务/特征/目标四词分开。
- 批处理 U=1-p^n；分时 Rmax=nq+(n-1)c。
- 模式切换≠进程切换；特权指令用户态非法。
- fault 返回当前，trap 下一条。
- 系统调用 trap+syscall表；printf≠write。

## 4 验收

- 5/5 分镜时间轴逐拍一致。
- 5/5 实验参考用例误差内。
- 20 题 rubric 总分=10。
- 5 视频字幕实测回填后才算完成。

## 5 不要做

不改 main；不覆盖 W10–W13 资产；不把设计稿标 RENDERED/VERIFIED；不伪造 Work B 正文。
