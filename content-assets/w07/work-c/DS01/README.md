# W07 · DS01 001–007 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W07（DS01 数据结构基础：数据与元素、逻辑/存储、ADT、算法五性、时间/空间/递归复杂度）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w07-c-ds01-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`f3d8464`，`content-assets/w03/work-a/ds01-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W07 |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `f3d8464` |
| 交付目录 | `content-assets/w07/work-c/DS01/` |
| 知识点 | `K-DS01-001..007`（7 个；DS01 全章） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式对齐；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 全部学科内容、媒体、实验、题库；DS01 定义/递归/主定理缺口 |
| 依赖缺口 | Work B DS01 正文未推送；教材 §1.2–§1.4 多处仅有目录 |
| 下一批 | W08（DS02 线性表 12 点；待 Work A/Work B 交接确认后执行） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-DS01-001 | 数据、元素、项、对象 | 四层概念；3×4 学生表=12 项/3 元素/1 对象 |
| K-DS01-002 | 逻辑/存储结构 | 集合/线性/树/图；顺序/链式/索引/散列；同一逻辑多实现 |
| K-DS01-003 | ADT | (D,S,P)；Init/Get/Insert/Delete；接口与实现分离 |
| K-DS01-004 | 算法五性 | 有穷/确定/可行/输入/输出；算法≠程序 |
| K-DS01-005 | 渐近时间复杂度 | O/Ω/Θ；3n^2+5n+7→O(n^2)；n=100→n^2=10000 量级 |
| K-DS01-006 | 空间复杂度 | 辅助空间；复制 n 数组→O(n)；递归栈→O(d) |
| K-DS01-007 | 递归复杂度 | T(n−1)+O(1)→O(n)；2T(n/2)+O(n)→O(n log n)；朴素 Fib→O(2^n) |

**DS01 完整性**：本包覆盖 DS01 全章 7 个知识点，不再拆子批次；但未与 Work B 正文、Work A 全量来源合并审计，不能称“全章完成”。

## 3 目录

```
DS01/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 70 行台账、14 项缺口、7 条来源消费
├── animations/          # 7 分镜 + 7 时间轴
├── experiments/         # 7 指导书 + 28 用例 + 42 验证要求
├── videos/              # 7 脚本 + 7 SRT + 7 VTT
├── questions/           # 28 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 7 节点 / 44 边 / 0 pending
├── ai-teaching/         # 7 组三级提示 + 14 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 7 × 10 类 = 70 行 |
| 缺口 | 14 项 |
| 动画 | 7 分镜 / 7 时间轴 |
| 实验 | 7 指导书 / 28 用例 / 42 验证要求 |
| 视频 | 7 脚本 / 14 字幕 |
| 题库 | 28 题 / 28 答案 / 28 rubric / 28 提示 |
| 测评 | 7×4 + 7 行 blueprint |
| 图谱 | 7 节点 / 44 边 / 0 pending |
| AI 教学 | 7 组提示 / 14 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；42 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴。
- 图谱：7 个本包节点 `DESIGN_PREDRAFT`；0 pending。
- 导入：`NOT_IMPORTABLE`。
- DS01 定义/递归：教材正文缺口，只做概念/示意；主定理标“扩展”，不称教材公式。

## 6 主要缺口

1. Work B DS01 正文/公式未推送，block_id 全空。
2. 教材 §1.2–§1.4 多数只有目录，数据/ADT/空间/递归为 HIGH 缺口。
3. 一维数组地址公式为 `CLUE_ONLY_VERSION_UNMATCHED`。
4. 28 题未专家审核、未试测；复杂度/递归数值未独立复算。
5. 媒体/实验/视频未实现。
6. 导入契约未冻结。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w07.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
