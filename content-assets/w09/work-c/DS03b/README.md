# W09b · DS03 007–012 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W09b（队列与递归：递归调用栈、顺序队列、循环队列、链队列、双端队列、栈队列互相实现）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w09b-c-ds03b-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`f3d8464`，`content-assets/w03/work-a/ds03-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W09b |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `f3d8464` |
| 交付目录 | `content-assets/w09/work-c/DS03b/` |
| 知识点 | `K-DS03-007..012`（6 个；DS03 中段） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 递归/队列边界/双端队列/互实现；全部题库与媒体 |
| 依赖缺口 | Work B DS03 正文未推送；§3.3/§3.4.2/§3.4.3 多处仅有目录 |
| 下一批 | W09c（建议）：DS03 013–017（数组地址、对称/三角/三对角/稀疏矩阵） |

## 2 范围

| ID | 知识点 | 核心 |
|---|---|---|
| K-DS03-007 | 递归调用栈 | 栈帧、基准、回退；fact(5)=120、深度 5；Fib O(2^n) |
| K-DS03-008 | 顺序队列 | front/rear、FIFO；假溢出；O(1) |
| K-DS03-009 | 循环队列 | 取模；空 front==rear；满 (rear+1)%cap==front；cap=8 最多 7 |
| K-DS03-010 | 链队列 | head/tail；尾插头删；唯一结点 tail=head |
| K-DS03-011 | 双端队列 | 两端 add/remove 取模；判空满同循环队列；O(1) |
| K-DS03-012 | 栈队列互相实现 | 两栈队列均摊 O(1)；两队列栈 pop O(n) |

**DS03 完整性**：本包只覆盖 007–012，不冒充全章；001–006 在 W09a，013–017 未生产。

## 3 目录

```
DS03b/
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
- 递归/队列/互实现按通行算法口径，教材正文缺口登记。

## 6 主要缺口

1. Work B DS03 正文/公式未推送，block_id 全空。
2. 教材 §3.3/§3.4.2/§3.4.3 多数只有目录；递归/队列/双端队列为 HIGH 缺口。
3. 栈队列互相实现无直接文本。
4. 24 题未专家审核、未试测。
5. 媒体/实验/视频未实现。
6. 导入契约未冻结；本包只覆盖 DS03 中段。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w09b.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
