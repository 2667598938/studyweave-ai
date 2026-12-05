# W05 · OS06 001–008 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W05（OS06 I/O 管理：控制方式、驱动、设备独立、缓冲、单/双/循环缓冲、SPOOLing、设备分配、磁盘缓存）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w05-c-os06-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`44fcc41f701a3b0a195280efd63e5641346814f0`，`content-assets/w02/work-a/os06-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W05 |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `44fcc41f701a3b0a195280efd63e5641346814f0` |
| 交付目录 | `content-assets/w05/work-c/OS06/` |
| 知识点 | `K-OS06-001..008`（8 个；OS06 全章） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库；缓冲/SPOOLing/设备分配 HIGH 缺口 |
| 依赖缺口 | Work B OS06 正文未推送；教材 6.5–6.7 多处仅有目录 |
| 下一批 | W06（后续章节，需按路线确认后执行） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS06-001 | I/O 控制方式 | 轮询/中断/DMA、CPU 介入、1KB/4B=256 次中断 |
| K-OS06-002 | 设备驱动 | 内核翻译层、字符/块/网络、ioctl、ISR |
| K-OS06-003 | 设备独立性 | 逻辑名→物理设备、无关层、统一接口边界 |
| K-OS06-004 | 缓冲 | 速度/粒度匹配、复制成本、缓冲≠缓存 |
| K-OS06-005 | 单/双/循环缓冲 | 时间轴、重叠条件、N=8→7、CLUE_ONLY 公式 |
| K-OS06-006 | SPOOLing | 输入井/输出井、守护进程、独占→虚拟共享 |
| K-OS06-007 | 设备分配 | 设备→控制器→通道、逐层分配/回收、死锁约束 |
| K-OS06-008 | 磁盘缓存 | 命中/未命中、写回/写穿、h=0.9→0.19ms |

**OS06 完整性**：本包覆盖 OS06 全章 8 个知识点，不再拆子批次；但未与 Work B 正文、Work A 全量来源合并审计，不能称“全章完成”。

## 3 目录

```
OS06/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 80 行台账、16 项缺口、8 条来源消费
├── animations/          # 8 分镜 + 8 时间轴
├── experiments/         # 8 指导书 + 32 用例 + 45 验证要求
├── videos/              # 8 脚本 + 8 SRT + 8 VTT
├── questions/           # 32 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 9 节点（8 本包 + 1 外部）/ 52 边 / 0 pending
├── ai-teaching/         # 8 组三级提示 + 16 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 8 × 10 类 = 80 行 |
| 缺口 | 16 项 |
| 动画 | 8 分镜 / 8 时间轴 |
| 实验 | 8 指导书 / 32 用例 / 45 验证要求 |
| 视频 | 8 脚本 / 16 字幕 |
| 题库 | 32 题 / 32 答案 / 32 rubric / 32 提示 |
| 测评 | 8×4 + 8 行 blueprint |
| 图谱 | 9 节点（8 本包 + 1 外部）/ 52 边 / 0 pending |
| AI 教学 | 8 组提示 / 16 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；45 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴。
- 图谱：8 个本包节点 `DESIGN_PREDRAFT`；外部 K-OS05-016 只作前置引用；0 pending。
- 导入：`NOT_IMPORTABLE`。
- 缓冲 004/005、SPOOLing 006、设备分配 007：教材正文缺口，只做概念/示意，不伪造数值。

## 6 主要缺口

1. Work B OS06 正文/公式未推送，block_id 全空。
2. 教材 6.5/6.6/6.7 只有目录级，SPOOLing/设备分配/三种缓冲为 HIGH 缺口。
3. 单/双缓冲公式为 `CLUE_ONLY`，平均访问/中断次数为 `DERIVED`。
4. 媒体/实验/视频未实现，题库未专家审核。
5. 设备分配表字段、SPOOLing 结构为教学示意，不是已验证实现。
6. 导入契约未冻结。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w05.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
