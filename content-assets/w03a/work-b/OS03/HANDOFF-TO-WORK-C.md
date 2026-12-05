# HANDOFF-TO-WORK-C · W03a（K-OS03-001…005）

状态：`DRAFT`｜Work B 只提交需求，不生产动画/实验/视频/题库｜Work C 资产未确认、未验收。

## 一、交接范围

本批只覆盖 OS03 前五个知识点：临界资源与临界区、互斥四原则、软件实现方法、硬件实现方法、互斥锁。共 20 条媒体需求（每点 4 类：AN/EX/VD/QB），登记在 `media/teaching-requirements.csv`。

Work B 不做：动画分镜、实验代码、视频脚本、题目编写、知识图谱、教学评测。以下仅为“必须讲对什么/不能画错什么”的约束。

## 二、媒体需求清单

| 需求 ID | 知识点 | 类型 | 资产代码 | 核心焦点 |
| --- | --- | --- | --- | --- |
| MR-OS03-001-A | K-OS03-001 | ANIMATION | AN-OS03-001 | 临界区与丢失更新 |
| MR-OS03-001-E | K-OS03-001 | EXPERIMENT | EX-OS03-001 | 有锁/无锁交错实验 |
| MR-OS03-001-V | K-OS03-001 | VIDEO | VD-OS03-001 | 临界区判定讲解 |
| MR-OS03-001-Q | K-OS03-001 | QUESTION_BANK | QB-OS03-001 | 判定/分析题 |
| MR-OS03-002-A | K-OS03-002 | ANIMATION | AN-OS03-002 | 四原则逐条判定 |
| MR-OS03-002-E | K-OS03-002 | EXPERIMENT | EX-OS03-002 | 协议检查器 |
| MR-OS03-002-V | K-OS03-002 | VIDEO | VD-OS03-002 | 四原则与三准则 |
| MR-OS03-002-Q | K-OS03-002 | QUESTION_BANK | QB-OS03-002 | 判据应用题 |
| MR-OS03-003-A | K-OS03-003 | ANIMATION | AN-OS03-003 | 软件协议交错枚举 |
| MR-OS03-003-E | K-OS03-003 | EXPERIMENT | EX-OS03-003 | Peterson 状态机 |
| MR-OS03-003-V | K-OS03-003 | VIDEO | VD-OS03-003 | 双标志失败窗口 |
| MR-OS03-003-Q | K-OS03-003 | QUESTION_BANK | QB-OS03-003 | 代码/证明题 |
| MR-OS03-004-A | K-OS03-004 | ANIMATION | AN-OS03-004 | 关中断/TAS/Swap |
| MR-OS03-004-E | K-OS03-004 | EXPERIMENT | EX-OS03-004 | 单核/双核对比 |
| MR-OS03-004-V | K-OS03-004 | VIDEO | VD-OS03-004 | 原子原语语义 |
| MR-OS03-004-Q | K-OS03-004 | QUESTION_BANK | QB-OS03-004 | 语义/边界题 |
| MR-OS03-005-A | K-OS03-005 | ANIMATION | AN-OS03-005 | 锁类型与选型 |
| MR-OS03-005-E | K-OS03-005 | EXPERIMENT | EX-OS03-005 | 锁竞争模拟器 |
| MR-OS03-005-V | K-OS03-005 | VIDEO | VD-OS03-005 | 死锁与优先级反转 |
| MR-OS03-005-Q | K-OS03-005 | QUESTION_BANK | QB-OS03-005 | 选型/分析题 |

## 三、逐点验收约束

### K-OS03-001

- 必须展示至少一种丢失更新交错；有锁时必须显示 CS 内至多一个。
- 不得把纯读画成冲突；不得把临界区画成资源本身。
- 实验需可切换“有锁/无锁”，并显示最终计数器值。

### K-OS03-002

- 四原则逐项亮灯，每项给一个反例轨迹。
- “空闲让进”必须带“无等待者”条件；“忙则等待”只判互斥。
- 不得把有限等待等同 FCFS；不得把四原则画成算法步骤。

### K-OS03-003

- 必须覆盖“同时举手”与“连续两次请求”。
- 双标志先检查/后检查都要展示失败窗口。
- 不得暗示软件方法在弱内存多核下无需屏障；不得把 Peterson 推广到 n 进程。

### K-OS03-004

- TAS 必须显示返回旧值；Swap 旧值 0 才算成功。
- 关中断保护范围仅本核；双核模式必须能看见另一核继续执行。
- 不得把关中断画成全局锁；不得把 TAS 画成保证公平。

### K-OS03-005

- 自旋消耗 CPU 与等待时长相关；阻塞含两次切换；ticket lock 按票号 FIFO。
- 不得把自旋锁画成总是更快；不得把优先级继承画成默认行为。

## 四、ID 与状态

- 正文使用 `AN/EX/VD/QB-OS03-001…005` 命名；Work C 若已有不同编号，以 Work C 设计为准并回写映射。
- 本包 `work_c_ref` 统一写“设计稿，状态未确认/未验收”，不宣称已存在。
- 截至 W03a，Work C 的 OS03 资产 `已验收 0 条`。

## 五、交付给谁

- 需求方：Work B（本包）。
- 生产方：Work C。
- 验收方：项目所有者 + 最终集中审计；Work B 不自任验收。
- 回填要求：Work C 产出后，将实际资产 ID、版本、验收状态回填到 `media/teaching-requirements.csv` 的 `work_c_ref` 与 `status`，并保留本文件的历史版本。
