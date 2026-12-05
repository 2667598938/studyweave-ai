# W03b · OS04 009–016 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W03b（页表、多级页表、快表、分段、段页式、请求分页、缺页处理、最佳页面置换）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w03b-c-os04a-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`44fcc41f701a3b0a195280efd63e5641346814f0`，`content-assets/w02/work-a/os04-source-map.csv` / `os04-06-research-outline.md`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W03b |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `44fcc41f701a3b0a195280efd63e5641346814f0` |
| 交付目录 | `content-assets/w03/work-c/OS04b/` |
| 知识点 | `K-OS04-009..016`（8 个） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核/数值复算；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库 |
| 依赖缺口 | Work B OS04 正文/公式未推送；段页式教材正文 PARTIAL；题库未独立复算 |
| 下一批 | W03c（OS04 017–023） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS04-009 | 页表 | PTE 字段、PTBR、每进程页表、页表访存 |
| K-OS04-010 | 多级页表 | 10/10/12 切位、目录+二级表、省常驻空间 |
| K-OS04-011 | 快表 | TLB 命中/未命中、EAT、ASID |
| K-OS04-012 | 分段 | 段号+偏移、base/limit、共享/保护、外部碎片 |
| K-OS04-013 | 段页式 | 段表→页表、段内页离散、内部碎片 |
| K-OS04-014 | 请求分页 | 存在位、按需装入、EAT 含缺页率 |
| K-OS04-015 | 缺页处理 | 陷入→找框→写回→换入→更新→重执 |
| K-OS04-016 | 最佳页面置换 | 未来最远、7 次 vs FIFO 9 次、理论下界 |

**OS04 闭合说明**：W03a 做 001–008，W03b 做 009–016，W03c 做 017–023；三包合并后才是完整 OS04，单包不能冒充全章。

## 3 目录

```
OS04b/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 80 行台账、16 项缺口、8 条来源消费
├── animations/          # 8 分镜 + 8 时间轴
├── experiments/         # 8 指导书 + 32 用例 + 42 验证要求
├── videos/              # 8 脚本 + 8 SRT + 8 VTT
├── questions/           # 32 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 10 节点（8 本包 + 2 外部）/ 53 边 / 7 待解析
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
| 实验 | 8 指导书 / 32 用例 / 42 验证要求 |
| 视频 | 8 脚本 / 16 字幕 |
| 题库 | 32 题 / 32 答案 / 32 rubric / 32 提示 |
| 测评 | 8×4 + 8 行 blueprint |
| 图谱 | 10 节点（8 本包 + 2 外部）/ 53 边 / 7 待解析 |
| AI 教学 | 8 组提示 / 16 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`；不是旧题修订。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；42 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴，不是实测。
- 图谱：8 个本包节点 `DESIGN_PREDRAFT`；2 个外部节点只作前置引用；7 条 pending 指向 W03c。
- 导入：`NOT_IMPORTABLE`。

## 6 主要缺口

1. Work B OS04 正文/公式未推送，block_id 全空。
2. 段页式在教材 4.5 只有目录/相邻正文，只能标 PARTIAL。
3. 2027 大纲为转载件；汤小丹正文未取得。
4. 公式为 `DERIVED_PENDING`，不能标“教材原文”。
5. 媒体/实验/视频未实现，题库未专家审核。
6. 7 条关系待 W03c 回填（016→017 等）。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w03b.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
