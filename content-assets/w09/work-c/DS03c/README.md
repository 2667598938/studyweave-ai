# W09c · DS03 013–017 教学资源预设计包

**Work C / 内容生产中心**
**批次**：W09c（数组与矩阵压缩：数组地址、对称矩阵、三角矩阵、三对角矩阵、稀疏矩阵）
**生产者**：`Content-Producer: Doubao-Work-C`
**分支**：`content/w09c-c-ds03c-teaching-assets`
**基准**：`08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6`（main）
**Work A 依据**：`f3d8464`，`content-assets/w03/work-a/ds03-source-map.csv` / `knowledge-catalog.csv`
**状态**：`FORMAT_OK / PREDESIGN / WORK_B_PENDING / NOT_REVIEWED / NOT_IMPORTABLE`

## 1 批次记录

| 项 | 内容 |
|---|---|
| 批次编号 | W09c |
| 生产者 | Doubao-Work-C |
| 基准提交 | `08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6` |
| Work A 依据 | `f3d8464` |
| 交付目录 | `content-assets/w09/work-c/DS03c/` |
| 知识点 | `K-DS03-013..017`（5 个；DS03 末段） |
| 已完成 | C01–C06 生成；结构校验；manifest/SHA；commit/push/回读 |
| 未完成 | Work B 正文/公式；媒体/实验/视频实现；专家审核；导入 |
| 待审核 | 数组地址口径；对称/三角/三对角下标；稀疏因子；全部题库与媒体 |
| 依赖缺口 | Work B DS03 013–017 正文未推送；§5.2/§5.3 多为目录/样张线索 |
| 下一批 | W09d（建议）：DS03 001–017 全章合并索引（不复制资产、不冒充验收） |

## 2 范围

| ID | 知识点 | 核心口径（本包固定 0-based） |
|---|---|---|
| K-DS03-013 | 数组地址计算 | 一维 base+i×L；行优先 (i×n+j)×L；列优先 (j×m+i)×L；m=3,n=4,base=1000,L=4 时 a[1][2] 为 1024/1028 |
| K-DS03-014 | 对称矩阵压缩 | 下三角 k=i(i+1)/2+j（i≥j）；i<j 交换；元素数 n(n+1)/2；n=4 总数 10、(2,1)→4 |
| K-DS03-015 | 三角矩阵压缩 | 下三角同对称；上三角 k=i×n−i(i−1)/2+(j−i)；c 存 n(n+1)/2；总数 n(n+1)/2+1 |
| K-DS03-016 | 三对角矩阵压缩 | k=2i+j（|i−j|≤1）；非零 3n−2；n=5 总数 13、(2,2)→6 |
| K-DS03-017 | 稀疏矩阵存储 | δ=t/(m×n)；三元组 (r,c,v)+m,n,t；100×100,t=200→δ=0.02、200 项；空间 O(t) |

**DS03 完整性**：本包只覆盖 013–017；001–006 在 W09a，007–012 在 W09b。三个包均**未验收/未实现/未导入**，不得称“DS03 全章完成”。

## 3 目录

```
DS03c/
├── README.md
├── HANDOFF-TO-CODEX.md
├── BATCH-RECORD.json
├── manifest.json
├── SHA256SUMS.txt
├── inventory/           # 50 行台账、10 项缺口、5 条来源消费
├── animations/          # 5 分镜 + 5 时间轴
├── experiments/         # 5 指导书 + 20 用例 + 30 验证要求
├── videos/              # 5 脚本 + 5 SRT + 5 VTT
├── questions/           # 20 题 + 答案 + rubric + 提示 + 映射
├── assessment/          # 前测/独立/迁移/延迟 + blueprint
├── graph/               # 5 节点 / 33 边 / 0 pending
├── ai-teaching/         # 5 组三级提示 + 10 条错因
├── import/              # 15 条字段映射
└── quality/             # 质量报告、结构校验、技术待办
```

## 4 实际数量

| 资源 | 数量 |
|---|---|
| 知识点台账 | 5 × 10 类 = 50 行 |
| 缺口 | 10 项 |
| 动画 | 5 分镜 / 5 时间轴 |
| 实验 | 5 指导书 / 20 用例 / 30 验证要求 |
| 视频 | 5 脚本 / 10 字幕 |
| 题库 | 20 题 / 20 答案 / 20 rubric / 20 提示 |
| 测评 | 5×4 + 5 行 blueprint |
| 图谱 | 5 节点 / 33 边 / 0 pending |
| AI 教学 | 5 组提示 / 10 条诊断 |
| 导入映射 | 15 条 |

## 5 状态口径

- 所有资产：`DRAFT_PREDESIGN` / `WORK_B_PENDING`。
- 题目：`DRAFT_NEW`、`NOT_REVIEWED`。
- 动画：`DESIGN_ONLY`、`NOT_RENDERED`。
- 实验：`GUIDE_ONLY_NOT_IMPLEMENTED`；30 条 VR 全 `NOT_RUN`。
- 视频：`SCRIPT_ONLY`；字幕是设计时间轴。
- 图谱：5 个本包节点 `DESIGN_PREDRAFT`；0 pending。
- 导入：`NOT_IMPORTABLE`。
- 全部矩阵公式标 `F-DS03-13..17`，证据为 `CLUE_ONLY_VERSION_UNMATCHED`，待 Work B 复核。

## 6 主要缺口

1. Work B DS03 013–017 正文/公式未推送，block_id 全空。
2. 教材 §5.2/§5.3 只有目录/样张；数组/矩阵公式版本未匹配。
3. 0-based/1-based、行/列存、c 位置、三对角变体均需 Work B 统一。
4. 20 题未专家审核、未试测；33 条边未经学科确认。
5. 媒体/实验/视频未实现；导入契约未冻结。

详见 `inventory/dependency-report.md` 与 `quality/technical-verification-backlog.csv`。

## 7 校验

`quality/format-validation-w09c.json` 覆盖文件存在、行数、JSONL 唯一、rubric 总分=10、图谱引用、时间轴单调、章节齐全、字幕 8 cue、交叉引用。

**格式通过不等于学科验收**；在最终 55 批审计前不得标 `PASS/VERIFIED/已验收`。
