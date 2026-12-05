# W08a · DS02 001–006 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W08a（DS02 线性表前半：定义、顺序表插入/删除/查找、单链表构造/插入删除）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w08a-c-ds02a-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`f3d8464`，`content-assets/w03/work-a/ds02-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W08a |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `f3d8464` |
| 交付目录 | `content-assets/w08/work-c/DS02a/` |
| 知识点 | `K-DS02-001..006`（6 个；DS02 前半） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库；链表任意位置操作缺口 |
| 依赖缺口 | Work B DS02 正文未推送；教材 §2.1–§2.3 多处仅有目录 |
| 下一批 | W08b（DS02 007–012：双链表、循环链表、静态链表、有序表合并、逆置、快慢指针） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-DS02-001 | 线性表定义 | n≥0 有限序列；首无前驱、尾无后继 |
| K-DS02-002 | 顺序表插入 | 从尾后移；n−i+1；最好 O(1)/最坏 O(n) |
| K-DS02-003 | 顺序表删除 | 从前往前移；n−i；表长−1 |
| K-DS02-004 | 顺序表查找 | 按位 O(1)；按值 O(n)；平均 (n+1)/2 |
| K-DS02-005 | 单链表构造 | 结点=数据+next；头插倒序、尾插正序 |
| K-DS02-006 | 单链表插入删除 | 先接后继再改前驱；删除先存后改 |

**DS02 完整性**：本包只覆盖 DS02 001–006，不冒充全章；007–012 由 W08b 生产。

## 3 目录

```
DS02a/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 60 行台账、12 项缺口、6 条来源消费
├── animations/          # 6 分镜 + 6 时间轴
├── experiments/         # 6 指导书 + 24 用例 + 36 验证要求
├── videos/              # 6 脚本 + 6 SRT + 6 VTT
├── questions/           # 24 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 6 节点 / 38 边 / 0 pending
├── ai-teaching/         # 6 组三级提示 + 12 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 6 × 10 类 = 60 行 |
| 缺口 | 12 项 |
| 动画 | 6 分镜 / 6 时间轴 |
| 实验 | 6 指导书 / 24 用例 / 36 验证要求 |
| 视频 | 6 脚本 / 12 字幕 |
| 题库 | 24 题 / 24 答案 / 24 rubric / 24 提示 |
| 测评 | 6×4 + 6 行 blueprint |
| 图谱 | 6 节点 / 38 边 / 0 pending |
| AI 教学 | 6 组提示 / 12 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；36 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴。
- 图谱：6 个本包节点 `DESIGN_PREDRAFT`；0 pending。
- 导入：`NOT_IMPORTABLE`。
- 顺序表移动/链表现有操作均按通行算法口径，教材正文缺口登记。

## 6 主要缺口

1. Work B DS02 正文/公式未推送，block_id 全空。
2. 教材 §2.1–§2.3 多数只有目录，链表任意位置操作为 HIGH 缺口。
3. 按位地址公式为 `CLUE_ONLY_VERSION_UNMATCHED`。
4. 24 题未专家审核、未试测。
5. 媒体/实验/视频未实现。
6. 导入契约未冻结；本包只覆盖 DS02 前半。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w08a.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
