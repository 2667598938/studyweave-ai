# AN-OS02-002 试点分镜 · 五态进程状态转换

**用途**：K-OS02-002 教学动画试点。**状态**：`PILOT_SPEC_ONLY / NOT_IMPLEMENTED / NOT_REVIEWED`

## 1 视觉系统

- 画布 1920×1080，60 fps，目标时长 90 s。
- 五态节点：NEW 灰、READY 蓝、RUNNING 绿、BLOCKED 橙、TERMINATED 深灰。
- 当前进程 PCB 卡片沿边移动；边高亮仅表示一次合法迁移。

## 2 分镜

| 镜头 | 时间 | 画面 | 解说 | 验收 |
|---|---|---|---|---|
| S1 | 0–8 s | 五个空态节点排成环形，PCB 卡片出现在 NEW | 进程从创建开始 | 五态可读 |
| S2 | 8–20 s | NEW→READY，PCB 进入就绪队列 | 创建后进入就绪 | 只高亮一条边 |
| S3 | 20–34 s | READY→RUNNING，CPU 槽位亮起 | 调度器选中才运行 | CPU 槽与状态同步 |
| S4 | 34–48 s | RUNNING→BLOCKED，磁盘等待队列出现 | 请求 I/O 后阻塞 | 阻塞不是终止 |
| S5 | 48–62 s | BLOCKED→READY，中断唤醒后回就绪队列 | 唤醒只回就绪 | 不直接进 RUNNING |
| S6 | 62–76 s | RUNNING→READY，时间片到期回队尾 | 时间片到期被抢占 | 与 S5 区分 |
| S7 | 76–86 s | RUNNING→TERMINATED，资源回收 | exit 终止 | PCB 留给父进程 |
| S8 | 86–90 s | 显示六条合法迁移清单，标出两条常见非法边 | 迁移集合收束 | 非法边红色闪烁 |

## 3 交互

- 点击任意边，弹出“合法/非法”判定与原因。
- 拖动 PCB 到非法目标，边变红并回弹。
- 速度 0.5×/1×/2×；可单步。

## 4 验收

- 六条合法迁移与 `reference/state_machine.py` 的 `LEGAL_TRANSITIONS` 一致。
- READY→TERMINATED、BLOCKED→RUNNING 必须判非法。
- 无“阻塞直接运行”的误导画面。
