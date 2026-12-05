# W02a · OS03 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W02a（OS03 前 6 个知识点）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w02-c-os03-teaching-assets`
**基准**：`08449e5`（main）
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W02a |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `607414e`，`content-assets/w01/work-a/os03-research-outline.md` |
| 交付目录 | `content-assets/w02/work-c/OS03/` |
| 知识点 | `K-OS03-001..006`（6 / 17） |
| 已完成 | C01–C05 已生成；C06 已生成图谱/AI/导入 |
| 未完成 | 结构校验收尾、manifest/SHA、commit/push/回读 |
| 待审核 | 全部学科内容、媒体、实验、题库 |
| 依赖缺口 | Work B OS03 正文/公式未推送 |
| 下一批 | W02b：`K-OS03-007..012` |

## 2 范围

OS03 共 17 个候选知识点。W02a 只做前 6 个：

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS03-001 | 临界资源与临界区 | 临界资源、临界区、互斥 |
| K-OS03-002 | 互斥四原则 | 空闲让进、忙则等待、有限等待、让权等待 |
| K-OS03-003 | 软件互斥方法 | 单标志、双标志、Peterson、Lamport Bakery |
| K-OS03-004 | 硬件原子指令 | 关中断、TAS、CAS、自旋 |
| K-OS03-005 | 互斥锁 | 自旋锁、阻塞锁、开销权衡 |
| K-OS03-006 | 信号量与 PV | P/V、阻塞队列、互斥+同步 |

W02b 计划 `007..012`，W02c 计划 `013..017`。本包不冒充完整 OS03。

## 3 目录

```
OS03/
├── README.md
├── HANDOFF-TO-CODEX.md
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 60 行台账、15 项缺口、6 条来源消费
├── animations/          # 6 分镜 + 6 时间轴
├── experiments/         # 6 指导书 + 20 参考用例 + 30 验证要求
├── videos/              # 6 脚本 + 6 SRT + 6 VTT
├── questions/           # 24 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 9 节点 / 39 边 / 6 待解析
├── ai-teaching/         # 6 组三级提示 + 12 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 6 × 10 类 = 60 行 |
| 缺口 | 15 项 |
| 动画 | 6 分镜 / 6 时间轴 |
| 实验 | 6 指导书 / 20 用例 / 30 验证要求 |
| 视频 | 6 脚本 / 12 字幕 |
| 题库 | 24 题 / 24 答案 / 24 rubric / 24 提示 |
| 测评 | 6×4 + 6 行 blueprint |
| 图谱 | 9 节点 / 39 边 / 6 待解析 |
| AI 教学 | 6 组提示 / 12 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`；不是旧题修订。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；30 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴，不是实测。
- 图谱：6 个本包节点 `DESIGN_PREDRAFT`；3 个 OS02 节点 `EXTERNAL_REFERENCE`。
- 导入：`NOT_IMPORTABLE`。

## 6 主要缺口

1. Work B OS03 正文/公式未推送，所有 block_id 空。
2. 2027 大纲为转载件，非官方原件。
3. 汤小丹正文未取得，只有目录/节级定位。
4. 公式为 `DERIVED_PENDING`，不能标“教材原文”。
5. 媒体/实验/视频未实现，题库未专家审核。
6. 6 条跨章关系待 W02b/W02c 解析。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w02a.json` 覆盖 92 项：文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
