# W03c · OS04 017–023 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W03c（FIFO、LRU、Clock、Belady 异常、工作集、抖动、内存映射文件）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w03c-c-os04a-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`44fcc41f701a3b0a195280efd63e5641346814f0`，`content-assets/w02/work-a/os04-source-map.csv` / `os04-06-research-outline.md`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W03c |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `44fcc41f701a3b0a195280efd63e5641346814f0` |
| 交付目录 | `content-assets/w03/work-c/OS04c/` |
| 知识点 | `K-OS04-017..023`（7 个；OS04 收尾） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核/数值复算；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库 |
| 依赖缺口 | Work B OS04 正文/公式未推送；Clock TOC_ONLY；2025 Q27/Q30 为回忆版 |
| 下一批 | W04（待路线确认；不得凭空假定章节） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS04-017 | FIFO | 队列、换队首、3 框 9 次、Belady 风险 |
| K-OS04-018 | LRU | 最久未用、栈更新、3 框 10 次、栈算法 |
| K-OS04-019 | Clock | R 位、指针、二次机会、近似 LRU |
| K-OS04-020 | Belady 异常 | 3 框 9 vs 4 框 10、FIFO 异常、LRU/OPT 免疫 |
| K-OS04-021 | 工作集 | W(t,Δ)、滑动窗口、|W| 指导分框 |
| K-OS04-022 | 抖动 | 高缺页+低 CPU、Σ|W|>页框、降并发/PFF |
| K-OS04-023 | 内存映射文件 | mmap、page cache、SHARED/PRIVATE、按需缺页 |

**OS04 闭合说明**：W03a 做 001–008，W03b 做 009–016，W03c 做 017–023；三包合并后才是完整 OS04，单包不能冒充全章。

## 3 目录

```
OS04c/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 70 行台账、15 项缺口、7 条来源消费
├── animations/          # 7 分镜 + 7 时间轴
├── experiments/         # 7 指导书 + 28 用例 + 33 验证要求
├── videos/              # 7 脚本 + 7 SRT + 7 VTT
├── questions/           # 28 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 10 节点（7 本包 + 3 外部）/ 47 边 / 7 合并待办
├── ai-teaching/         # 7 组三级提示 + 14 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 7 × 10 类 = 70 行 |
| 缺口 | 15 项 |
| 动画 | 7 分镜 / 7 时间轴 |
| 实验 | 7 指导书 / 28 用例 / 33 验证要求 |
| 视频 | 7 脚本 / 14 字幕 |
| 题库 | 28 题 / 28 答案 / 28 rubric / 28 提示 |
| 测评 | 7×4 + 7 行 blueprint |
| 图谱 | 10 节点（7 本包 + 3 外部）/ 47 边 / 7 合并待办 |
| AI 教学 | 7 组提示 / 14 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`；不是旧题修订。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；33 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴，不是实测。
- 图谱：7 个本包节点 `DESIGN_PREDRAFT`；3 个外部节点只作前置引用；7 条合并待办。
- 导入：`NOT_IMPORTABLE`。

## 6 主要缺口

1. Work B OS04 正文/公式未推送，block_id 全空。
2. Clock 在教材中只有目录/相邻正文，只能标 TOC_ONLY。
3. 2027 大纲为转载件；汤小丹正文未取得；2025 Q27/Q30 为回忆版。
4. 公式为 `DERIVED_PENDING`，不能标“教材原文”。
5. 媒体/实验/视频未实现，题库未专家审核。
6. OS04 三包未合并；W03a/W03b 的 13 条 pending 需合并审计。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w03c.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
