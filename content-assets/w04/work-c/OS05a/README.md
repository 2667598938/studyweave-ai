# W04a · OS05 001–008 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W04a（文件系统基础：逻辑结构、访问、目录、FCB/inode、链接、共享保护、分配）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w04a-c-os05a-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`44fcc41f701a3b0a195280efd63e5641346814f0`，`content-assets/w02/work-a/os05-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W04a |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `44fcc41f701a3b0a195280efd63e5641346814f0` |
| 交付目录 | `content-assets/w04/work-c/OS05a/` |
| 知识点 | `K-OS05-001..008`（8 个；OS05 前半） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库 |
| 依赖缺口 | Work B OS05 正文/公式未推送；6 点 TOC_ONLY；FCB/inode 未裁决 |
| 下一批 | W04b（OS05 009–016） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS05-001 | 文件逻辑结构 | 顺序/索引/索引顺序；记录偏移 |
| K-OS05-002 | 顺序、直接与索引访问 | 偏移→块号、跨块、lseek |
| K-OS05-003 | 目录结构 | 目录项、单级/两级/树形、路径解析 |
| K-OS05-004 | 文件控制块 FCB | 字段、FCB 表容量、打开文件表 |
| K-OS05-005 | 索引节点 inode | 直接/一级/二级/三级指针、最大文件 |
| K-OS05-006 | 硬链接与软链接 | nlink、删除语义、悬空链接 |
| K-OS05-007 | 文件共享与保护 | rwx/ACL、身份匹配、open 模式 |
| K-OS05-008 | 连续、链接与索引分配 | 块数、指针/索引开销、FAT |

**OS05 拆分说明**：W04a 做 001–008，W04b 做 009–016；两包合并后才是完整 OS05，单包不能冒充全章。

## 3 目录

```
OS05a/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 80 行台账、16 项缺口、8 条来源消费
├── animations/          # 8 分镜 + 8 时间轴
├── experiments/         # 8 指导书 + 32 用例 + 41 验证要求
├── videos/              # 8 脚本 + 8 SRT + 8 VTT
├── questions/           # 32 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 9 节点（8 本包 + 1 外部）/ 52 边 / 1 待办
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
| 实验 | 8 指导书 / 32 用例 / 41 验证要求 |
| 视频 | 8 脚本 / 16 字幕 |
| 题库 | 32 题 / 32 答案 / 32 rubric / 32 提示 |
| 测评 | 8×4 + 8 行 blueprint |
| 图谱 | 9 节点（8 本包 + 1 外部）/ 52 边 / 1 待办 |
| AI 教学 | 8 组提示 / 16 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`；不是旧题修订。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；41 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴，不是实测。
- 图谱：8 个本包节点 `DESIGN_PREDRAFT`；外部 K-OS04-023 只作前置引用；1 条 W04b 待办。
- 导入：`NOT_IMPORTABLE`。

## 6 主要缺口

1. Work B OS05 正文/公式未推送，block_id 全空。
2. 教材 7.1–7.4/8.1 只有章节定位，6 个知识点 TOC_ONLY。
3. 2027 大纲为转载件；2025 真题为回忆版。
4. FCB 与 inode 是否等同需学科裁决。
5. 公式为 `DERIVED_PENDING`，不能标“教材原文”。
6. 媒体/实验/视频未实现，题库未专家审核。
7. OS05 两包未合并；W04a 1 条 pending 待 W04b。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w04a.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
