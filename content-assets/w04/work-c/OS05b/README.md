# W04b · OS05 009–016 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W04b（OS05 后半：空闲空间、布局、VFS、挂载、打开表、磁盘调度、格式化、SSD）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w04b-c-os05b-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`44fcc41f701a3b0a195280efd63e5641346814f0`，`content-assets/w02/work-a/os05-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W04b |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `44fcc41f701a3b0a195280efd63e5641346814f0` |
| 交付目录 | `content-assets/w04/work-c/OS05b/` |
| 知识点 | `K-OS05-009..016`（8 个；OS05 收尾） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库；W04a/W04b 合并 |
| 依赖缺口 | Work B OS05 正文未推送；磁盘调度/格式化/SSD 为 LEGACY_EXAM_ONLY |
| 下一批 | W05（OS06 I/O 管理，待路线确认后执行） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-OS05-009 | 空闲空间位图 | 1 bit/块、位图 32MB、扫描 0 位 |
| K-OS05-010 | 文件系统层次与磁盘布局 | 超级块/位图/inode 表/数据区、块组 |
| K-OS05-011 | 虚拟文件系统 VFS | 四对象、分派、dentry 缓存 |
| K-OS05-012 | 挂载 | 挂载点、遮蔽、busy、bind/ro |
| K-OS05-013 | 打开文件表 | fd→表项→inode、dup/fork 共享 |
| K-OS05-014 | 磁盘调度 | FCFS/SSTF/SCAN/C-SCAN；640/236/299/322 |
| K-OS05-015 | 磁盘格式化 | 低级/分区/高级、快速格式化 |
| K-OS05-016 | SSD 磨损均衡 | P/E、WA、OP、TBW 384TB、TRIM/GC |

**OS05 拆分说明**：W04a 做 001–008，W04b 做 009–016；两包合并后才是完整 OS05，单包不能冒充全章。

## 3 目录

```
OS05b/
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
| 实验 | 8 指导书 / 32 用例 / 42 验证要求 |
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
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；42 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴。
- 图谱：8 个本包节点 `DESIGN_PREDRAFT`；外部 K-OS05-008 只作前置引用；0 pending。
- 导入：`NOT_IMPORTABLE`。
- K-OS05-014/015/016：`LEGACY_EXAM_ONLY`（2027 大纲未列，2024/2025 真题仍考）。

## 6 主要缺口

1. Work B OS05 正文/公式未推送，block_id 全空。
2. VFS/挂载/打开表教材正文未取得，靠 OSTEP/Linux。
3. 磁盘调度/格式化/SSD 为 LEGACY_EXAM_ONLY，不能称 2027 必考。
4. 公式为 `DERIVED_PENDING`。
5. 媒体/实验/视频未实现，题库未专家审核。
6. OS05 两包未合并；W04a 1 条 pending 待合并审计。
7. 快速格式化/TRIM/TBW 语义易错，需学科复核。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w04b.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
